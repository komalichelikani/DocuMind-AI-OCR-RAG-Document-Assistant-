import json
import requests
import time

log_file = 'tools/temp_backend_chat3_log.txt'
with open(log_file, 'w', encoding='utf-8') as f:
    def log(msg):
        f.write(msg + '\n')
        f.flush()
    log('script start')
    payload = {
        'query': 'what is soft skills',
        'history': [],
        'model': 'llama3.1',
        'mode': 'grounded'
    }
    log('payload created')
    try:
        start = time.time()
        r = requests.post('http://127.0.0.1:8000/api/chat', json=payload, timeout=30)
        elapsed = time.time() - start
        log(f'request done in {elapsed:.2f}s')
        log(f'status: {r.status_code}')
        log(f'text: {r.text[:2000]}')
        try:
            log('json: ' + json.dumps(r.json(), indent=2))
        except Exception as exc:
            log('json err: ' + repr(exc))
    except Exception as exc:
        elapsed = time.time() - start
        log(f'exception after {elapsed:.2f}s: {repr(exc)}')
        import traceback; traceback.print_exc(file=f)
