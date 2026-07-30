"""Simple script to make an outgoing call without Flask setup"""
from twilio.rest import Client
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER, YOUR_PHONE_NUMBER

def simple_call_with_message(message: str):
    """Make a simple call with a message"""
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        # For simple calls without ngrok, use TwiML string directly
        twiml = f'''<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="alice">{message}</Say>
    <Pause length="2"/>
    <Say voice="alice">Thank you! Goodbye.</Say>
    <Hangup/>
</Response>'''
        
        call = client.calls.create(
            to=YOUR_PHONE_NUMBER,
            from_=TWILIO_PHONE_NUMBER,
            twiml=twiml,
        )
        
        print(f"✓ Call made! Call SID: {call.sid}")
        return call.sid
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


if __name__ == "__main__":
    print("📞 Making test call...")
    
    message = "Hello! I'm your student sadanand. How are you doing today? What is your business plan?"
    
    call_sid = simple_call_with_message(message)
    
    if call_sid:
        print(f"✓ Call initiated successfully!")
        print(f"Call ID: {call_sid}")
    else:
        print("Failed to make call")
