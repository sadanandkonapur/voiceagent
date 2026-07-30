import requests

resp = requests.post('http://127.0.0.1:5000/make-call')
try:
    print('STATUS', resp.status_code)
    print(resp.text)
except Exception as e:
    print('ERROR', e)
