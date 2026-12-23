"""Main Flask application for the browser voice agent."""
import os
import socket
import sys

from flask import Flask, jsonify, request, send_from_directory

from ai_conversation import AI_PROVIDER, generate_response, get_opening_message, wants_to_end_call
from config import ASSISTANT_NAME, FLASK_PORT, ROOT_DIR
from conversation_store import append_turn, clear_session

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


@app.route("/api/chat", methods=["POST"])
def browser_chat():
    try:
        data = request.get_json(silent=True) or {}
        user_text = (data.get("message") or "").strip()
        session_id = (data.get("session_id") or "browser").strip() or "browser"

        if not user_text:
            return jsonify({"success": False, "error": "Please ask a question."}), 400

        history = append_turn(session_id, "user", user_text)
        reply = generate_response(user_text, history)
        append_turn(session_id, "assistant", reply)

        return jsonify({
            "success": True,
            "reply": reply,
            "ended": wants_to_end_call(user_text),
            "session_id": session_id,
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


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
