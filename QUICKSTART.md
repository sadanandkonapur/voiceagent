# Quick Start Guide - Voice Agent Dashboard

## 🚀 Getting Started

### 1. Verify Dependencies
Make sure all Python packages are installed:
```bash
pip install -r requirements.txt
```

### 2. Check Your .env File
Ensure your `.env` file has these values:
```
TWILIO_ACCOUNT_SID=your_sid_here
TWILIO_AUTH_TOKEN=your_token_here
TWILIO_PHONE_NUMBER=+1234567890
YOUR_PHONE_NUMBER=+1234567890
NGROK_URL=http://localhost:5000
FLASK_PORT=5000
```

### 3. Run the Application
```bash
python app.py
```

You should see output like:
```
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on http://127.0.0.1:5000
```

### 4. Open Dashboard
Open your browser and navigate to:
```
http://localhost:5000
```

## 📱 Using the Dashboard

### Step-by-Step:

1. **See Your Number**
   - Your phone number is displayed at the top in the "Your Phone Number" section
   - This is the number calls will come FROM

2. **Enter Customer Number**
   - Click on "Customer Phone Number" input field
   - Type the phone number you want to call
   - Format examples:
     - `+1 (555) 123-4567` ✅
     - `5551234567` ✅
     - `555-123-4567` ✅
   - Number will auto-format as you type

3. **Make the Call**
   - Click the blue "Start Call" button
   - OR press Enter on your keyboard
   - You'll see "Call in progress..." status

4. **Monitor the Call**
   - Watch the call duration count up (MM:SS format)
   - See the Call SID (Twilio's call identifier)
   - Monitor status with the colored indicator

5. **End the Call**
   - Click the red "End Call" button
   - Status will show "Call ended"
   - You can make another call

## ✅ What Happens

When you click "Start Call":

```
User's Dashboard          Twilio Cloud            Customer's Phone
    │                         │                          │
    ├──Start Call────────────→│                          │
    │ (customer #)            │                          │
    │                         ├─────Call Ring────────────→│
    │                         │                          │
    │  ← Call SID ────────────┤                          │
    │  (show in dashboard)    │                          │
    │                         │      ← Customer Answers ──┤
    │  Greeting Plays ←───────├──────────────────────────→│
    │  Duration Tracks        │      AI Conversation ←──→│
    │  Status Updates         │                          │
    │                         │                          │
    ├──End Call────────────→  │                          │
    │                         ├────Hangup────────────────→│
    │  ← Call Ended ──────────┤                          │
```

## 🎯 Common Tasks

### Make a Quick Call
1. Type: `+1 (555) 123-4567`
2. Press: Enter
3. Wait for status to change to "Call in progress..."

### End a Call Early
1. Click "End Call" button
2. Wait for confirmation message

### Call Multiple Numbers
1. Make first call
2. Click "End Call" when done
3. Enter new number
4. Click "Start Call"

### Check Call Details
- **Call SID**: Shown in "Call Information" section
- **Duration**: Updates every second
- **Status**: Color-coded indicator at top

## 🔴 Error Messages & Solutions

| Error | Solution |
|-------|----------|
| "Please enter a customer phone number" | Type a number in the input field |
| "Please enter a valid phone number" | Use at least 10 digits (e.g., 555-123-4567) |
| "Failed to connect to server" | Make sure Flask is running (step 3) |
| "Call failed to initiate" | Check Twilio credentials in .env |

## 💡 Tips & Tricks

**Auto-Formatting**: Numbers automatically format as you type
```
Type: 5551234567
Shows: +1 (555) 123-4567 ✓
```

**Quick Call with Enter Key**: Just press Enter instead of clicking button
```
Type number → Press Enter → Call starts!
```

**Track Multiple Calls**: Each call gets a unique SID you can reference

**Real-Time Updates**: Status and duration update automatically

## 📊 Dashboard Sections

```
┌─────────────────────────────────┐
│  📞 Voice Agent Dashboard       │  ← Header with branding
├─────────────────────────────────┤
│ Your Phone Number               │  ← Your caller ID
│ +1 (555) 000-0000          [ID] │
├─────────────────────────────────┤
│ Customer Phone Number           │  ← Input field
│ [Enter customer number...]      │
├─────────────────────────────────┤
│ ● Ready to make a call          │  ← Status box
├─────────────────────────────────┤
│     [📞 Start Call]             │  ← Action button
├─────────────────────────────────┤
│ [Call Information]              │  ← Shows when calling
│ Call SID: CA123...              │
│ Duration: 02:34                 │
├─────────────────────────────────┤
│     [⏹ End Call]               │  ← Shows when calling
├─────────────────────────────────┤
│ Voice Agent • Powered by Twilio │  ← Footer
└─────────────────────────────────┘
```

## 🔧 Troubleshooting

### Dashboard won't load
- Check: Is `python app.py` running?
- Check: Browser at `http://localhost:5000`?
- Check: Console for errors (F12 → Console tab)

### Can't enter customer number
- Make sure field is focused (click on it)
- Try clearing with Ctrl+A then type

### Calls won't initiate
- Check .env TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN
- Verify TWILIO_PHONE_NUMBER is valid
- Check your Twilio account has balance
- Check YOUR_PHONE_NUMBER is valid

### Can't end call
- Click "End Call" button
- If that doesn't work, reload dashboard
- Old calls will auto-end

## 📚 File Structure

```
voiceagent/
├── app.py                      ← Flask app (start here!)
├── templates/
│   └── index.html              ← Dashboard page
├── static/
│   ├── style.css               ← Styling
│   └── script.js               ← JavaScript logic
├── twilio_handler.py           ← Twilio integration
├── ai_conversation.py          ← AI responses
├── config.py                   ← Settings
├── .env                        ← Your secrets
└── DASHBOARD_GUIDE.md          ← Full documentation
```

## 🎨 Dashboard Features

✨ **Modern Design**
- Dark theme with purple accents
- Smooth animations
- Mobile-friendly responsive layout

🎯 **Real-Time Updates**
- Call duration tracking (updates every second)
- Status changes instantly
- Call SID displayed immediately

🔐 **Smart Validation**
- Phone number format checking
- Auto-formatting as you type
- Helpful error messages

📞 **Call Management**
- Start calls with one click
- End calls mid-conversation
- Track call progress

## 🚨 Important Notes

1. **Twilio Account Required**
   - You need active Twilio account
   - Add credit/balance to make calls
   - Free trial numbers work for testing

2. **Phone Numbers Must Be Valid**
   - Both YOUR_PHONE_NUMBER and customer number must work
   - Testing with Verified Caller IDs only

3. **NGROK for Callbacks**
   - For production, use real NGROK URL
   - For local testing, use http://localhost:5000

4. **Call Duration**
   - Timer starts when call is initiated
   - May not perfectly match Twilio's duration
   - Used for display purposes

## 📞 Next Steps

1. ✅ Start Flask app
2. ✅ Open dashboard in browser
3. ✅ Enter a test phone number
4. ✅ Click "Start Call"
5. ✅ Monitor the call
6. ✅ End the call

**That's it!** Your Voice Agent Dashboard is ready to use! 🎉

---

For more details, see `DASHBOARD_GUIDE.md`
