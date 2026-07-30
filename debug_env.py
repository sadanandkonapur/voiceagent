from dotenv import dotenv_values
import os
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER, YOUR_PHONE_NUMBER, OPENAI_API_KEY, FLASK_PORT
print('cwd=', os.getcwd())
print('env file exists=', os.path.exists('.env'))
print('dotenv values=', dotenv_values('.env'))
print('config values:')
print(' TWILIO_ACCOUNT_SID=', repr(TWILIO_ACCOUNT_SID))
print(' TWILIO_AUTH_TOKEN=', repr(TWILIO_AUTH_TOKEN))
print(' TWILIO_PHONE_NUMBER=', repr(TWILIO_PHONE_NUMBER))
print(' YOUR_PHONE_NUMBER=', repr(YOUR_PHONE_NUMBER))
print(' OPENAI_API_KEY=', repr(OPENAI_API_KEY))
print(' FLASK_PORT=', FLASK_PORT)
print('os.getenv TWILIO_ACCOUNT_SID=', repr(os.getenv('TWILIO_ACCOUNT_SID')))
print('os.getenv TWILIO_PHONE_NUMBER=', repr(os.getenv('TWILIO_PHONE_NUMBER')))
print('os.getenv YOUR_PHONE_NUMBER=', repr(os.getenv('YOUR_PHONE_NUMBER')))
print('os.getenv OPENAI_API_KEY=', repr(os.getenv('OPENAI_API_KEY')))
