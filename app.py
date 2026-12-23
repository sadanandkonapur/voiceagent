"""Main Flask Application for Voice Agent."""
import os

from flask import Flask, jsonify, request, send_from_directory
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse

from ai_conversation import generate_response, get_opening_message, wants_to_end_call
from config import (
    ASSISTANT_NAME,
    FLASK_PORT,
    OPENAI_API_KEY,
    ROOT_DIR,
    SPEECH_LANGUAGE,
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN,
    TWILIO_PHONE_NUMBER,
    VOICE_NAME,
    YOUR_PHONE_NUMBER,
)
from conversation_store import append_turn, get_call, list_recent_calls, start_call, update_call
from twilio_handler import (
    end_phone_call,
    get_public_base_url,
    make_phone_call,
    make_phone_call_to_customer,
)

app = Flask(
    __name__,
    static_folder=str(ROOT_DIR / "static"),
    static_url_path="/static",
)


def _twiml_response(voice_response: VoiceResponse):
    return str(voice_response), 200, {"Content-Type": "application/xml"}


def _gather(response: VoiceResponse, prompt: str):
    gather = response.gather(
        action=f"{get_public_base_url()}/process-speech",
        method="POST",
        input="speech",
        timeout=6,
        speech_timeout="auto",
        language=SPEECH_LANGUAGE,
    )
    gather.say(prompt, voice=VOICE_NAME)
    return gather


@app.route("/", methods=["GET"])
def index():
    return send_from_directory(ROOT_DIR / "public", "index.html")


@app.route("/style.css", methods=["GET"])
def public_css():
    return send_from_directory(ROOT_DIR / "public", "style.css")


@app.route("/script.js", methods=["GET"])
def public_js():
    return send_from_directory(ROOT_DIR / "public", "script.js")


@app.route("/make-call", methods=["POST"])
def start_call_legacy():
    try:
        call_sid, _customer = make_phone_call()
        start_call(call_sid, YOUR_PHONE_NUMBER or "")
        return jsonify({"success": True, "message": "Call initiated", "call_sid": call_sid})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/user-info", methods=["GET"])
def get_user_info():
    public_url = get_public_base_url()
    return jsonify({
        "success": True,
        "assistant_name": ASSISTANT_NAME,
        "user_phone_number": TWILIO_PHONE_NUMBER or YOUR_PHONE_NUMBER,
        "twilio_configured": bool(TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and TWILIO_PHONE_NUMBER),
        "openai_configured": bool(OPENAI_API_KEY and not str(OPENAI_API_KEY).startswith("sk-xxxx")),
        "browser_mode": True,
        "public_url": public_url,
        "webhooks_ready": not ("localhost" in public_url or "127.0.0.1" in public_url),
        "greeting": get_opening_message(),
    })


@app.route("/api/make-call", methods=["POST"])
def make_call_to_customer_route():
    try:
        data = request.get_json(silent=True) or {}
        customer_number = (data.get("customer_number") or "").strip()
        if not customer_number:
            return jsonify({"success": False, "error": "Customer number is required"}), 400

        call_sid, normalized = make_phone_call_to_customer(customer_number)
        start_call(call_sid, normalized)
        return jsonify({
            "success": True,
            "message": "Call initiated",
            "call_sid": call_sid,
            "customer_number": normalized,
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/end-call", methods=["POST"])
def end_call():
    try:
        data = request.get_json(silent=True) or {}
        call_sid = data.get("call_sid")
        if not call_sid:
            return jsonify({"success": False, "error": "Call SID is required"}), 400

        success = end_phone_call(call_sid)
        if success:
            update_call(call_sid, status="completed")
            return jsonify({"success": True, "message": "Call ended"})
        return jsonify({"success": False, "error": "Failed to end call"}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/call-status/<call_sid>", methods=["GET"])
def get_call_status(call_sid):
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        call = client.calls(call_sid).fetch()
        record = get_call(call_sid) or {}
        update_call(call_sid, status=call.status)
        return jsonify({
            "success": True,
            "status": call.status,
            "duration": call.duration,
            "last_user": record.get("last_user", ""),
            "last_ai": record.get("last_ai", ""),
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/calls", methods=["GET"])
def recent_calls():
    return jsonify({"success": True, "calls": list_recent_calls()})


@app.route("/api/chat", methods=["POST"])
def browser_chat():
    """Free browser conversation. No Twilio required."""
    try:
        data = request.get_json(silent=True) or {}
        user_text = (data.get("message") or "").strip()
        history = data.get("history") or []
        session_id = (data.get("session_id") or "browser").strip() or "browser"

        if not user_text:
            return jsonify({"success": False, "error": "Please ask a question."}), 400

        if not get_call(session_id):
            start_call(session_id, "browser")

        append_turn(session_id, "user", user_text)
        stored = get_call(session_id) or {}
        prompt_history = stored.get("history") or history
        reply = generate_response(user_text, prompt_history)
        append_turn(session_id, "assistant", reply)

        ended = wants_to_end_call(user_text)
        if ended:
            update_call(session_id, status="completed")

        return jsonify({
            "success": True,
            "reply": reply,
            "ended": ended,
            "session_id": session_id,
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/handle-call", methods=["POST"])
def handle_call():
    call_sid = request.form.get("CallSid", "")
    if call_sid:
        update_call(call_sid, status="in-progress", last_ai=get_opening_message())
        append_turn(call_sid, "assistant", get_opening_message())

    response = VoiceResponse()
    response.say(get_opening_message(), voice=VOICE_NAME)
    _gather(response, "Please tell me what you would like to ask or talk about.")
    response.say("I didn't catch that. Please call again later. Goodbye.", voice=VOICE_NAME)
    response.hangup()
    return _twiml_response(response)


@app.route("/process-speech", methods=["POST"])
def process_speech():
    try:
        call_sid = request.form.get("CallSid", "")
        transcribed_text = request.form.get("SpeechResult", "") or request.form.get("TranscriptionText", "")
        print(f"User said: {transcribed_text}")

        response = VoiceResponse()
        if transcribed_text:
            if call_sid:
                append_turn(call_sid, "user", transcribed_text)
                record = get_call(call_sid) or {}
                history = record.get("history") or []
            else:
                history = []

            ai_response = generate_response(transcribed_text, history)
            if call_sid:
                append_turn(call_sid, "assistant", ai_response)
            print(f"AI says: {ai_response}")
            response.say(ai_response, voice=VOICE_NAME)

            if wants_to_end_call(transcribed_text):
                response.hangup()
                if call_sid:
                    update_call(call_sid, status="completed")
                return _twiml_response(response)
        else:
            ai_response = "I didn't catch that. Please say your question again."
            response.say(ai_response, voice=VOICE_NAME)

        _gather(response, "Is there anything else you would like to ask?")
        response.say("Thanks for calling. Goodbye.", voice=VOICE_NAME)
        response.hangup()
        return _twiml_response(response)
    except Exception as exc:
        print(f"Error processing speech: {exc}")
        response = VoiceResponse()
        response.say("Sorry, I had trouble understanding that. Please try again.", voice=VOICE_NAME)
        _gather(response, "Please say that again.")
        return _twiml_response(response)


@app.route("/call-status-webhook", methods=["POST"])
def call_status_webhook():
    call_sid = request.form.get("CallSid", "")
    call_status = request.form.get("CallStatus", "")
    if call_sid and call_status:
        update_call(call_sid, status=call_status)
    return ("", 204)


@app.route("/status", methods=["GET"])
@app.route("/health", methods=["GET"])
@app.route("/api/health", methods=["GET"])
def health():
    public_url = get_public_base_url()
    return jsonify({
        "status": "ok",
        "service": "Voice Agent API",
        "assistant": ASSISTANT_NAME,
        "twilio_configured": bool(TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and TWILIO_PHONE_NUMBER),
        "openai_configured": bool(OPENAI_API_KEY and not str(OPENAI_API_KEY).startswith("sk-xxxx")),
        "public_url": public_url,
        "webhooks_ready": not ("localhost" in public_url or "127.0.0.1" in public_url),
    })


if __name__ == "__main__":
    print("Voice Agent starting...")
    print(f"Caller ID: {TWILIO_PHONE_NUMBER}")
    print(f"Public URL: {get_public_base_url()}")
    print(f"Server running on port {FLASK_PORT}")
    app.run(debug=os.getenv("FLASK_DEBUG") == "1", host="0.0.0.0", port=FLASK_PORT)
