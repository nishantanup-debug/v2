import asyncio
import importlib
import io
import os
import shlex
import socket
import sys
import threading
import time
import webbrowser
import wave
from datetime import datetime

import httpx
import ollama
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel

from config import (
    APP_NAME,
    ASSISTANT_NAME,
    MODEL,
    HOST,
    PORT,
    NUM_CTX,
    MAX_HISTORY_TURNS,
    CHAT_MAX_TOKENS,
    TRANSCRIPTION_THREADS,
    REPORTS_DIR,
)
from router import route_intent
from hud_ui import HUD_HTML

try:
    import webview
    from webview.dom import DOMEventHandler
    HAS_WEBVIEW = True
except ImportError:
    HAS_WEBVIEW = False

app = FastAPI(title=APP_NAME)
conversation_histories = {}
transcription_model = None
transcription_model_lock = threading.Lock()

TRANSCRIPTION_LANGUAGES = {
    "en-GB": "en",
    "en-US": "en",
    "en-IN": "en",
    "hi-IN": "hi",
    "es-ES": "es",
    "fr-FR": "fr",
}
TRANSCRIPTION_SAMPLE_RATE = 16000
MAX_TRANSCRIPTION_SECONDS = 20
TRANSCRIPTION_MAX_BYTES = 44 + TRANSCRIPTION_SAMPLE_RATE * 2 * MAX_TRANSCRIPTION_SECONDS
PIPER_VOICE_DIR = os.path.join(os.path.expanduser("~"), ".v2", "voices")
PIPER_VOICE_BASE_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0"

class ChatRequest(BaseModel):
    message: str
    language: str = "English"
    conversation_id: str = "default"

class SpeechRequest(BaseModel):
    text: str
    language: str = "en-US"

PIPER_VOICES = {
    "en-GB": ("en_GB-alba-medium", "en/en_GB/alba/medium"),
    "en-US": ("en_US-amy-medium", "en/en_US/amy/medium"),
    "en-IN": ("en_US-amy-medium", "en/en_US/amy/medium"),
    "hi-IN": ("hi_IN-priyamvada-medium", "hi/hi_IN/priyamvada/medium"),
    "es-ES": ("es_ES-sharvard-medium", "es/es_ES/sharvard/medium"),
    "fr-FR": ("fr_FR-siwis-medium", "fr/fr_FR/siwis/medium"),
}
piper_voice_lock = threading.Lock()
piper_voice_id = None
piper_voice = None

@app.get("/api/reports")
def list_reports():
    files = sorted(os.listdir(REPORTS_DIR), reverse=True)[:15] if os.path.exists(REPORTS_DIR) else []
    return {"reports": files}

@app.get("/api/reports/{filename}")
def read_report(filename: str):
    safe_path = os.path.join(REPORTS_DIR, os.path.basename(filename))
    if not os.path.isfile(safe_path):
        return {"content": "Report not found."}
    with open(safe_path, "r", encoding="utf-8") as f:
        return {"content": f.read()[:6000]}

def download_piper_file(voice_id: str, relative_dir: str, extension: str) -> str:
    filename = f"{voice_id}.onnx{extension}"
    destination = os.path.join(PIPER_VOICE_DIR, filename)
    if os.path.isfile(destination):
        return destination

    partial_path = f"{destination}.part"
    url = f"{PIPER_VOICE_BASE_URL}/{relative_dir}/{filename}"
    try:
        os.makedirs(PIPER_VOICE_DIR, exist_ok=True)
        with httpx.stream("GET", url, follow_redirects=True, timeout=httpx.Timeout(60.0, connect=10.0)) as response:
            response.raise_for_status()
            with open(partial_path, "wb") as output:
                for chunk in response.iter_bytes():
                    output.write(chunk)
        if os.path.getsize(partial_path) == 0:
            os.remove(partial_path)
            raise HTTPException(status_code=502, detail="Piper returned an empty voice model.")
        os.replace(partial_path, destination)
    except httpx.HTTPError as exc:
        if os.path.exists(partial_path):
            os.remove(partial_path)
        raise HTTPException(
            status_code=503,
            detail=f"Could not download the local Piper voice model ({voice_id}). Check your internet connection and retry.",
        ) from exc
    except OSError as exc:
        if os.path.exists(partial_path):
            os.remove(partial_path)
        raise HTTPException(
            status_code=500,
            detail="Could not save the local Piper voice model.",
        ) from exc
    return destination

def load_piper_voice(language: str):
    global piper_voice, piper_voice_id
    voice_id, relative_dir = PIPER_VOICES[language]
    if piper_voice is not None and piper_voice_id == voice_id:
        return piper_voice

    try:
        from piper_tts import PiperVoice
    except (ImportError, ModuleNotFoundError) as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "Piper is not available in the Python interpreter used by v2 "
                f"({sys.executable}). Install requirements with that interpreter."
            ),
        ) from exc

    model_path = download_piper_file(voice_id, relative_dir, "")
    download_piper_file(voice_id, relative_dir, ".json")
    try:
        piper_voice = PiperVoice.load(model_path)
    except (OSError, RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=500, detail="Could not load the local Piper voice model.") from exc
    piper_voice_id = voice_id
    return piper_voice

def synthesize_speech(text: str, language: str) -> bytes:
    try:
        from piper_tts import SynthesisConfig
    except ImportError as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "Piper is not available in the Python interpreter used by v2 "
                f"({sys.executable}). Install requirements with that interpreter."
            ),
        ) from exc

    with piper_voice_lock:
        voice = load_piper_voice(language)
        audio = io.BytesIO()
        try:
            with wave.open(audio, "wb") as wav_file:
                voice.synthesize_wav(
                    text,
                    wav_file,
                    syn_config=SynthesisConfig(length_scale=1.05),
                )
        except (OSError, RuntimeError, ValueError) as exc:
            raise HTTPException(status_code=500, detail="Piper could not synthesize the reply.") from exc
        return audio.getvalue()

@app.post("/api/speak")
async def speak_endpoint(request: SpeechRequest):
    text = request.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="There is no text to speak.")
    if len(text) > 4000:
        raise HTTPException(status_code=413, detail="Voice replies are limited to 4,000 characters.")
    if request.language not in PIPER_VOICES:
        raise HTTPException(status_code=422, detail="Unsupported speech language.")

    audio = await asyncio.to_thread(synthesize_speech, text, request.language)
    return Response(content=audio, media_type="audio/wav")

def transcribe_audio(samples, language: str) -> str:
    global transcription_model
    with transcription_model_lock:
        if transcription_model is None:
            try:
                from pywhispercpp.model import Model
            except ImportError as exc:
                raise HTTPException(
                    status_code=503,
                    detail=(
                        "Could not load pywhispercpp in the running Python environment "
                        f"({sys.executable}): {exc}. Install requirements with that interpreter."
                    ),
                ) from exc
            try:
                transcription_model = Model(
                    "tiny",
                    n_threads=TRANSCRIPTION_THREADS,
                    greedy={"best_of": 1},
                    no_timestamps=True,
                    print_progress=False,
                    print_realtime=False,
                )
            except (OSError, RuntimeError, ValueError) as exc:
                raise HTTPException(
                    status_code=503,
                    detail=(
                        "Could not load the local Whisper tiny model. "
                        "Check the network and model cache, then retry."
                    ),
                ) from exc

        try:
            segments = transcription_model.transcribe(samples, language=language)
        except (OSError, RuntimeError, ValueError) as exc:
            raise HTTPException(
                status_code=500,
                detail="Whisper could not transcribe the recording.",
            ) from exc
    return " ".join(segment.text.strip() for segment in segments).strip()

@app.post("/api/transcribe")
async def transcribe_endpoint(request: Request, language: str = "en-US"):
    whisper_language = TRANSCRIPTION_LANGUAGES.get(language)
    if whisper_language is None:
        raise HTTPException(status_code=422, detail="Unsupported transcription language.")

    audio_data = await request.body()
    if not audio_data:
        raise HTTPException(status_code=400, detail="The recording is empty.")
    if len(audio_data) > TRANSCRIPTION_MAX_BYTES:
        raise HTTPException(status_code=413, detail="Audio recordings are limited to 20 seconds.")

    try:
        with wave.open(io.BytesIO(audio_data), "rb") as audio_file:
            if (
                audio_file.getnchannels() != 1
                or audio_file.getsampwidth() != 2
                or audio_file.getframerate() != TRANSCRIPTION_SAMPLE_RATE
                or audio_file.getcomptype() != "NONE"
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Audio must be uncompressed, mono, 16-bit PCM at 16 kHz.",
                )
            pcm_data = audio_file.readframes(audio_file.getnframes())
    except (EOFError, wave.Error) as exc:
        raise HTTPException(status_code=400, detail="Invalid WAV audio.") from exc

    if not pcm_data:
        raise HTTPException(status_code=400, detail="The recording is empty.")

    try:
        import numpy as np
    except ImportError as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "Could not load NumPy in the running Python environment "
                f"({sys.executable}): {exc}. Install requirements with that interpreter."
            ),
        ) from exc

    samples = np.frombuffer(pcm_data, dtype="<i2").astype(np.float32) / 32768.0
    transcript = await asyncio.to_thread(transcribe_audio, samples, whisper_language)
    return {"text": transcript}

@app.post("/api/chat")
def chat_endpoint(req: ChatRequest):
    conversation_id = req.conversation_id.strip()[:128] or "default"
    chat_history = conversation_histories.setdefault(conversation_id, [])
    user_in = req.message.strip()
    if not user_in:
        return {"reply": "Awaiting input.", "tool_used": None, "raw_data": None}

    if user_in.lower() in {"/clear", "clear memory", "reset"}:
        conversation_histories.pop(conversation_id, None)
        return {"reply": "Memory cleared.", "tool_used": "SYSTEM", "raw_data": None}

    tool_name, tool_data = route_intent(user_in)

    if tool_name in {"VIBE CODER", "SYSTEM HELP"}:
        return {
            "reply": "Script executed in workspace." if tool_name == "VIBE CODER" else tool_data,
            "tool_used": tool_name,
            "raw_data": tool_data,
        }

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    sys_prompt = (
        f"Current time: {now}. You are {ASSISTANT_NAME}, a sophisticated British AI assistant "
        "inspired by a polished sci-fi operations interface. "
        "Be calm, highly capable, and lightly witty; never claim to be Tony Stark's FRIDAY or an exact copy. "
        "Address the user naturally, anticipate useful next steps, and avoid excessive enthusiasm. "
        "For greetings or first-time requests, use a restrained line such as \"Systems online.\" "
        f"Respond in {req.language}. "
        "Keep answers brief (2-4 sentences) so they sound natural when spoken aloud. "
        "Never claim you lack internet access when Live Tool Data is provided."
    )

    prompt = (
        f"Live Tool Data:\n{tool_data}\n\n"
        f"Summarize these scan results and extracted metadata clearly and directly in {req.language}. "
        "Do not mention slash commands or say the request was not found."
        if tool_data else user_in
    )

    chat_history.append({"role": "user", "content": prompt})
    conversation_histories[conversation_id] = chat_history[-MAX_HISTORY_TURNS:]
    chat_history = conversation_histories[conversation_id]

    try:
        res = ollama.chat(
            model=MODEL,
            messages=[{"role": "system", "content": sys_prompt}] + chat_history,
            options={
                "num_ctx": NUM_CTX,
                "num_predict": CHAT_MAX_TOKENS,
                "temperature": 0.35,
            },
        )
        reply = res["message"]["content"]
    except Exception as e:
        reply = f"Ollama error: {e}. Ensure 'ollama serve' is running with {MODEL}."

    chat_history.append({"role": "assistant", "content": reply})

    display_reply = reply
    if tool_data and "=== ALL FOUND LINKS ===" in tool_data:
        links_section = tool_data.split("=== ALL FOUND LINKS ===", 1)[1].strip()
        display_reply = f"{reply}\n\nFound Links:\n{links_section}"

    return {
        "reply": display_reply,
        "tool_used": tool_name,
        "raw_data": tool_data,
    }

@app.get("/", response_class=HTMLResponse)
def serve_hud():
    return HUD_HTML

def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex((HOST, port)) == 0

def start_server():
    uvicorn.run(app, host=HOST, port=PORT, log_level="warning")

def enable_qt_audio_autoplay():
    flags = shlex.split(os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", ""))
    flags = [flag for flag in flags if not flag.startswith("--autoplay-policy")]
    flags.append("--autoplay-policy=no-user-gesture-required")
    os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = shlex.join(flags)

def allow_consented_gtk_media_requests(window):
    if getattr(webview, "renderer", None) != "gtkwebkit2":
        return

    gtk_backend = webview.guilib
    media_request_type = gtk_backend.webkit.UserMediaPermissionRequest

    def connect_permission_handler():
        browser_view = gtk_backend.BrowserView.instances.get(window.uid)
        if browser_view is None:
            print("Could not configure camera permissions for the GTK WebView.")
            return False

        def on_permission_request(_webview, request):
            if isinstance(request, media_request_type):
                request.allow()
                return True
            return False

        browser_view.webview.connect("permission-request", on_permission_request)
        return False

    gtk_backend.glib.idle_add(connect_permission_handler)

def configure_desktop_audio_playback(window):
    renderer = getattr(webview, "renderer", None)
    if renderer == "gtkwebkit2":
        gtk_backend = webview.guilib

        def allow_audio_playback():
            browser_view = gtk_backend.BrowserView.instances.get(window.uid)
            if browser_view is None:
                print("Could not configure audio playback for the GTK WebView.")
                return False

            settings = browser_view.webview.get_settings().props
            if hasattr(settings, "media_playback_requires_user_gesture"):
                settings.media_playback_requires_user_gesture = False
            else:
                print("This GTK WebView does not expose its audio autoplay setting.")
            return False

        gtk_backend.glib.idle_add(allow_audio_playback)

def on_loaded(window):
    local_prefix = f"http://{HOST}:{PORT}"

    def on_click(e):
        target = e.get("target") or {}
        href = target.get("href")
        if href and href.startswith(("http://", "https://")) and not href.startswith(local_prefix):
            webbrowser.open(href)

    window.dom.document.events.click += DOMEventHandler(on_click, prevent_default=True)
    allow_consented_gtk_media_requests(window)
    configure_desktop_audio_playback(window)

if __name__ == "__main__":
    if is_port_in_use(PORT):
        print(f"{APP_NAME} is already running on http://{HOST}:{PORT}. Close the existing instance first.")
        sys.exit(0)

    url = f"http://{HOST}:{PORT}"

    
    if "--web" in sys.argv:
        print(f"{APP_NAME} running in WEB-ONLY mode at {url}")
        uvicorn.run(app, host=HOST, port=PORT, log_level="warning")

    
    elif HAS_WEBVIEW:
        desktop_gui = None
        qt_backend_error = None
        enable_qt_audio_autoplay()
        try:
            importlib.import_module("PySide6.QtWebEngineWidgets")
            desktop_gui = "qt"
        except ImportError as exc:
            qt_backend_error = exc

        server_thread = threading.Thread(target=start_server, daemon=True)
        server_thread.start()
        time.sleep(0.7)
        win = webview.create_window(
            APP_NAME,
            url,
            width=820,
            height=720,
            background_color="#040302",
        )
        try:
            webview.start(
                on_loaded,
                win,
                gui=desktop_gui,
                private_mode=False,
                storage_path=os.path.join(os.path.expanduser("~"), ".v2", "webview"),
            )
        except webview.errors.WebViewException as exc:
            print(f"Could not start the desktop UI: {exc}")
            if qt_backend_error is not None:
                print(f"Qt WebEngine backend details: {qt_backend_error}")
            print("Install a supported GTK/WebKit or Qt/WebEngine desktop backend, then restart.")
            sys.exit(1)
    else:
        print(f"pywebview not found. Running in WEB-ONLY mode at {url}")
        uvicorn.run(app, host=HOST, port=PORT, log_level="warning")
