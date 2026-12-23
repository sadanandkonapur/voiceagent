"""Configuration settings for Voice Agent."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent

# Load root .env first, then the nested copy used by this project.
load_dotenv(ROOT_DIR / ".env")
load_dotenv(ROOT_DIR / "voiceagent" / ".env", override=False)


def _env(name, default=None):
    value = os.getenv(name, default)
    if isinstance(value, str):
        value = value.strip()
    return value or default


# Twilio Configuration
TWILIO_ACCOUNT_SID = _env("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = _env("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = _env("TWILIO_PHONE_NUMBER")

# User Configuration
YOUR_PHONE_NUMBER = _env("YOUR_PHONE_NUMBER")

# OpenAI Configuration
OPENAI_API_KEY = _env("OPENAI_API_KEY")

# Server Configuration
FLASK_PORT = int(_env("FLASK_PORT", "5000"))
PUBLIC_URL = _env("PUBLIC_URL")
NGROK_URL = _env("NGROK_URL", "http://localhost:5000")

# Optional free Redis for live deploys (Upstash)
UPSTASH_REDIS_REST_URL = _env("UPSTASH_REDIS_REST_URL")
UPSTASH_REDIS_REST_TOKEN = _env("UPSTASH_REDIS_REST_TOKEN")

# Voice Configuration
VOICE_NAME = _env("VOICE_NAME", "Polly.Aditi")
SPEECH_LANGUAGE = _env("SPEECH_LANGUAGE", "en-IN")

# AI Configuration
MODEL = _env("MODEL", "gpt-3.5-turbo")
MAX_TOKENS = int(_env("MAX_TOKENS", "150"))
TEMPERATURE = float(_env("TEMPERATURE", "0.7"))
ASSISTANT_NAME = _env("ASSISTANT_NAME", "Sandy")
ASSISTANT_PERSONALITY = _env(
    "ASSISTANT_PERSONALITY",
    "friendly, warm, helpful, and conversational",
)
ASSISTANT_GOAL = _env(
    "ASSISTANT_GOAL",
    "help the caller feel comfortable and answer their questions clearly",
)
INITIAL_GREETING = _env(
    "INITIAL_GREETING",
    "Hi there, this is Sandy. I'm happy to talk with you today. How can I help you?",
)
