from pyngrok import ngrok
import os
import sys

public_url = ngrok.connect(5000, 'http').public_url
print(public_url)
sys.stdout.flush()

os.environ['NGROK_URL'] = public_url
print('NGROK_URL=' + public_url)
