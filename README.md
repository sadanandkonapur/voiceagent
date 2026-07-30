# AI Voice Agent - Make AI Calls to Your Phone

This is a personal AI voice agent that makes phone calls and asks you questions with realistic human voice. The AI listens to your responses and has a natural conversation.

## Features
✅ **AI Calls Your Phone** - Outgoing calls to your number  
✅ **Human-like Voice** - Uses Google Cloud Text-to-Speech  
✅ **AI Conversation** - Powered by OpenAI GPT  
✅ **Speech Recognition** - Transcribes your voice responses  
✅ **Free Tier Friendly** - Uses free/cheap services  

---

## Quick Start (3 Steps)

### Step 1: Get Free Accounts

**Twilio** (Free $15 credit - enough for 100+ calls)
1. Go to https://www.twilio.com/try-twilio
2. Sign up and verify your phone number
3. Get your Account SID, Auth Token, and Phone Number
4. Verify your personal phone number for receiving calls

**OpenAI** (Free tier or pay as you go)
1. Go to https://platform.openai.com/api-keys
2. Create an API key
3. Add $5-10 credit to use their API

**Google Cloud** (Free $300 credit)
1. Go to https://console.cloud.google.com
2. Create a new project
3. Enable "Text-to-Speech API"
4. Create a Service Account and download JSON key

### Step 2: Setup Project

```bash
# Install dependencies
pip install -r requirements.txt

# Copy example env file
copy .env.example .env

# Edit .env with your credentials
# - TWILIO_ACCOUNT_SID = from Twilio dashboard
# - TWILIO_AUTH_TOKEN = from Twilio dashboard
# - TWILIO_PHONE_NUMBER = your Twilio phone number
# - YOUR_PHONE_NUMBER = +1234567890 (your personal number)
# - OPENAI_API_KEY = from OpenAI
# - GOOGLE_APPLICATION_CREDENTIALS = path to JSON key
```

### Step 3: Make Your First Call

**Option A: Simple One-Way Call (Easiest)**
```bash
python simple_caller.py
```
This calls you and says a message (no conversation needed).

**Option B: Two-Way Conversation (Need ngrok)**
```bash
# Install ngrok from https://ngrok.com/download

# Terminal 1: Start the Flask server
python app.py

# Terminal 2: Expose to internet
ngrok http 5000

# Then call the API
curl -X POST http://localhost:5000/make-call
```

---

## File Descriptions

- **app.py** - Main Flask web server (handles two-way conversations)
- **simple_caller.py** - Quick one-way caller (easiest to start)
- **twilio_handler.py** - Twilio integration
- **ai_conversation.py** - OpenAI GPT integration
- **text_to_speech.py** - Google Cloud TTS integration
- **config.py** - All settings and configurations
- **.env** - Your credentials (never commit this!)

---

## Usage Examples

### Example 1: Simple Message Call
```python
from simple_caller import simple_call_with_message

simple_call_with_message("Hi! How are you today?")
```

### Example 2: Call API Endpoint
```bash
curl -X POST http://localhost:5000/make-call
```

### Example 3: Modify Questions
Edit `config.py` and change `QUESTIONS` list:
```python
QUESTIONS = [
    "Hello! How are you doing today?",
    "What is your current business plan?",
    "Tell me about your goals for this year?",
]
```

---

## Cost Breakdown (Monthly)

| Service | Price | Notes |
|---------|-------|-------|
| Twilio | ~$0.013/min | $15 free credit = 1000+ minutes |
| OpenAI GPT-3.5 | ~$0.0005/call | Very cheap, $5 = 10,000 calls |
| Google TTS | Free | 1M chars/month free |
| **Total** | ~**$0.0015/call** | **$1-5/month for personal use** |

---

## Troubleshooting

### "Invalid credentials"
- Check `.env` file has correct values
- Make sure phone numbers include country code (+1 for USA)

### "Call not received"
- Verify your phone number in Twilio console
- Check Twilio account has balance/credits
- Try calling from your Twilio number manually first

### "Audio not working"
- Make sure Google Cloud credentials JSON is valid
- Check TTS API is enabled in Google Cloud

### "ngrok URL keeps changing"
- Use ngrok paid plan for permanent URL, or
- Update `.env` NGROK_URL after each restart

---

## Next Steps

1. ✅ **Get accounts and credentials**
2. ✅ **Update `.env` file**
3. ✅ **Run `python simple_caller.py`** (test call)
4. 🔄 **Modify questions in `config.py`**
5. 📞 **Start making calls!**

---

## Free Tier Limits

- Twilio: 100+ calls with free credit
- OpenAI: $5 free = 10,000+ calls
- Google TTS: 1M characters free per month
- **You can make 100+ free calls** with this setup!

---

## Support

For issues:
- Twilio Docs: https://www.twilio.com/docs
- OpenAI API: https://platform.openai.com/docs
- Google TTS: https://cloud.google.com/text-to-speech/docs

---

**Made with ❤️ for personal AI voice interactions**
