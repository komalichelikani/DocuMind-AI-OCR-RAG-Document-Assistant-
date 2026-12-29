import json
import requests

url = 'http://127.0.0.1:8000/api/chat'
payload = {
    'query': 'what is soft skills',
    'history': [],
    'model': 'llama3.1',
    'mode': 'grounded'
}
print('Payload:', json.dumps(payload))
try:
    response = requests.post(url, json=payload, timeout=120)
    print('STATUS', response.status_code)
    print('HEADERS', response.headers)
    print('TEXT', response.text[:4000])
    try:
        print('JSON', json.dumps(response.json(), indent=2))
    except Exception as exc:
        print('JSON ERR', exc)
except Exception as exc:
    print('ERROR', repr(exc))
    import traceback; traceback.print_exc()
