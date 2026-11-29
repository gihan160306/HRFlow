import json, os, sys, time, urllib.request, urllib.error
sys.stdout.reconfigure(encoding='utf-8')
# Cấu hình: HRFLOW_API (mặc định http://localhost:8000/api/v1), HRFLOW_WEB (mặc định http://localhost:3000)
BASE = os.environ.get('HRFLOW_API', 'http://localhost:8000/api/v1').rstrip('/')
ROOT = BASE[:-len('/api/v1')] if BASE.endswith('/api/v1') else BASE
WEB = os.environ.get('HRFLOW_WEB', 'http://localhost:3000').rstrip('/')
PW = 'password123'
RESULTS = []
TOK = {}


def call(method, path, token=None, body=None, raw_body=None, headers=None, timeout=60):
    h = {'Content-Type': 'application/json'}
    if token:
        h['Authorization'] = 'Bearer ' + token
    if headers:
        h.update(headers)
    data = raw_body if raw_body is not None else (None if body is None else json.dumps(body).encode())
    req = urllib.request.Request(BASE + path if path.startswith('/') else path, method=method, data=data, headers=h)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            ct = r.headers.get_content_type()
            call.last_ms = (time.time() - t0) * 1000
            call.last_headers = dict(r.headers)
            return r.status, (json.loads(raw) if raw and ct == 'application/json' else raw)
    except urllib.error.HTTPError as e:
        raw = e.read()
        call.last_ms = (time.time() - t0) * 1000
        call.last_headers = dict(e.headers)
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw[:300]


def check(tid, name, cond, info=''):
    RESULTS.append((tid, name, bool(cond), str(info)[:400]))
    print(('PASS ' if cond else 'FAIL ') + tid + ' ' + name + ('' if cond else '  -> ' + str(info)[:400]))
    return cond


def login(email, pw=PW):
    if email in TOK:
        return TOK[email]
    s, b = call('POST', '/auth/login', body={'email': email, 'password': pw})
    assert s == 200, (email, s, b)
    TOK[email] = b['token']
    return b['token']


def code(b):
    return b.get('code') if isinstance(b, dict) else b


ADMIN = 'admin@hnqmedia.example'
HR = 'nv004@hnqmedia.example'
DIR = 'nv001@hnqmedia.example'
FIN = 'nv003@hnqmedia.example'
LEAD = 'nv008@hnqmedia.example'
EMP = 'nv009@hnqmedia.example'
KIOSK = 'kiosk.letan@hnqmedia.example'


def summary(tag):
    p = sum(1 for r in RESULTS if r[2])
    print(f'== {tag}: {p}/{len(RESULTS)} PASS')
    out_dir = os.environ.get('HRFLOW_RESULT_DIR', os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(out_dir, f'res_{tag}.json'), 'w', encoding='utf-8') as f:
        json.dump(RESULTS, f, ensure_ascii=False, indent=1)
