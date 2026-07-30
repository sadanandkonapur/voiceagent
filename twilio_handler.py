"""Twilio Phone Call Handler"""
import os
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse
from config import (
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN,
    TWILIO_PHONE_NUMBER,
    YOUR_PHONE_NUMBER,
    NGROK_URL,
)
from ai_conversation import get_opening_message


def get_public_base_url():
    """Return a normalized public base URL for Twilio webhooks."""
    base_url = (NGROK_URL or os.getenv("VERCEL_URL") or "http://localhost:5000").strip()

    if not base_url.startswith(("http://", "https://")):
        base_url = f"https://{base_url.lstrip('/')}"

    return base_url.rstrip("/")


def initialize_twilio_client():
    """Initialize Twilio client"""
    return Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


def make_phone_call():
    """Initiate an outgoing phone call to YOUR_PHONE_NUMBER using the interactive speech flow."""
    try:
        client = initialize_twilio_client()

        callback_url = f"{get_public_base_url()}/handle-call"

        if NGROK_URL.startswith("http://localhost") or NGROK_URL.startswith("http://127.0.0.1"):
            twiml = f'''<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="Polly.Joanna">{get_opening_message()}</Say>
    <Gather input="speech" action="{NGROK_URL}/process-speech" method="POST" timeout="8" speechTimeout="auto">
        <Say voice="Polly.Joanna">Please tell me what you would like to ask or talk about.</Say>
    </Gather>
    <Say voice="Polly.Joanna">I didn't catch that. Please try again.</Say>
    <Hangup/>
</Response>'''

            call = client.calls.create(
                to=YOUR_PHONE_NUMBER,
                from_=TWILIO_PHONE_NUMBER,
                twiml=twiml,
            )
        else:
            call = client.calls.create(
                to=YOUR_PHONE_NUMBER,
                from_=TWILIO_PHONE_NUMBER,
                url=callback_url,
                method="POST",
                timeout=60,
            )

        print(f"✓ Call initiated! Call SID: {call.sid}")
        return call.sid

    except Exception as e:
        print(f"Error making call: {e}")
        return None


def normalize_phone_number(phone_number: str):
    """Normalize phone number to E.164 format (+91<10-digit-number>)
    
    Accepts 10-digit mobile numbers and adds +91 country code.
    
    Args:
        phone_number: 10-digit mobile number
    
    Returns:
        Normalized phone number in E.164 format (e.g., +919876543210)
    """
    # Remove all non-digit characters
    digits_only = ''.join(c for c in phone_number if c.isdigit())
    
    # Must be exactly 10 digits
    if len(digits_only) != 10:
        raise ValueError(f"Phone number must be exactly 10 digits, got {len(digits_only)}")
    
    # Add India country code +91
    normalized = '+91' + digits_only
    
    return normalized


def make_phone_call_to_customer(customer_number: str):
    """Initiate an outgoing phone call to a customer number using the interactive speech flow.
    
    The call originates FROM the agent's number (YOUR_PHONE_NUMBER) TO the customer.
    
    Args:
        customer_number: 10-digit mobile number (e.g., '9876543210')
    
    Returns:
        The call SID if successful, None otherwise
    """
    try:
        client = initialize_twilio_client()
        
        # Normalize customer number - converts to +91XXXXXXXXXX
        normalized_customer = normalize_phone_number(customer_number)
        
        # YOUR_PHONE_NUMBER is already in E.164 format from .env (e.g., +14784018545)
        normalized_agent = YOUR_PHONE_NUMBER

        callback_url = f"{get_public_base_url()}/handle-call"

        twiml = f'''<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="Polly.Joanna">{get_opening_message()}</Say>
    <Gather input="speech" action="{callback_url}" method="POST" timeout="8" speechTimeout="auto">
        <Say voice="Polly.Joanna">Please tell me what you would like to ask or talk about.</Say>
    </Gather>
    <Say voice="Polly.Joanna">I didn't catch that. Please try again.</Say>
    <Hangup/>
</Response>'''

        # Call FROM agent's number TO customer's number
        call = client.calls.create(
            to=normalized_customer,           # Customer being called
            from_=normalized_agent,            # Agent's number (YOUR_PHONE_NUMBER)
            twiml=twiml,
        )

        print(f"✓ Call initiated FROM {normalized_agent} TO {normalized_customer}! Call SID: {call.sid}")
        return call.sid

    except Exception as e:
        print(f"Error making call to {customer_number}: {e}")
        return None


def handle_call_response():
    """Generate TwiML response for Twilio call"""
    response = VoiceResponse()
    
    # Play opening message
    opening_msg = get_opening_message()
    response.say(opening_msg, voice="Polly.Joanna")
    
    # Record user response (up to 10 seconds)
    response.record(
        action="/process-recording",
        method="POST",
        max_speech_time=10,
        speech_timeout="auto",
    )
    
    return str(response)


def end_phone_call(call_sid: str):
    """End an ongoing call
    
    Args:
        call_sid: The Twilio call SID to end
    
    Returns:
        True if successful, False otherwise
    """
    try:
        client = initialize_twilio_client()
        call = client.calls(call_sid).update(status="completed")
        print(f"✓ Call ended: {call_sid}")
        return True
    except Exception as e:
        print(f"Error hanging up: {e}")
        return False


# Keep the old function name for backward compatibility
def hangup_call(call_sid: str):
    """Hangup an ongoing call (deprecated, use end_phone_call instead)"""
    return end_phone_call(call_sid)

