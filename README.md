# v2 AI HUD

A FastAPI-powered local AI assistant with a native PyWebView shell, animated HUD,
voice input/output, OSINT recon commands, live web search, and saved reports.

## Features

- Animated Jarvis-style interface with four selectable themes
- Offline speech recognition and text-to-speech
- Optional camera-based hand gesture controls, plus mouse/touch gestures
- Gesture-controlled orb zoom with eight animated rings
- User-recorded custom movement gestures, saved in the browser
- Domain, website, GitHub, email, and username reconnaissance
- Live web search
- Python code generation and execution in `workspace/`
- Local Markdown reports saved in `workspace/reports/`
- Saved conversations with a history picker
- Compact chat-history dots inside the orb; zoom in to read the transcript
- Bounded chat reply generation to reduce long-response delays
- English, Indian English, Hindi, Hinglish, Spanish, and French voice responses

## Conversation History

Open **Chats** to return to a saved conversation or start a new one. The active
conversation appears as small dots inside the orb; zoom in with the mouse wheel
or a pinch gesture to reveal its transcript. Conversation transcripts are stored
in the browser's local storage; the agent keeps separate short-term model
context for each conversation while it is running.

## Hand Gesture Controls

The desktop app does not request camera access when it opens. Mouse and touch
controls work without camera permissions. The **Hand: Off** button opens a
consent prompt; camera access is requested only after you choose **Allow camera**.
If access is denied, hand tracking stays off and mouse/touch controls remain
available. Click **Hand: On** to stop the camera. Web-only mode also leaves the
camera disabled until you enable it.
Hold one hand in view of the camera; the camera preview and status appear in
the lower-right corner. Hand tracking uses a reduced camera resolution and
12-frame-per-second inference to keep the orb animation responsive.
Move your hand around the camera frame to steer the orb tilt and nearby
particles, and twist the rings; the orb pulses when a hand gesture is recognized.
Use **Gestures** in the top toolbar to customize what recognized hand, mouse,
and touch gestures do. Add, remove, or change mappings; they are saved in that
browser. You can also record and name up to 12 custom hand movements with the
camera, then assign each one to an interface action. To record, allow camera
access, move one hand clearly for up to 10 seconds, and stop recording. Custom
movements follow the wrist path and are recognized while hand tracking is on;
repeat the recorded path and pause briefly to trigger it. Available actions
include conversations, the command/log panels, voice input, themes, hand
tracking, spoken replies, response language, orb zoom, and clearing chat memory.
The desktop app keeps this browser data in its persistent WebView profile.
Gestures cannot be mapped to run recon scans or generated code.

| Default hand gesture | Default action (customizable) |
| --- | --- |
| Hold an open palm steady | Open the command drawer |
| Hold a fist steady | Close the command and logs panels |
| Pinch thumb and index finger | Start voice input |
| Wave an open palm left/right | Cycle themes |

Gestures require one clearly visible, upright hand and a supported browser. The
hand-tracking JavaScript and model are downloaded from jsDelivr and Google when
you enable the feature. Camera frames are processed in the browser and are not
sent to the v2 backend.

## Voice Input

Speech input uses the local Whisper `tiny` model, so it works in desktop
WebViews without browser `SpeechRecognition`. The first recording downloads the
model; afterward transcription runs locally on the device. Click the microphone
button, choose **Allow microphone**, speak, then click **Stop** (recordings are
limited to 20 seconds). The English, Hindi, Spanish, and French options select
the transcription language; Hinglish uses Hindi recognition. Transcription
uses up to four available CPU threads, greedy decoding, and no timestamp
generation to reduce CPU inference time.

Voice replies use local female Piper neural voices for English, Hindi, Spanish,
and French. The selected voice model downloads the first time that language is
used and is cached in `~/.v2/voices`; afterward synthesis runs offline on-device.
Piper is installed with the Python requirements. The first reply in each
language may take longer while its model downloads.

## Mouse and Touch Controls

Move the pointer over the orb to tilt its rings and draw nearby particles toward
the cursor. Scroll over the orb or pinch out/in to zoom; zoom in to reveal the
active conversation transcript, and zoom back out to return to its dots. Zoom
can also be mapped to any gesture. Clicking the orb creates a pulse and opens
commands. Focus the orb with Tab, then press Enter/Space for commands or `V` to
start voice input.

| Default gesture | Default action (customizable) |
| --- | --- |
| Tap the orb | Open the command drawer |
| Double-tap or long-press the orb | Start voice input |
| Swipe left/right | Cycle themes |
| Swipe up | Open raw logs |
| Swipe down | Close logs and command drawer |
| Pinch out/in | Zoom the orb in/out |

## Requirements

- Python 3.10 to 3.14 (Python 3.14 recommended for speech support)
- [Ollama](https://ollama.com/) running locally
- `qwen2.5:1.5b` (or change `MODEL` in `config.py`)
- A browser or desktop environment with platform WebView support
- Internet access for optional MediaPipe assets, live tools, and first-use
  downloads of local speech models

Piper speech synthesis depends on ONNX Runtime, which currently has no wheel
for Python 3.15. Use Python 3.13 or 3.14 to install the full requirements; using
Python 3.15 will make `pip install -r requirements.txt` fail.

Linux desktop users may need a WebView backend such as GTK or Qt and
`libgtk-3-0`. macOS and Windows usually include the required native WebView.

## Setup

```bash
python3.14 -m venv .venv314
source .venv314/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
ollama pull qwen2.5:1.5b
ollama serve
```

Keep Ollama running in one terminal, then start v2 in another terminal:

```bash
python main.py
```

To run as a web app without the desktop window:

```bash
python main.py --web
```

Open `http://127.0.0.1:8000` in a browser. The web server binds to localhost only
by default.

## Commands

`/localports` checks a fixed list of common TCP ports on this computer
(`127.0.0.1`) only. It does not scan remote hosts or accept arbitrary targets
or port ranges.

| Command | Description |
| --- | --- |
| `/domain example.com` | DNS, RDAP, and subdomain recon |
| `/web example.com` | HTTP headers and `robots.txt` |
| `/user username` | Fast public-profile scan |
| `/userdeep username` | Extended public-profile scan |
| `/gh username` | GitHub profile and repositories |
| `/email name@example.com` | Gravatar OSINT |
| `/phone +14155552671` | Local phone-number validation and numbering-plan metadata; no owner lookup |
| `/search query` | Live web search |
| `/localports` | Check common TCP ports on this computer only |
| `/code task description` | Generate and execute a Python script |
| `/clear` | Clear chat memory |

Type `/help` or `help` to show the command list in chat.

<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/66de32b0-5104-4857-85b7-cbe412491e7a" />

