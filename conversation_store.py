"""Per-call conversation storage for local and serverless deploys."""
from __future__ import annotations

import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

import requests

from config import ROOT_DIR, UPSTASH_REDIS_REST_TOKEN, UPSTASH_REDIS_REST_URL

_LOCK = threading.Lock()
_MEMORY = {"calls": {}, "recent": []}
_MAX_RECENT = 20
_TTL_SECONDS = 60 * 60 * 6


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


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
        timeout=8,
    )
    response.raise_for_status()
    payload = response.json()
    return payload.get("result")


def _load_file():
    path = _file_path()
    if not path.exists():
        return {"calls": {}, "recent": []}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"calls": {}, "recent": []}


def _save_file(data):
    path = _file_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def _read_state():
    if _redis_enabled():
        try:
            raw = _redis_command("GET", "voiceagent:state")
            if raw:
                return json.loads(raw)
        except Exception as exc:
            print(f"Redis read failed, using local store: {exc}")
    with _LOCK:
        file_state = _load_file()
        if file_state.get("calls") or file_state.get("recent"):
            _MEMORY["calls"] = file_state.get("calls", {})
            _MEMORY["recent"] = file_state.get("recent", [])
        return {
            "calls": dict(_MEMORY["calls"]),
            "recent": list(_MEMORY["recent"]),
        }


def _write_state(state):
    with _LOCK:
        _MEMORY["calls"] = dict(state.get("calls", {}))
        _MEMORY["recent"] = list(state.get("recent", []))
        try:
            _save_file(_MEMORY)
        except OSError as exc:
            print(f"Local store write failed: {exc}")

    if _redis_enabled():
        try:
            _redis_command("SET", "voiceagent:state", json.dumps(state), "EX", str(_TTL_SECONDS))
        except Exception as exc:
            print(f"Redis write failed: {exc}")


def start_call(call_sid: str, customer_number: str):
    state = _read_state()
    record = {
        "call_sid": call_sid,
        "customer_number": customer_number,
        "history": [],
        "last_user": "",
        "last_ai": "",
        "status": "queued",
        "started_at": _now_iso(),
        "updated_at": _now_iso(),
    }
    state["calls"][call_sid] = record
    recent = [item for item in state["recent"] if item.get("call_sid") != call_sid]
    recent.insert(0, {
        "call_sid": call_sid,
        "customer_number": customer_number,
        "status": "queued",
        "started_at": record["started_at"],
    })
    state["recent"] = recent[:_MAX_RECENT]
    _write_state(state)
    return record


def get_call(call_sid: str):
    state = _read_state()
    return state.get("calls", {}).get(call_sid)


def update_call(call_sid: str, **fields):
    state = _read_state()
    record = state.get("calls", {}).get(call_sid) or {
        "call_sid": call_sid,
        "customer_number": "",
        "history": [],
        "last_user": "",
        "last_ai": "",
        "status": "in-progress",
        "started_at": _now_iso(),
    }
    record.update(fields)
    record["updated_at"] = _now_iso()
    state.setdefault("calls", {})[call_sid] = record

    for item in state.get("recent", []):
        if item.get("call_sid") == call_sid:
            item["status"] = record.get("status", item.get("status"))
            item["customer_number"] = record.get("customer_number") or item.get("customer_number")
            break
    _write_state(state)
    return record


def append_turn(call_sid: str, role: str, content: str):
    record = get_call(call_sid) or update_call(call_sid)
    history = list(record.get("history") or [])
    history.append({"role": role, "content": content})
    fields = {"history": history[-16:]}
    if role == "user":
        fields["last_user"] = content
    elif role == "assistant":
        fields["last_ai"] = content
    return update_call(call_sid, **fields)


def list_recent_calls():
    state = _read_state()
    return state.get("recent", [])
