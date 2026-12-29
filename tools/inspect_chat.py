import json
import requests

url = 'http://127.0.0.1:8000/api/chat'
payload = {
    'query': 'what is soft skills',
    'history': [],
    'model': 'llama3.1',
    'mode': 'grounded'
}

result = {
    'status': None,
    'text': None,
    'json': None,
    'error': None
}

try:
    resp = requests.post(url, json=payload, timeout=120)
    result['status'] = resp.status_code
    result['text'] = resp.text
    try:
        result['json'] = resp.json()
    except Exception as exc:
        result['error'] = 'json_parse_error: ' + str(exc)
except Exception as exc:
    result['error'] = str(exc)

with open('tools/inspect_chat_out.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2)
print('wrote tools/inspect_chat_out.json')
