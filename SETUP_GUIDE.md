# Complete Setup Guide - Step by Step

## Step 1: Create Free Accounts

### Twilio Setup (Phone Calling)
1. Go to https://www.twilio.com/try-twilio
2. Click "Sign Up"
3. Verify your email
4. Add your phone number (you'll receive SMS code)
5. Verify phone with code
6. Choose Python as language
7. In dashboard, you'll see:
   - **Account SID** (looks like: ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx)
   - **Auth Token** (looks like: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx)
8. Go to Phone Numbers section
9. Get a Twilio phone number (free one included)
10. Note down your Twilio number (+1xxxxxxx)

### OpenAI Setup (AI Conversation)
1. Go to https://platform.openai.com/api-keys
2. Sign up or login
3. Click "Create new secret key"
4. Copy the key (starts with sk-)
5. Save it somewhere safe
6. Add billing method (you'll need $5-10 credit)

### Google Cloud Setup (Human Voice)
1. Go to https://console.cloud.google.com
2. Click "Create Project"
3. Name it "VoiceAgent"
4. Go to APIs & Services
5. Search for "Text-to-Speech API"
6. Click Enable
7. Go to Service Accounts (in left menu)
8. Click "Create Service Account"
9. Name it "voice-agent"
10. Click "Create and Continue"
11. Skip optional steps
12. Go to Keys tab
13. Click "Add Key" → "Create new key" → JSON
14. Download the JSON file
15. Save to your project folder: `credentials.json`

---

## Step 2: Configure Your Project

### Install Python Dependencies
```bash
cd c:\Users\koona\Desktop\6612\voiceagent
pip install -r requirements.txt
```

### Edit .env File
1. Open `.env` file in VS Code
2. Fill in all the values:

```
# From Twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_PHONE_NUMBER=+12025551234

# Your personal number (include country code)
YOUR_PHONE_NUMBER=+12125551234

# From OpenAI
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Path to Google credentials
GOOGLE_APPLICATION_CREDENTIALS=c:\Users\koona\Desktop\6612\voiceagent\credentials.json

# Keep these as is
FLASK_PORT=5000
NGROK_URL=http://localhost:5000
```

---

## Step 3: Test Your Setup

### Option A: Quick Test (Easiest!)
No ngrok needed, just sends a message:

```bash
python simple_caller.py
```

**You should receive a call in 5-10 seconds!**

✅ If successful: You'll hear an AI voice saying your message

---

### Option B: Advanced Two-Way Call
Requires ngrok for callback URLs:

#### Install ngrok
1. Go to https://ngrok.com/download
2. Download for Windows
3. Extract anywhere
4. Run ngrok.exe

#### Run the app
```bash
# Terminal 1 - Start your app
python app.py

# Terminal 2 - Expose to internet
ngrok http 5000

# You'll see:
# Forwarding    http://xxxxxx.ngrok.io -> http://localhost:5000
```

#### Make a call
```bash
curl -X POST http://localhost:5000/make-call
```

---

## Step 4: Customize Messages

Edit `config.py` to change what the AI says:

```python
QUESTIONS = [
    "Hello! How are you doing today?",
    "What is your current business plan?",
    "Are you interested in our services?",
]
```

Or edit `ai_conversation.py` to change AI personality:

```python
SYSTEM_PROMPT = """You are a friendly AI assistant...
You ask about how the person is doing and their business plans..."""
```

---

## Step 5: Free Tier Estimates

**Twilio Free Trial:** $15 credit
- Cost: $0.013 per minute = 1000+ minutes of calls

**OpenAI API:** 
- Cost: ~$0.0005 per response = 10,000+ conversations

**Google TTS:**
- Cost: FREE for first 1 million characters/month

**Total:** **$0/month** on free tier!

---

## Troubleshooting Checklist

### ❌ "ModuleNotFoundError: No module named..."
**Fix:** Run `pip install -r requirements.txt` again

### ❌ "No credentials provided"
**Fix:** 
- Check `.env` file exists
- Run from project folder
- Check GOOGLE_APPLICATION_CREDENTIALS path

### ❌ "Call not received"
**Fix:**
- Verify phone numbers in `.env` (with +1)
- Check Twilio account has credits
- Make sure YOUR_PHONE_NUMBER is verified in Twilio

### ❌ "OPENAI_API_KEY is invalid"
**Fix:**
- Generate new key at https://platform.openai.com/api-keys
- Make sure you have billing enabled
- Copy full key with no spaces

### ❌ "Cannot import name 'VoiceResponse' from twilio"
**Fix:** Run `pip install --upgrade twilio`

---

## Verify Everything Works

### Check 1: Test Credentials
```python
# Create test.py
from twilio.rest import Client
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
print("✓ Twilio connected")
```

### Check 2: Test OpenAI
```python
# Create test.py
from openai import OpenAI
from config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)
response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Hi"}]
)
print("✓ OpenAI connected")
```

### Check 3: Test Google TTS
```bash
python text_to_speech.py
# Should create audio_xxxxx.mp3 file
```

---

## Next: Make Your First Call

After verifying everything:

```bash
python simple_caller.py
```

**Within 10 seconds, you should receive a call!**

---

## Want Advanced Features?

### Add More Questions
Edit `config.py`:
```python
QUESTIONS = [
    "How are you today?",
    "What brings you to our company?",
    "Are you interested in discussing our plans?",
    "Can I provide you with more information?",
]
```

### Change Voice
Edit `config.py`:
```python
VOICE_GENDER = "MALE"  # Change to MALE or FEMALE
VOICE_SPEED = 0.9      # 0.25 to 4.0
VOICE_PITCH = 2.0      # -20 to 20
```

### Add SMS Follow-up
```python
# In twilio_handler.py
client.messages.create(
    body="Thanks for the call!",
    from_=TWILIO_PHONE_NUMBER,
    to=YOUR_PHONE_NUMBER,
)
```

---

## Support Resources

- **Twilio Help:** https://support.twilio.com
- **OpenAI Issues:** https://platform.openai.com/docs/guides/error-handling
- **Google Cloud:** https://cloud.google.com/support
- **Python:** https://docs.python.org/3/

---

**🎉 You're ready to make AI voice calls!**

Go ahead and run: `python simple_caller.py`
