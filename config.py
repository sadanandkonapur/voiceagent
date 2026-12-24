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


# Groq (free plan). Without a key, replies come from Wikipedia.
GROQ_API_KEY = _env("GROQ_API_KEY")
GROQ_MODEL = _env("GROQ_MODEL", "openai/gpt-oss-20b")

# Server Configuration
FLASK_PORT = int(_env("FLASK_PORT", "5000"))

# Optional free Redis for live deploys (Upstash)
UPSTASH_REDIS_REST_URL = _env("UPSTASH_REDIS_REST_URL")
UPSTASH_REDIS_REST_TOKEN = _env("UPSTASH_REDIS_REST_TOKEN")

# AI Configuration
MAX_TOKENS = int(_env("MAX_TOKENS", "150"))
TEMPERATURE = float(_env("TEMPERATURE", "0.7"))
ASSISTANT_NAME = _env("ASSISTANT_NAME", "Nora.ai")
ASSISTANT_PERSONALITY = _env(
    "ASSISTANT_PERSONALITY",
    "friendly, warm, helpful, and conversational",
)
ASSISTANT_GOAL = _env(
    "ASSISTANT_GOAL",
    "help the person feel comfortable and answer their questions clearly",
)
INITIAL_GREETING = _env(
    "INITIAL_GREETING",
    "Hi, this is Nora.ai. Ask me anything, and I will explain it.",
)
