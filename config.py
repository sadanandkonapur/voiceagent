"""Configuration settings for Voice Agent"""
import os
from dotenv import load_dotenv

load_dotenv()

# Twilio Configuration
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

# User Configuration
YOUR_PHONE_NUMBER = os.getenv("YOUR_PHONE_NUMBER")

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Server Configuration
FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
NGROK_URL = os.getenv("NGROK_URL", "http://localhost:5000")

# Voice Configuration
VOICE_GENDER = "FEMALE"  # FEMALE or MALE
VOICE_SPEED = 0.9  # 0.25 to 4.0
VOICE_PITCH = 0.0  # -20.0 to 20.0

# AI Configuration
MODEL = "gpt-3.5-turbo"
MAX_TOKENS = 150
TEMPERATURE = 0.7
ASSISTANT_NAME = os.getenv("ASSISTANT_NAME", "Sandy")
ASSISTANT_PERSONALITY = os.getenv("ASSISTANT_PERSONALITY", "friendly, warm, helpful, and conversational")
ASSISTANT_GOAL = os.getenv("ASSISTANT_GOAL", "help the caller feel comfortable and answer their questions clearly")
INITIAL_GREETING = os.getenv("INITIAL_GREETING", "Hi there, this is Sandy. I’m happy to talk with you today. How can I help you?")

# Questions to ask
QUESTIONS = [
    "Hello! How are you doing today?",
    "What is your current business plan?",
    "Are you interested in our services?",
    "Can you tell me about your goals?",
]
