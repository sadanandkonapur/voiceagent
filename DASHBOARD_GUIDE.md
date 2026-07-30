# Voice Agent Dashboard

A modern web-based dashboard for managing and making AI-powered voice calls using Twilio.

## Features

✨ **Beautiful UI Dashboard**
- Real-time call status monitoring
- Display of your own phone number
- Input field for customer phone numbers
- Call duration tracking
- Call SID tracking
- Error/success notifications

📞 **Call Management**
- Initiate calls with a single click
- Support for dynamic customer numbers
- End calls mid-conversation
- Automatic phone number formatting
- Call status polling

🎨 **Modern Design**
- Dark theme with gradient accents
- Responsive mobile-friendly layout
- Smooth animations and transitions
- Real-time status updates
- Professional UI/UX

## How to Use

### 1. **Start the Application**

```bash
python app.py
```

The dashboard will be available at `http://localhost:5000`

### 2. **Dashboard Interface**

The dashboard has the following sections:

#### Your Phone Number
- Displays your configured phone number (from `YOUR_PHONE_NUMBER` in `.env`)
- Shows your Caller ID for outgoing calls

#### Customer Number Input
- Enter the phone number of the customer/person you want to call
- Supports various formats:
  - `+1 (555) 123-4567`
  - `5551234567`
  - `+15551234567`
  - `555-123-4567`
- The number is automatically formatted as you type

#### Status Display
- Shows real-time call status
- Color-coded indicators:
  - 🟢 Green: Ready to make a call
  - 🔵 Blue: Call in progress
  - 🔴 Red: Error state

#### Call Button
- Click to initiate a call to the entered customer number
- Button is disabled during active calls
- Press Enter after typing the number for quick calling

#### Call Information
- Shows Call SID (Twilio identifier)
- Tracks call duration in MM:SS format
- Updates in real-time during the call

#### End Call Button
- Appears during an active call
- Click to terminate the call
- Automatically hidden when call ends

### 3. **Phone Number Format Requirements**

The application accepts multiple phone number formats and will normalize them:

- **US Numbers**: `5551234567`, `(555) 123-4567`, `555-123-4567`
- **International**: `+1 5551234567`, `+44 20 7946 0958`
- **Formatted**: `+1 (555) 123-4567`

**Minimum requirement**: 10 digits (for US numbers)

### 4. **Error Handling**

The dashboard provides helpful error messages:
- ❌ Empty customer number
- ❌ Invalid phone number format
- ❌ Connection errors
- ❌ Call initiation failures

## Environment Setup

Make sure your `.env` file contains:

```
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
YOUR_PHONE_NUMBER=+1234567891
NGROK_URL=http://localhost:5000
FLASK_PORT=5000
```

## API Endpoints

### Dashboard
- `GET /` - Main dashboard page

### User Info
- `GET /api/user-info` - Get user's phone number

### Call Management
- `POST /api/make-call` - Initiate a call to a customer number
  - Body: `{"customer_number": "+1234567890"}`
  
- `POST /api/end-call` - End an ongoing call
  - Body: `{"call_sid": "CA..."}`
  
- `GET /api/call-status/<call_sid>` - Check call status

### Legacy Endpoints
- `POST /make-call` - Legacy call endpoint (deprecated)
- `POST /handle-call` - Twilio callback handler
- `POST /process-speech` - Speech processing callback
- `GET /status` - Service status

## Technical Stack

**Frontend:**
- HTML5
- CSS3 (modern styling with gradients, animations)
- Vanilla JavaScript (no dependencies)

**Backend:**
- Python 3
- Flask 3.0.0
- Twilio SDK 8.10.0
- OpenAI API

**Infrastructure:**
- Twilio for voice calls
- ngrok for tunneling (development)
- Flask development server

## File Structure

```
voiceagent/
├── app.py                  # Main Flask application
├── twilio_handler.py       # Twilio call management
├── ai_conversation.py      # AI response generation
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html         # Dashboard HTML
└── static/
    ├── style.css          # Dashboard styling
    └── script.js          # Dashboard JavaScript
```

## Keyboard Shortcuts

- **Enter**: Start call after entering customer number
- **Tab**: Navigate between input fields

## Troubleshooting

### "Please enter a customer phone number"
- Make sure you've entered a valid phone number
- Check the format requirements above

### "Failed to connect to server"
- Ensure Flask is running (`python app.py`)
- Check your internet connection
- Verify ngrok URL in `.env` is correct

### "Call failed to initiate"
- Check Twilio credentials in `.env`
- Verify account has sufficient balance
- Ensure phone numbers are valid and in correct format

### "Call status not updating"
- Dashboard polls every 5 seconds
- Wait a moment for status to refresh
- Check browser console for errors (F12)

## Development Notes

- The dashboard automatically formats phone numbers as you type
- Call duration updates every second
- Status polls every 5 seconds
- All API calls include error handling with user-friendly messages
- Responsive design works on desktop, tablet, and mobile devices

## Future Enhancements

- Call history and logs
- Contact list management
- Call recording storage
- Real-time audio/video preview
- Analytics and reporting
- Multi-user support
- WhatsApp integration
