import json
import requests
import time

url = 'http://127.0.0.1:8000/api/chat'
payload = {
    'query': 'what is soft skills',
    'history': [],
    'model': 'llama3.1',
    'mode': 'grounded'
}
print('payload:', json.dumps(payload, indent=2))
print('starting request...')
start = time.time()
try:
    resp = requests.post(url, json=payload, timeout=(10, 240))
    duration = time.time() - start
    print('status:', resp.status_code)
    print('duration:', duration)
    print('text:', resp.text[:4000])
    try:
        print('json:', json.dumps(resp.json(), indent=2))
    except Exception as e:
        print('json error:', repr(e))
except Exception as e:
    duration = time.time() - start
    print('request failed after', duration, 'seconds')
    print('error:', repr(e))
    import traceback; traceback.print_exc()