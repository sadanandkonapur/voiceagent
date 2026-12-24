"""Chat history per browser session, for local and serverless deploys."""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path

import requests

from config import ROOT_DIR, UPSTASH_REDIS_REST_TOKEN, UPSTASH_REDIS_REST_URL

_LOCK = threading.Lock()
_MEMORY = {"sessions": {}}
_MAX_SESSIONS = 50
_MAX_MESSAGES = 16
_TTL_SECONDS = 60 * 60 * 6


def _file_path() -> Path:
    if os.getenv("VERCEL"):
        return Path("/tmp/voiceagent_store.json")
    return ROOT_DIR / "data" / "store.json"


def _redis_enabled() -> bool:
    return bool(UPSTASH_REDIS_REST_URL and UPSTASH_REDIS_REST_TOKEN)


def _redis_headers():
    return {
        "Authorization": f"Bearer {UPSTASH_REDIS_REST_TOKEN}",
        "Content-Type": "application/json",
    }


def _redis_command(*parts):
    response = requests.post(
        UPSTASH_REDIS_REST_URL.rstrip("/"),
        headers=_redis_headers(),
        json=list(parts),
        # Three store calls plus the model and its fallback must fit in one request.
        timeout=2,
    )
    response.raise_for_status()
    payload = response.json()
    return payload.get("result")


def _load_file():
    path = _file_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _save_file(data):
    path = _file_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def _read_sessions() -> dict:
    if _redis_enabled():
        try:
            raw = _redis_command("GET", "voiceagent:state")
            if raw:
                return json.loads(raw).get("sessions", {})
        except Exception as exc:
            print(f"Redis read failed, using local store: {exc}")
    with _LOCK:
        saved = _load_file().get("sessions")
        if saved is not None:
            _MEMORY["sessions"] = saved
        return dict(_MEMORY["sessions"])


def _write_sessions(sessions: dict):
    with _LOCK:
        _MEMORY["sessions"] = sessions
        try:
            _save_file(_MEMORY)
        except OSError as exc:
            print(f"Local store write failed: {exc}")

    if _redis_enabled():
        try:
            state = json.dumps({"sessions": sessions})
            _redis_command("SET", "voiceagent:state", state, "EX", str(_TTL_SECONDS))
        except Exception as exc:
            print(f"Redis write failed: {exc}")


def get_history(session_id: str) -> list:
    return _read_sessions().get(session_id, [])


def saved_reply(history: list, request_id: str, question: str) -> str | None:
    """Only a retry of the same question may reuse its saved answer."""
    if request_id:
        for user, answer in zip(history, history[1:]):
            if answer.get("request_id") == request_id and answer["role"] == "assistant":
                if user["content"] != question:
                    raise ValueError("Request ID already used for another question.")
                return answer["content"]
    return None


def save_exchange(session_id: str, question: str, reply: str, request_id: str) -> str:
    """Save only complete exchanges, including when a retry overtakes the original."""
    sessions = _read_sessions()
    history = list(sessions.pop(session_id, []))
    previous = saved_reply(history, request_id, question)
    if previous is not None:
        return previous
    history.append({"role": "user", "content": question})
    answer = {"role": "assistant", "content": reply}
    if request_id:
        answer["request_id"] = request_id
    history.append(answer)
    sessions[session_id] = history[-_MAX_MESSAGES:]
    # The newest session is last, so the oldest ones drop off first.
    _write_sessions(dict(list(sessions.items())[-_MAX_SESSIONS:]))
    return reply


def clear_session(session_id: str):
    """Forget one session's messages."""
    sessions = _read_sessions()
    if sessions.pop(session_id, None) is not None:
        _write_sessions(sessions)
