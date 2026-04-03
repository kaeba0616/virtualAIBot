import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
CHARACTERS_DIR = BASE_DIR / "characters"

# Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

# Chzzk
CHZZK_CLIENT_ID = os.getenv("CHZZK_CLIENT_ID", "")
CHZZK_CLIENT_SECRET = os.getenv("CHZZK_CLIENT_SECRET", "")
CHZZK_CHANNEL_ID = os.getenv("CHZZK_CHANNEL_ID", "")

# YouTube
YOUTUBE_VIDEO_ID = os.getenv("YOUTUBE_VIDEO_ID", "")

# TTS
TTS_VOICE = os.getenv("TTS_VOICE", "ko-KR-SunHiNeural")
TTS_RATE = os.getenv("TTS_RATE", "+0%")

# Server
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))

# Character
DEFAULT_CHARACTER = os.getenv("DEFAULT_CHARACTER", "default")
