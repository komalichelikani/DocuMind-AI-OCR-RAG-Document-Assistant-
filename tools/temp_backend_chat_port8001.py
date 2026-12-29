import json
import requests

url = 'http://127.0.0.1:8001/api/chat'
payload = {
    'query': 'what is soft skills',
    'history': [],
    'model': 'llama3.1',
    'mode': 'grounded'
}
print('payload', json.dumps(payload))
try:
    r = requests.post(url, json=payload, timeout=120)
    print('status', r.status_code)
    print('text', r.text[:4000])
    try:
        print('json', json.dumps(r.json(), indent=2))
    except Exception as e:
        print('json error', repr(e))
except Exception as e:
    print('request error', repr(e))
    import traceback; traceback.print_exc()