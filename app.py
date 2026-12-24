"""Main Flask application for the browser voice agent."""
import os
import socket
import sys

from flask import Flask, jsonify, request, send_from_directory

from ai_conversation import AI_PROVIDER, generate_response, get_opening_message, wants_to_end_call
from config import ASSISTANT_NAME, FLASK_PORT, ROOT_DIR
from conversation_store import clear_session, get_history, save_exchange, saved_reply

app = Flask(__name__, static_folder=None)


@app.route("/", methods=["GET"])
def index():
    return send_from_directory(ROOT_DIR / "public", "index.html")


@app.route("/style.css", methods=["GET"])
def public_css():
    return send_from_directory(ROOT_DIR / "public", "style.css")


@app.route("/script.js", methods=["GET"])
def public_js():
    return send_from_directory(ROOT_DIR / "public", "script.js")


ICON_FILES = {"favicon.ico", "icon-192.png", "apple-touch-icon.png"}


@app.route("/<name>", methods=["GET"])
def public_icon(name):
    if name not in ICON_FILES:
        return jsonify({"success": False, "error": "Not found"}), 404
    return send_from_directory(ROOT_DIR / "public", name, max_age=86400)


@app.route("/api/user-info", methods=["GET"])
def get_user_info():
    return jsonify({
        "success": True,
        "assistant_name": ASSISTANT_NAME,
        "ai_provider": AI_PROVIDER,
        "greeting": get_opening_message(),
    })


def _chat_context(messages: list) -> list:
    """Only send conversational text to the model, without storage metadata."""
    if not isinstance(messages, list):
        raise ValueError("Invalid chat history.")
    context = []
    for message in messages[-14:]:
        if (
            not isinstance(message, dict)
            or message.get("role") not in ("user", "assistant")
            or not isinstance(message.get("content"), str)
        ):
            raise ValueError("Invalid chat history.")
        context.append({"role": message["role"], "content": message["content"]})
    return context


@app.route("/api/chat", methods=["POST"])
def browser_chat():
    try:
        data = request.get_json(silent=True) or {}
        if not isinstance(data, dict) or any(
            not isinstance(data.get(key, ""), str) for key in ("message", "session_id", "request_id")
        ):
            return jsonify({"success": False, "error": "Invalid chat request."}), 400
        user_text = (data.get("message") or "").strip()
        session_id = (data.get("session_id") or "browser").strip() or "browser"

        if not user_text:
            return jsonify({"success": False, "error": "Please ask a question."}), 400

        request_id = (data.get("request_id") or "").strip()
        stored = get_history(session_id)
        reply = saved_reply(stored, request_id, user_text)
        if reply is None:
            # The browser can continue a conversation on a fresh Vercel instance.
            # Older clients send a different history format and use the store.
            history = data.get("history", stored) if request_id else stored
            context = _chat_context(history)
            context.append({"role": "user", "content": user_text})
            reply = generate_response(user_text, context)
            reply = save_exchange(session_id, user_text, reply, request_id)

        return jsonify({
            "success": True,
            "reply": reply,
            "ended": wants_to_end_call(user_text),
            "session_id": session_id,
        })
    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except Exception:
        app.logger.exception("Chat request failed")
        return jsonify({"success": False, "error": "Could not get an answer. Please retry."}), 500


@app.route("/api/clear", methods=["POST"])
def clear_chat():
    data = request.get_json(silent=True) or {}
    clear_session((data.get("session_id") or "").strip())
    return jsonify({"success": True})


@app.route("/status", methods=["GET"])
@app.route("/health", methods=["GET"])
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "Voice Agent API",
        "assistant": ASSISTANT_NAME,
        "ai_provider": AI_PROVIDER,
    })


def _port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.settimeout(1)
        return probe.connect_ex(("127.0.0.1", port)) == 0


if __name__ == "__main__":
    # Windows lets two copies share a port, and the older one keeps answering.
    if not os.getenv("WERKZEUG_RUN_MAIN") and _port_in_use(FLASK_PORT):
        sys.exit(
            f"Port {FLASK_PORT} is already in use, probably by another copy of this app. "
            "Stop it with Ctrl+C in its terminal, then run this again."
        )
    print("Voice Agent starting...")
    print(f"AI provider: {AI_PROVIDER}")
    print(f"Open http://localhost:{FLASK_PORT}")
    app.run(debug=os.getenv("FLASK_DEBUG") == "1", host="0.0.0.0", port=FLASK_PORT)
