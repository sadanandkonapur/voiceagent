"""AI Conversation Module using OpenAI"""
from openai import OpenAI
from config import (
    MODEL,
    MAX_TOKENS,
    TEMPERATURE,
    OPENAI_API_KEY,
    ASSISTANT_NAME,
    ASSISTANT_PERSONALITY,
    ASSISTANT_GOAL,
    INITIAL_GREETING,
)

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY and not OPENAI_API_KEY.startswith("sk-xxxx") else None

SYSTEM_PROMPT = f"""You are a friendly and professional AI voice assistant named {ASSISTANT_NAME}. 
You are making a phone call to engage in conversation. Keep responses short, warm, and human-like (under 60 words).
Speak naturally as if you are talking to a real person on the phone.
Be {ASSISTANT_PERSONALITY}.
Your goal is to {ASSISTANT_GOAL}.
If the caller asks a question, answer it clearly and warmly.
Avoid robotic phrasing and sound conversational, upbeat, and attentive.
Always be respectful and never pushy."""


def _fallback_response(user_input: str) -> str:
    """Provide a friendly response without relying on OpenAI."""
    text = (user_input or "").strip()
    if not text:
        return f"I'm here and ready to chat. What would you like to talk about today?"

    lowered = text.lower()
    if any(word in lowered for word in ["how are you", "how do you do", "what is your name", "who are you"]):
        return f"I'm {ASSISTANT_NAME}, your friendly AI assistant, and I'm doing well. How can I help you today?"
    if any(word in lowered for word in ["what", "why", "when", "where", "how", "can you"]):
        return f"I'd be happy to help with that. {ASSISTANT_NAME} here, and I'm listening carefully."
    return f"Thanks for sharing that. I'm here to help, and I can answer your questions in a friendly way."


def generate_response(user_input: str, conversation_history: list = None) -> str:
    """
    Generate AI response using OpenAI when available, otherwise use a friendly fallback.
    """
    try:
        if conversation_history is None:
            conversation_history = []

        if client is None:
            return _fallback_response(user_input)

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(conversation_history)
        messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=MAX_TOKENS,
            temperature=TEMPERATURE,
        )

        ai_response = response.choices[0].message.content
        return ai_response.strip() or _fallback_response(user_input)

    except Exception as e:
        print(f"Error generating response: {e}")
        return _fallback_response(user_input)


def get_opening_message() -> str:
    """Get initial greeting message"""
    return INITIAL_GREETING
