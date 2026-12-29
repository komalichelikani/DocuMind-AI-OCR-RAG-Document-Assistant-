import json
import requests

url = 'http://localhost:11434/api/chat'
payload = {
    'model': 'llama3.1:latest',
    'messages': [
        {'role': 'system', 'content': 'You are a test assistant.'},
        {'role': 'user', 'content': 'Say hello in one sentence.'}
    ],
    'stream': False,
    'options': {'temperature': 0.2, 'max_output_tokens': 128}
}
print('sending payload...')
try:
    r = requests.post(url, json=payload, timeout=240)
    print('STATUS', r.status_code)
    print('TEXT', r.text[:4000])
    try:
        print('JSON', json.dumps(r.json(), indent=2))
    except Exception as e:
        print('JSON parse error:', e)
except Exception as e:
    import traceback
    print('ERROR', repr(e))
    traceback.print_exc()
