import os

APP_NAME = "v2"
ASSISTANT_NAME = "v2"
MODEL = "qwen2.5:1.5b"
HOST = "127.0.0.1"
PORT = 8000

WORKSPACE = "./workspace"
REPORTS_DIR = os.path.join(WORKSPACE, "reports")
HEADERS = {"User-Agent": "v2-Agent/2.0"}

# 4 GB RAM Optimization Settings
NUM_CTX = 2048
MAX_HISTORY_TURNS = 4
CHAT_MAX_TOKENS = 128

# Use available CPU cores for Whisper without starving the desktop UI.
TRANSCRIPTION_THREADS = min(os.cpu_count() or 2, 4)

os.makedirs(WORKSPACE, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)
