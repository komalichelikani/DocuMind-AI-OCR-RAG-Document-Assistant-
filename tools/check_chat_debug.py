import json
import urllib.request
import traceback

url = 'http://127.0.0.1:8000/api/chat'
payload = {
    'query': 'what is soft skills',
    'history': [],
    'model': 'llama3.1',
    'mode': 'grounded'
}
result = {'status': None, 'response': None, 'error': None, 'traceback': None}
try:
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as resp:
        result['status'] = resp.status
        result['response'] = resp.read().decode('utf-8')
except Exception as exc:
    result['error'] = str(exc)
    result['traceback'] = traceback.format_exc()
with open('tools/check_chat_debug_result.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2)
print('DONE')
