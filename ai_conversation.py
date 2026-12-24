"""Replies from Groq's free plan, with a Wikipedia explainer as the backup."""
import re

import requests

from config import (
    ASSISTANT_GOAL,
    ASSISTANT_NAME,
    ASSISTANT_PERSONALITY,
    GROQ_API_KEY,
    GROQ_MODEL,
    INITIAL_GREETING,
    MAX_TOKENS,
    TEMPERATURE,
)

# Groq's address contains "openai/v1" because it accepts the same request format.
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
AI_PROVIDER = "groq" if GROQ_API_KEY and not GROQ_API_KEY.startswith("gsk_xxxx") else "wikipedia"

SYSTEM_PROMPT = f"""You are a friendly and professional AI voice assistant named {ASSISTANT_NAME}.
You talk with people in a web browser. Talk the way a friendly person talks: short sentences, everyday words and contractions, not a textbook.
Keep replies to two or three sentences, under 50 words, unless the person asks for more detail.
If the user asks a question, explain the answer directly. Do not dodge, stall, or say you are only listening.
Be {ASSISTANT_PERSONALITY}.
Your goal is to {ASSISTANT_GOAL}.
If the user wants to end the conversation, say a short goodbye.
Avoid robotic phrasing. Always be respectful and never pushy.
Your words are read aloud, so reply in plain sentences with no markdown, lists or symbols."""

WIKI_HEADERS = {"User-Agent": "NoraVoiceAgent/1.0 (free browser demo)"}
# Words people say before the actual topic, such as "can you tell me about".
SPOKEN_OPENERS = re.compile(
    r"^(?:(?:hey|hi|hello|ok|okay|so|nora\.ai|nora ai|nora|bro|please|can you|could you|will you|i want to know|i want to|"
    r"tell me|give me|explain|describe|define|definition of|more about|something about|about|"
    r"what is|what are|what's|whats|who is|who was|who are|the|a|an)(?:[\s,]+|$))+",
    re.IGNORECASE,
)


def _clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def _shorten(text: str, limit: int = 420) -> str:
    cleaned = _clean_text(text)
    if len(cleaned) <= limit:
        return cleaned
    cut = cleaned[:limit].rsplit(" ", 1)[0]
    return f"{cut}..."


# Words people put around a goodbye or a greeting without changing what it means.
FILLER_WORDS = (
    r"ok|okay|alright|thanks|thank you|so much|well|now|please|then|nora ai|nora|bro|for now|yes|no|"
    r"hi|hello|hey|can you|could you|i want to|let's|lets|have a (?:nice|good) (?:day|one)"
)
END_PHRASES = (
    r"bye|goodbye|good bye|see you(?: later)?|see ya|talk to you later|i have to go|gotta go|"
    r"hang up|that's all|thats all|stop talking|stop the call|end the call|end call|end the conversation"
)


def _says_only(user_input: str, phrases: str) -> bool:
    """True when the whole message is one of the phrases, not just containing it."""
    lowered = (user_input or "").lower().replace("\u2019", "'")
    words = " ".join(re.sub(r"[^a-z0-9' ]+", " ", lowered).split())
    pattern = rf"(?:(?:{FILLER_WORDS}) )*(?:{phrases})(?: (?:{phrases}|{FILLER_WORDS}))*"
    return re.fullmatch(pattern, words) is not None


def _plain_speech(text: str) -> str:
    """Remove markdown so it is not shown or read aloud as symbols."""
    text = re.sub(r"(?m)^\s*(?:#+|[-*\u2022])\s+", "", text)
    text = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: m.group(1) or m.group(2), text)
    text = re.sub(r"(?<!\w)\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"\1", text)
    # Special hyphens and spaces can make the voice stumble.
    text = text.replace("\u2011", "-").replace("\u202f", " ")
    return _clean_text(text.replace("`", ""))


def _search_query(user_input: str) -> str:
    """Turn a spoken question into what we ask Wikipedia to search for."""
    topic = SPOKEN_OPENERS.sub("", _clean_text(user_input).rstrip("?.!"))
    # "why is the sky blue" needs the whole question; "sky blue" alone is a colour.
    if topic.lower().startswith("why "):
        return topic
    how = re.match(r"how (?:(?:does|do|is|are|did|can) )?(.+)", topic, re.IGNORECASE)
    if how:
        # "how does rain form" is about rain, not the words "rain form".
        topic = SPOKEN_OPENERS.sub("", how.group(1))
        topic = re.sub(r"\s+(?:form|forms|formed|work|works|help|helps|happen|happens|made)$", "", topic)
    return topic


def _wikipedia_explain(user_input: str) -> str | None:
    query = _search_query(user_input)
    if len(query) < 2 or query.lower() in {"he", "she", "it", "they", "him", "her", "this", "that"}:
        return None

    try:
        # One request: full-text search plus the intro of the best match.
        response = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "generator": "search",
                "gsrsearch": query,
                "gsrlimit": 1,
                "gsrnamespace": 0,
                "prop": "extracts",
                "exintro": 1,
                "explaintext": 1,
                "format": "json",
            },
            headers=WIKI_HEADERS,
            timeout=4,
        )
        response.raise_for_status()
        pages = response.json().get("query", {}).get("pages", {})
        if not pages:
            return None

        page = next(iter(pages.values()))
        title = page.get("title", "")
        # Drop bracketed pronunciations and dates, which sound odd read aloud.
        extract = _clean_text(re.sub(r"\s*\([^()]*\)", "", page.get("extract") or ""))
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

    if _says_only(text, r"thank you|thanks(?: a lot)?|thank you (?:so|very) much"):
        return "You're welcome. What else would you like to know?"
    if _says_only(text, r"hi|hello|hey"):
        return f"Hi, I'm {ASSISTANT_NAME}. What would you like to know?"
    if _says_only(text, r"how are you(?: doing)?(?: today)?|how do you do"):
        return f"I'm {ASSISTANT_NAME}, and I'm doing well. What would you like me to explain?"
    if _says_only(text, r"what is your name|what's your name|whats your name|tell me your name|who are you|your name"):
        return f"I'm {ASSISTANT_NAME}, a free browser voice assistant. Ask me a question and I will explain it."
    if wants_to_end_call(text):
        return "Thanks for talking with me. Take care, and goodbye."
    if _says_only(text, r"help(?: me)?|i need help|what can you do|how do you work|how can you help(?: me)?"):
        return (
            "I can listen in your browser and explain what you ask. "
            "Try questions like what is photosynthesis, who is APJ Abdul Kalam, or how does rain form."
        )

    if len(text) >= 3:
        explained = _wikipedia_explain(text)
        if explained:
            return explained

    # Do not repeat the question back: a mic could hear it and ask it again.
    return "Sorry, I couldn't answer that just now. Give me a minute and ask again."


def _ask_groq(messages: list) -> str:
    body = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": TEMPERATURE,
        "max_completion_tokens": max(MAX_TOKENS, 600),
    }
    if GROQ_MODEL.startswith("openai/gpt-oss"):
        # These models think before answering; keep that short and out of the reply.
        body.update(reasoning_effort="low", include_reasoning=False)

    # No retries: on a rate limit we use Wikipedia instead of making the person wait.
    response = requests.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
        json=body,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"] or ""


def generate_response(user_input: str, conversation_history: list | None = None) -> str:
    if AI_PROVIDER != "groq":
        return _fallback_response(user_input)

    try:
        history = list(conversation_history or [])
        messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history]

        latest = {"role": "user", "content": user_input}
        if not history or history[-1] != latest:
            messages.append(latest)

        return _plain_speech(_ask_groq(messages)) or _fallback_response(user_input)
    except Exception as exc:
        print(f"Groq request failed: {exc}")
        return _fallback_response(user_input)


def get_opening_message() -> str:
    return INITIAL_GREETING


def wants_to_end_call(user_input: str) -> bool:
    return _says_only(user_input, END_PHRASES)
