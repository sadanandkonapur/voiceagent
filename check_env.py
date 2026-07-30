import os
print('TWILIO_ACCOUNT_SID', repr(os.getenv('TWILIO_ACCOUNT_SID')))
print('TWILIO_PHONE_NUMBER', repr(os.getenv('TWILIO_PHONE_NUMBER')))
print('YOUR_PHONE_NUMBER', repr(os.getenv('YOUR_PHONE_NUMBER')))
print('OPENAI_API_KEY', repr(os.getenv('OPENAI_API_KEY')))
print('CONFIG_PATH', os.getcwd())
