"""AI Conversation Module with OpenAI and a free explainer fallback."""
import re

import requests
from openai import OpenAI

from config import (
    ASSISTANT_GOAL,
    ASSISTANT_NAME,
    ASSISTANT_PERSONALITY,
    INITIAL_GREETING,
    MAX_TOKENS,
    MODEL,
    OPENAI_API_KEY,
    TEMPERATURE,
)

client = (
    OpenAI(api_key=OPENAI_API_KEY)
    if OPENAI_API_KEY and not OPENAI_API_KEY.startswith("sk-xxxx")
    else None
)

SYSTEM_PROMPT = f"""You are a friendly and professional AI voice assistant named {ASSISTANT_NAME}.
You talk with people in a browser or on a phone call. Keep spoken replies clear and useful, usually under 80 words.
If the user asks a question, explain the answer directly. Do not dodge, stall, or say you are only listening.
Be {ASSISTANT_PERSONALITY}.
Your goal is to {ASSISTANT_GOAL}.
If the user wants to end the conversation, say a short goodbye.
Avoid robotic phrasing. Always be respectful and never pushy."""

WIKI_HEADERS = {"User-Agent": "SandyVoiceAgent/1.0 (free browser demo)"}
QUESTION_PREFIXES = (
    "what is",
    "what are",
    "what's",
    "whats",
    "who is",
    "who was",
    "who are",
    "explain",
    "tell me about",
    "tell me what",
    "define",
    "definition of",
    "how does",
    "how do",
    "how is",
    "why is",
    "why do",
    "why does",
    "when did",
    "where is",
)


def _clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def _shorten(text: str, limit: int = 420) -> str:
    cleaned = _clean_text(text)
    if len(cleaned) <= limit:
        return cleaned
    cut = cleaned[:limit].rsplit(" ", 1)[0]
    return f"{cut}..."


def _extract_topic(user_input: str) -> str:
    text = _clean_text(user_input).rstrip("?.!")
    lowered = text.lower()
    for prefix in sorted(QUESTION_PREFIXES, key=len, reverse=True):
        if lowered.startswith(prefix):
            topic = text[len(prefix):].strip(" :,-")
            topic = re.sub(r"^(the|a|an)\s+", "", topic, flags=re.IGNORECASE)
            return topic or text
    return text


def _looks_like_question(user_input: str) -> bool:
    lowered = _clean_text(user_input).lower()
    if "?" in user_input:
        return True
    return any(lowered.startswith(prefix) or f" {prefix} " in f" {lowered} " for prefix in QUESTION_PREFIXES)


def _wikipedia_explain(user_input: str) -> str | None:
    topic = _extract_topic(user_input)
    if len(topic) < 2:
        return None

    try:
        search = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "opensearch",
                "search": topic,
                "limit": 1,
                "namespace": 0,
                "format": "json",
            },
            headers=WIKI_HEADERS,
            timeout=8,
        )
        search.raise_for_status()
        results = search.json()
        titles = results[1] if isinstance(results, list) and len(results) > 1 else []
        if not titles:
            return None

        title = titles[0]
        summary = requests.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(title)}",
            headers=WIKI_HEADERS,
            timeout=8,
        )
        if summary.status_code != 200:
            return None
        extract = _clean_text(summary.json().get("extract") or "")
        if not extract:
            return None
        return f"{title}: {_shorten(extract)}"
    except Exception as exc:
        print(f"Wikipedia lookup failed: {exc}")
        return None


def _fallback_response(user_input: str) -> str:
    text = _clean_text(user_input)
    if not text:
        return "I'm here and ready to chat. Ask me anything you want explained."

    lowered = text.lower()
    if any(phrase in lowered for phrase in ["how are you", "how do you do"]):
        return f"I'm {ASSISTANT_NAME}, and I'm doing well. What would you like me to explain?"
    if any(phrase in lowered for phrase in ["what is your name", "who are you", "your name"]):
        return f"I'm {ASSISTANT_NAME}, a free browser voice assistant. Ask me a question and I will explain it."
    if any(phrase in lowered for phrase in ["bye", "goodbye", "hang up", "that's all", "thats all", "stop talking"]):
        return "Thanks for talking with me. Take care, and goodbye."
    if any(phrase in lowered for phrase in ["help", "what can you do", "how do you work"]):
        return (
            "I can listen in your browser and explain what you ask. "
            "Try questions like what is photosynthesis, who is APJ Abdul Kalam, or how does rain form."
        )

    if _looks_like_question(text) or len(text.split()) >= 2:
        explained = _wikipedia_explain(text)
        if explained:
            return explained

    return (
        f"You asked: {text}. I could not find a clear explanation for that yet. "
        "Try asking it as a what, who, why, or how question."
    )


def generate_response(user_input: str, conversation_history: list | None = None) -> str:
    try:
        history = list(conversation_history or [])

        if client is None:
            return _fallback_response(user_input)

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(history)

        already_has_latest = (
            history
            and history[-1].get("role") == "user"
            and history[-1].get("content") == user_input
        )
        if not already_has_latest:
            messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=max(MAX_TOKENS, 220),
            temperature=TEMPERATURE,
        )
        ai_response = (response.choices[0].message.content or "").strip()
        return ai_response or _fallback_response(user_input)
    except Exception as exc:
        print(f"Error generating response: {exc}")
        return _fallback_response(user_input)


def get_opening_message() -> str:
    return INITIAL_GREETING


def wants_to_end_call(user_input: str) -> bool:
    lowered = (user_input or "").strip().lower()
    endings = [
        "bye",
        "goodbye",
        "hang up",
        "that's all",
        "thats all",
        "stop the call",
        "end the call",
        "stop talking",
    ]
    return any(phrase in lowered for phrase in endings)
