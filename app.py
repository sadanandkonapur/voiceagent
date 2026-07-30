"""Main Flask Application for Voice Agent"""
from flask import Flask, request, jsonify, render_template
from twilio.twiml.voice_response import VoiceResponse
from twilio.rest import Client
from config import (
    FLASK_PORT,
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN,
    TWILIO_PHONE_NUMBER,
    YOUR_PHONE_NUMBER,
    NGROK_URL,
)
from ai_conversation import get_opening_message, generate_response
from twilio_handler import make_phone_call, make_phone_call_to_customer, end_phone_call

app = Flask(__name__, static_folder='static', static_url_path='/static')
conversation_history = []


@app.route("/", methods=["GET"])
def index():
    """Dashboard home page"""
    return render_template('index.html')


# Legacy API endpoint (for backward compatibility)
@app.route("/make-call", methods=["POST"])
def start_call():
    """API endpoint to make a call (legacy)"""
    try:
        call_sid = make_phone_call()
        return jsonify({
            "success": True,
            "message": "Call initiated",
            "call_sid": call_sid
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400


# Dashboard API Endpoints
@app.route("/api/user-info", methods=["GET"])
def get_user_info():
    """Get user's phone number"""
    try:
        return jsonify({
            "success": True,
            "user_phone_number": YOUR_PHONE_NUMBER
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400


@app.route("/api/make-call", methods=["POST"])
def make_call_to_customer():
    """Make a call to a customer number"""
    try:
        data = request.get_json()
        customer_number = data.get('customer_number')
        
        if not customer_number:
            return jsonify({
                "success": False,
                "error": "Customer number is required"
            }), 400
        
        call_sid = make_phone_call_to_customer(customer_number)
        
        if call_sid:
            return jsonify({
                "success": True,
                "message": "Call initiated",
                "call_sid": call_sid
            })
        else:
            return jsonify({
                "success": False,
                "error": "Failed to initiate call"
            }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400


@app.route("/api/end-call", methods=["POST"])
def end_call():
    """End an ongoing call"""
    try:
        data = request.get_json()
        call_sid = data.get('call_sid')
        
        if not call_sid:
            return jsonify({
                "success": False,
                "error": "Call SID is required"
            }), 400
        
        success = end_phone_call(call_sid)
        
        if success:
            return jsonify({
                "success": True,
                "message": "Call ended"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Failed to end call"
            }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400


@app.route("/api/call-status/<call_sid>", methods=["GET"])
def get_call_status(call_sid):
    """Get the status of a call"""
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        call = client.calls(call_sid).fetch()
        
        return jsonify({
            "success": True,
            "status": call.status,
            "duration": call.duration
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400


@app.route("/handle-call", methods=["POST"])
def handle_call():
    """Handle Twilio call - play greeting and collect a spoken response."""
    response = VoiceResponse()
    callback_url = f"{request.url_root.rstrip('/')}/process-speech"

    opening_msg = get_opening_message()
    response.say(opening_msg, voice="Polly.Joanna")

    gather = response.gather(
        action=callback_url,
        method="POST",
        input="speech",
        timeout=8,
        speech_timeout="auto",
        finish_on_key="",
    )
    gather.say("Please tell me what you would like to ask or talk about.", voice="Polly.Joanna")

    response.say("I didn't catch that. Please try again.", voice="Polly.Joanna")
    return str(response)


@app.route("/process-speech", methods=["POST"])
def process_speech():
    """Handle the caller's spoken input and respond with a friendly reply."""
    try:
        transcribed_text = request.form.get("SpeechResult", "") or request.form.get("TranscriptionText", "")
        print(f"User said: {transcribed_text}")

        if transcribed_text:
            conversation_history.append({"role": "user", "content": transcribed_text})
            ai_response = generate_response(transcribed_text, conversation_history)
            conversation_history.append({"role": "assistant", "content": ai_response})
            print(f"AI says: {ai_response}")
        else:
            ai_response = "I didn't catch that. Please say your question again."

        response = VoiceResponse()
        response.say(ai_response, voice="Polly.Joanna")

        gather = response.gather(
            action=f"{request.url_root.rstrip('/')}/process-speech",
            method="POST",
            input="speech",
            timeout=8,
            speech_timeout="auto",
            finish_on_key="",
        )
        gather.say("Is there anything else you would like to ask?", voice="Polly.Joanna")

        return str(response)

    except Exception as e:
        print(f"Error processing speech: {e}")
        response = VoiceResponse()
        response.say("Sorry, I had trouble understanding that. Please try again.", voice="Polly.Joanna")
        return str(response)


@app.route("/status", methods=["GET"])
def status():
    """Check service status"""
    return jsonify({
        "status": "running",
        "conversation_history": len(conversation_history),
        "service": "Voice Agent API"
    })


if __name__ == "__main__":
    print("🚀 Voice Agent Starting...")
    print(f"📞 Phone Number: {YOUR_PHONE_NUMBER}")
    print(f"🔧 Server running on port {FLASK_PORT}")
    print(f"ℹ️  Make sure to expose with ngrok: ngrok http {FLASK_PORT}")
    
    app.run(debug=True, host="0.0.0.0", port=FLASK_PORT)
