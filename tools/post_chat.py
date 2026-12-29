import requests
import json
import sys

url = 'http://127.0.0.1:8000/api/chat'
query_text = 'what is soft skills'
mode_arg = None
if len(sys.argv) > 1:
    query_text = sys.argv[1]
if len(sys.argv) > 2:
    mode_arg = sys.argv[2]
payload = {
    'query': query_text,
    'history': [],
    'model': 'llama3.1',
    'mode': mode_arg
}
try:
    r = requests.post(url, json=payload, timeout=120)
    out = {'status': r.status_code}
    try:
        out['json'] = r.json()
        print('WROTE JSON RESPONSE')
    except Exception:
        out['text'] = r.text
        print('WROTE TEXT RESPONSE')
    # write output to file for reliable retrieval
    with open('tools/post_chat_out.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
except Exception as e:
    print('ERROR', str(e))
    with open('tools/post_chat_out.json', 'w', encoding='utf-8') as f:
        json.dump({'error': str(e)}, f)
