import json
import requests

url = 'http://127.0.0.1:8000/api/chat'
payload = {
    'query': 'what is soft skills',
    'history': [],
    'model': 'llama3.1',
    'mode': 'grounded'
}

print('Sending payload:', json.dumps(payload, indent=2))
try:
    resp = requests.post(url, json=payload, timeout=120)
    print('STATUS', resp.status_code)
    print('TEXT', resp.text)
    try:
        print('JSON', json.dumps(resp.json(), indent=2))
    except Exception as e:
        print('JSON ERR', repr(e))
except Exception as e:
    print('REQUEST ERROR', repr(e))
