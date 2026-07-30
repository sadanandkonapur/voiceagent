import os

# Set credentials for this process from the environment.
os.environ['TWILIO_ACCOUNT_SID'] = os.getenv('TWILIO_ACCOUNT_SID', '')
os.environ['TWILIO_AUTH_TOKEN'] = os.getenv('TWILIO_AUTH_TOKEN', '')
os.environ['TWILIO_PHONE_NUMBER'] = os.getenv('TWILIO_PHONE_NUMBER', '')
os.environ['YOUR_PHONE_NUMBER'] = os.getenv('YOUR_PHONE_NUMBER', '')

from twilio_handler import make_phone_call

sid = make_phone_call()
print('Call SID:', sid)
