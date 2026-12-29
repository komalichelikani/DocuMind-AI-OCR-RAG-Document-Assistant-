import json
import requests

url = 'http://localhost:11434/api/chat'
for model in ['llama3.1', 'llama3.1:latest', 'bge-m3:latest', 'qwen3.6:latest']:
    payload = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': 'You are a test assistant.'},
            {'role': 'user', 'content': 'Say hello in one sentence.'}
        ],
        'stream': False,
        'options': {'temperature': 0.2, 'max_output_tokens': 64}
    }
    print('--- Model:', model)
    try:
        r = requests.post(url, json=payload, timeout=120)
        print('STATUS', r.status_code)
        print('TEXT', r.text[:2000])
        try:
            print('JSON', json.dumps(r.json(), indent=2))
        except Exception as e:
            print('JSON ERR', repr(e))
    except Exception as e:
        print('REQUEST ERROR', repr(e))
    print('')
