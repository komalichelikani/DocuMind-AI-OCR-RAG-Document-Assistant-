import json
import requests
import traceback

url = 'http://127.0.0.1:8000/api/chat'
payload = {
    'query': 'what is soft skills',
    'history': [],
    'model': 'llama3.1',
    'mode': 'grounded'
}
output = {'payload': payload, 'status': None, 'text': None, 'json': None, 'error': None, 'traceback': None}
try:
    resp = requests.post(url, json=payload, timeout=120)
    output['status'] = resp.status_code
    output['text'] = resp.text
    try:
        output['json'] = resp.json()
    except Exception as exc:
        output['error'] = f'JSON parse failed: {exc}'
        output['traceback'] = traceback.format_exc()
except Exception as exc:
    output['error'] = str(exc)
    output['traceback'] = traceback.format_exc()

with open('tools/run_backend_chat_out.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2)
print('done')
