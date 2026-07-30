# India Phone Setup - Quick Guide

## 📞 Phone Number Explanation

There are **2 important phone numbers**:

### 1️⃣ YOUR_PHONE_NUMBER (Agent's Number - Shows as Caller ID)
```
YOUR_PHONE_NUMBER = +919876543210
                    ↓ This shows when customer receives call
```

This is **YOUR** number - the agent making calls.

**In .env:**
```env
YOUR_PHONE_NUMBER=+919876543210
```

**For India:**
- Format: `+91` + 10 digits
- Your mobile: `9876543210` → becomes `+919876543210`
- Example: `+91 98765 43210`

---

### 2️⃣ Customer Number (Entered in Dashboard)
```
Customer Input = 9999999999
                 ↓ Dashboard converts to
                 +919999999999
                 ↓ Call goes TO this number
```

This is who you're calling.

**In Dashboard:**
1. Displays "Customer Phone Number" input field
2. You type: `9999999999`
3. Gets converted to: `+919999999999`
4. Call is sent TO that number

---

## 🔄 Call Flow Diagram

```
┌─────────────────────────────────────────────────────────┐
│           VOICE AGENT DASHBOARD                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Your Phone Number (Agent's Caller ID):                 │
│  ┌─────────────────────────────────────┐                │
│  │ +919876543210                       │ ← YOUR_NUMBER  │
│  │ (This shows to customer)            │                │
│  └─────────────────────────────────────┘                │
│                                                         │
│  Customer Phone Number (Who to call):                   │
│  ┌──────────────────────────────┐                       │
│  │ [Enter: 9999999999]          │ ← Customer number     │
│  └──────────────────────────────┘                       │
│                                                         │
│  ┌──────────────────────────────┐                       │
│  │    📞 START CALL             │                       │
│  └──────────────────────────────┘                       │
│           │                                             │
└───────────┼─────────────────────────────────────────────┘
            │
            ↓
┌─────────────────────────────────────────────────────────┐
│           TWILIO API                                    │
├─────────────────────────────────────────────────────────┤
│ Call Parameters:                                        │
│  ├─ FROM (Caller ID): +919876543210  ← YOUR_NUMBER    │
│  └─ TO (Customer):    +919999999999  ← Customer input  │
└─────────────────────────────────────────────────────────┘
            │
            ↓ Call initiated
            │
┌─────────────────────────────────────────────────────────┐
│     CUSTOMER'S PHONE (India)                            │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  📞 Incoming Call                                       │
│                                                         │
│  Caller ID: +919876543210  ← They see YOUR number!    │
│            (or: Raj, Agent, etc. if saved)            │
│                                                         │
│  [ Answer ] [ Reject ]                                 │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## ⚙️ Setup for India

### Step 1: In Your .env File
```env
# Your number (10 digits) - will add +91 prefix
YOUR_PHONE_NUMBER=+919876543210

# OR just the 10 digits
YOUR_PHONE_NUMBER=9876543210
```

### Step 2: In Dashboard
```
Customer Phone Number field:

Enter: 9999999999  (just 10 digits)
↓
Auto converts to: +919999999999
↓
Call goes TO this customer
```

### Step 3: What Customer Sees
```
Incoming call from: +919876543210
(That's YOUR_PHONE_NUMBER - your caller ID)
```

---

## ✅ India Number Format Examples

### For YOUR_PHONE_NUMBER (Agent)
```
✅ CORRECT:
+919876543210          (full format)
+91 98765 43210        (spaced)
9876543210             (10 digits, +91 added auto)

❌ WRONG:
09876543210            (leading zero - remove it!)
919876543210           (no + sign, might confuse)
```

### For Customer Numbers (in Dashboard)
```
✅ CORRECT:
9999999999             (10 digits auto → +919999999999)
99999 99999            (spaced, auto → +919999999999)
+919999999999          (full format with country code)
+91 99999 99999        (spaced with country code)

❌ WRONG:
09999999999            (leading zero - NO!)
999 99 9999            (wrong spacing)
919999999999           (no + sign)
```

---

## 🧪 Test Call

### Example Setup
```env
YOUR_PHONE_NUMBER=+919876543210          # Your (Agent's) number
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxxxxxxxxxxxxxxxxx
```

### Example Call
```
1. Start Flask:
   python app.py

2. Open dashboard:
   http://localhost:5000

3. In "Customer Phone Number" field, enter:
   9999999999

4. Click "START CALL"

5. What happens:
   → Call FROM your number (+919876543210)
   → TO customer (+919999999999)
   → Customer sees your caller ID: +919876543210
   → AI greeting plays
```

---

## 🚨 Common Mistakes

### Mistake 1: Using YOUR_PHONE_NUMBER as Customer Number
```
❌ WRONG:
YOUR_PHONE_NUMBER=9876543210
Customer Input=9876543210
Result: Call FROM you TO you (test call)

✅ RIGHT:
YOUR_PHONE_NUMBER=9876543210
Customer Input=9999999999
Result: Call FROM you TO customer
```

### Mistake 2: Forgetting Country Code
```
❌ WRONG:
YOUR_PHONE_NUMBER=9876543210 (no +91)
Customer Input=9999999999
Result: Might auto-add +1 (US) instead of +91 (India)

✅ RIGHT:
YOUR_PHONE_NUMBER=+919876543210 (with +91)
Customer Input=9999999999
Result: Correct - +919999999999
```

### Mistake 3: Leading Zero
```
❌ WRONG:
YOUR_PHONE_NUMBER=09876543210 (leading 0)
Customer Input=09999999999    (leading 0)

✅ RIGHT:
YOUR_PHONE_NUMBER=9876543210 (no leading 0)
Customer Input=9999999999     (no leading 0)
```

---

## 📱 Android/iPhone Caller ID Display

When your customer receives the call:

### Android
```
Incoming call
┌──────────────────────┐
│ +919876543210        │ ← Caller ID (YOUR_NUMBER)
│                      │
│ Caller Name (if      │
│ saved in contacts)   │
│                      │
│ [Answer] [Reject]    │
└──────────────────────┘
```

### iPhone
```
┌──────────────────────┐
│     Incoming call    │
│                      │
│ +919876543210        │ ← Caller ID (YOUR_NUMBER)
│                      │
│ [Decline] [Accept]   │
└──────────────────────┘
```

---

## 📊 Summary Table

| Aspect | Value | Example |
|--------|-------|---------|
| **Agent Number (YOU)** | YOUR_PHONE_NUMBER | +919876543210 |
| **Shows to Customer** | Caller ID | Displays "Raj" or +919876543210 |
| **Customer Dials** | You input in Dashboard | 9999999999 |
| **Gets Converted To** | E.164 format | +919999999999 |
| **Call Goes FROM** | YOUR_PHONE_NUMBER | +919876543210 |
| **Call Goes TO** | Customer Input | +919999999999 |

---

## ✨ Pro Tips

1. **Save Contacts** - Have customer save your number so caller ID shows your name
2. **Test First** - Call yourself first to test
3. **Multiple Numbers** - Can use different agent numbers by changing YOUR_PHONE_NUMBER
4. **Verified Only** - Only verified numbers work on Twilio
5. **Try Again** - If "Call failed", verify number is active

---

**Now you're ready to make calls to India! 🇮🇳📞**

For more details, see: `ENV_CONFIG_GUIDE.md`
