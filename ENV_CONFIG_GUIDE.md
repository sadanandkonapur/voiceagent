# Configuration Guide - Voice Agent Dashboard

## Environment Variables (.env)

Your `.env` file should contain these settings:

```env
# Twilio Account Details
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890

# Your Agent Number (the number making calls FROM)
YOUR_PHONE_NUMBER=+919876543210

# Server Configuration
NGROK_URL=http://localhost:5000
FLASK_PORT=5000

# OpenAI Configuration
OPENAI_API_KEY=sk-...

# Voice Configuration (optional)
VOICE_GENDER=FEMALE
VOICE_SPEED=0.9
VOICE_PITCH=0.0

# AI Configuration (optional)
MODEL=gpt-3.5-turbo
MAX_TOKENS=150
TEMPERATURE=0.7
ASSISTANT_NAME=Sandy
ASSISTANT_PERSONALITY=friendly, warm, helpful, and conversational
ASSISTANT_GOAL=help the caller feel comfortable and answer their questions clearly
INITIAL_GREETING=Hi there, this is Sandy. I'm happy to talk with you today. How can I help you?
```

---

## Phone Number Setup

### Important: YOUR_PHONE_NUMBER (Agent's Number)

This is the number that will show as the **Caller ID** when making calls.

#### For India
```env
YOUR_PHONE_NUMBER=+919876543210
```
- Format: `+91` followed by 10 digits
- Example: `+919876543210` or `+91 98765 43210`

#### For USA
```env
YOUR_PHONE_NUMBER=+12125551234
```
- Format: `+1` followed by 10 digits
- Example: `+12125551234` or `+1 (212) 555-1234`

#### For Other Countries
```env
YOUR_PHONE_NUMBER=+<country_code><number>
```
- UK: `+441632960000`
- Canada: `+14165551234`
- Australia: `+61291234567`

---

### TWILIO_PHONE_NUMBER

This is your Twilio account's phone number (required for Twilio API).

```env
TWILIO_PHONE_NUMBER=+1234567890
```

**Note**: This can be the same as `YOUR_PHONE_NUMBER` or different depending on your Twilio setup.

---

## Call Flow

When you make a call through the dashboard:

```
┌──────────────────────────────────────────────┐
│ Dashboard                                    │
├──────────────────────────────────────────────┤
│ Your Phone Number (Agent):                   │
│ YOUR_PHONE_NUMBER = +919876543210            │
│                                              │
│ Customer Phone Number (Input):               │
│ Customer = +919999999999                     │
└──────────────────────────────────────────────┘
              │
              │ Click "Start Call"
              ↓
┌──────────────────────────────────────────────┐
│ Twilio API Call Created                      │
│ from_   = +919876543210 (YOUR_PHONE_NUMBER)  │
│ to_     = +919999999999 (Customer Input)     │
└──────────────────────────────────────────────┘
              │
              │ Ring...
              ↓
┌──────────────────────────────────────────────┐
│ Customer's Phone                             │
│ Caller ID: +919876543210 (Agent's Number)    │
└──────────────────────────────────────────────┘
```

---

## Supported Phone Number Formats

### India Numbers

Your dashboard accepts all these India formats:

```
9876543210              ✅ 10 digits → +919876543210
98765 43210            ✅ 10 digits spaced → +919876543210
98765-43210            ✅ 10 digits dashed → +919876543210
+91 98765 43210        ✅ Full format → +919876543210
+919876543210          ✅ E.164 format → +919876543210
0 98765 43210          ✅ With leading 0 → +919876543210
```

### USA Numbers

```
5551234567             ✅ 10 digits → +15551234567
(555) 123-4567         ✅ US format → +15551234567
555-123-4567           ✅ Dashed → +15551234567
+1 (555) 123-4567      ✅ Full format → +15551234567
+15551234567           ✅ E.164 format → +15551234567
```

### International Numbers

```
+441632960000          ✅ UK
+33123456789           ✅ France
+61291234567           ✅ Australia
+81312345678           ✅ Japan
+886212345678          ✅ Taiwan
```

---

## Setting Up India Numbers

### Step 1: Get Twilio Account
1. Sign up at https://www.twilio.com
2. Verify your phone number
3. Add payment method

### Step 2: Configure for India

#### Option A: Buy India Number (Recommended)
```
1. Go to Twilio Console → Phone Numbers → Buy Numbers
2. Select Country: India
3. Choose a number
4. Set as YOUR_PHONE_NUMBER in .env
```

#### Option B: Use Your Personal Number
```
1. Add your personal India number to Twilio
2. Get it verified
3. Use in YOUR_PHONE_NUMBER in .env
```

### Step 3: Update .env

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890  # Your Twilio account number
YOUR_PHONE_NUMBER=+919876543210   # Your India agent number
```

### Step 4: Test Call

1. Start the app: `python app.py`
2. Open dashboard: `http://localhost:5000`
3. Enter customer number: `9999999999`
4. Click "Start Call"

---

## Country Codes Reference

| Country | Code | Example | 
|---------|------|---------|
| India | +91 | +919876543210 |
| USA | +1 | +12125551234 |
| Canada | +1 | +14165551234 |
| UK | +44 | +441632960000 |
| Australia | +61 | +61291234567 |
| Germany | +49 | +491234567890 |
| France | +33 | +33123456789 |
| Japan | +81 | +81312345678 |
| China | +86 | +8613800138000 |
| Brazil | +55 | +551112345678 |

---

## Troubleshooting

### Call shows wrong caller ID
**Problem**: Customer sees different number than YOUR_PHONE_NUMBER
**Solution**: Ensure YOUR_PHONE_NUMBER is verified in Twilio account

### "Call failed to initiate"
**Problem**: Cannot make calls
**Solution**:
1. Check TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN are correct
2. Ensure your Twilio account has balance
3. Verify phone numbers are valid
4. Check country restrictions

### India number not working
**Problem**: Calls to India failing
**Solution**:
1. Verify number format: `+91` + 10 digits
2. Check number starts with valid prefix (98, 99, 97, 96, 95, 94, 93, 92, 91)
3. Ensure Twilio India service is active
4. Contact Twilio support for country restrictions

### Customer sees "Invalid number"
**Problem**: Customer's number not working
**Solution**:
1. Verify digits are correct
2. Remove any leading 0 (for India)
3. Use full format: `+91-10-digit-number`
4. Test with another customer number

---

## Security Notes

1. **Never commit .env file** - Add to .gitignore
2. **Never share TWILIO_AUTH_TOKEN** - Keep it secret
3. **Use environment variables** - Don't hardcode credentials
4. **Rotate tokens regularly** - Change them periodically
5. **Restrict API access** - Only allow your IP in Twilio

---

## Advanced Configuration

### Custom Voice Settings

```env
# Male voice for India
VOICE_GENDER=MALE
VOICE_SPEED=0.95
VOICE_PITCH=0.0

# Female voice, slower speed
VOICE_GENDER=FEMALE
VOICE_SPEED=0.8
VOICE_PITCH=5.0
```

### Custom AI Personality

```env
ASSISTANT_NAME=Raj
ASSISTANT_PERSONALITY=professional, courteous, knowledgeable
ASSISTANT_GOAL=provide excellent customer service
INITIAL_GREETING=Namaste, I am Raj. How can I assist you today?
```

### Production Setup

```env
# Use ngrok for public URL
NGROK_URL=https://your-subdomain.ngrok.io

# Or use your domain
NGROK_URL=https://api.yourdomain.com

# Production port
FLASK_PORT=443
```

---

## Testing Checklist

- [ ] TWILIO_ACCOUNT_SID is set
- [ ] TWILIO_AUTH_TOKEN is set
- [ ] YOUR_PHONE_NUMBER has country code
- [ ] TWILIO_PHONE_NUMBER is verified
- [ ] Account has sufficient balance
- [ ] Phone numbers are valid
- [ ] NGROK_URL is correct
- [ ] .env is in .gitignore
- [ ] Flask starts without errors
- [ ] Dashboard loads at localhost:5000
- [ ] Can make test call

---

For more help, see:
- [Twilio Documentation](https://www.twilio.com/docs)
- [Twilio India Setup](https://www.twilio.com/en-in)
- [QUICKSTART.md](QUICKSTART.md)
- [DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md)
