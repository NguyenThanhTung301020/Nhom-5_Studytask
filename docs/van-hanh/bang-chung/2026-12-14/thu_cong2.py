# So sánh các cách giảm RSS trên API THỬ (cổng 8788, bản sao CSDL). Không sửa mã hay dịch vụ đang chạy thật.
import csv, hashlib, http.client, json, os, secrets, sqlite3, subprocess, sys, threading, time
D = os.path.expanduser('~/loadtest/rss'); os.chdir(D); os.nice(10)
exec(open('chuan_bi.py', encoding='utf-8').read())
db = sqlite3.connect('studytask.db')
cols = [r[1] for r in db.execute('PRAGMA table_info(docs)')]; idcol = 'id' if 'id' in cols else 'doc_id'
ids = {i for i, d in db.execute("SELECT %s, data FROM docs WHERE col='user'" % idcol) if json.loads(d).get('role') in ('admin', 'training')}
uid, staff = next(a for a in db.execute('SELECT uid, username FROM accounts') if a[0] in ids)
spw = secrets.token_urlsafe(12); salt = secrets.token_hex(16)
db.execute('UPDATE accounts SET salt=?, pwhash=? WHERE uid=?', (salt, hashlib.pbkdf2_hmac('sha256', spw.encode(), bytes.fromhex(salt), 200000).hex(), uid)); db.commit(); db.close()
stu = next(csv.DictReader(open('accounts.csv')))


code = open('/opt/studytask/studytask_api.py', encoding='utf-8').read()
def patch(extra):
    m = "            id_ = p[2]\n            old = doc_get(col, id_)\n"
    assert code.count(m) == 1
    new = """            id_ = p[2]
            if len(p) == 3 and method == 'GET' and col == 'sharedData' and id_ == 'global':
                if not can('read', col, id_, u):
                    raise ApiError(403, 'permission-denied', 'x')
                with _gate:
                    old = doc_get(col, id_)
                    raw = json.dumps({'exists': old is not None, 'data': project_shared(u, old)}, ensure_ascii=False).encode()
                    old = None
%s                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(raw)))
                self.send_header('Cache-Control', 'no-store')
                self.end_headers()
                return self.write(raw)
            old = doc_get(col, id_)
""" % extra
    c = code.replace(m, new)
    d = 'def doc_put(col, id_, data):'
    return c.replace(d, "_gate = threading.BoundedSemaphore(int(os.environ.get('GATE', '1')))\n\n\n" + d)
open('api_gate.py', 'w', encoding='utf-8').write(patch(''))
open('api_gate_trim.py', 'w', encoding='utf-8').write(patch("                    __import__('ctypes').CDLL(None).malloc_trim(0)\n"))
trim = patch("                    __import__('ctypes').CDLL(None).malloc_trim(0)\n")
d = 'def doc_put(col, id_, data):'
per = "def _trim_loop():\n    import ctypes\n    libc = ctypes.CDLL(None)\n    while True:\n        time.sleep(5)\n        libc.malloc_trim(0)\n\n\nthreading.Thread(target=_trim_loop, daemon=True).start()\n\n\n"
open('api_gate_dinhky.py', 'w', encoding='utf-8').write(trim.replace(d, per + d))
def status(pid, key):
    for l in open('/proc/%d/status' % pid):
        if l.startswith(key + ':'): return int(l.split()[1])

def call(method, path, cookie='', body=None):
    c = http.client.HTTPConnection('127.0.0.1', 8788, timeout=60)
    c.request(method, path, json.dumps(body) if body else None, {'Cookie': cookie, 'Content-Type': 'application/json'})
    r = c.getresponse(); b = r.read(); c.close(); return r.status, b, r.getheader('Set-Cookie') or ''

def login(u, p):
    s, _, ck = call('POST', '/api/auth/login', body={'username': u, 'password': p}); assert s == 200, s; return ck.split(';')[0]

def burst(n, conc, ck):
    times, errs = [], []
    def w():
        for _ in range(n // conc):
            t = time.perf_counter()
            try:
                s = call('GET', '/api/doc/sharedData/global', ck)[0]
                if s != 200: errs.append(s)
            except OSError as e:
                errs.append(type(e).__name__)
            times.append((time.perf_counter() - t) * 1000)
    ts = [threading.Thread(target=w) for _ in range(conc)]; [t.start() for t in ts]; [t.join() for t in ts]
    times.sort(); return round(times[int(len(times) * .95)]), len(errs)


E = {'MALLOC_ARENA_MAX': '2', 'MALLOC_TRIM_THRESHOLD_': '131072', 'MALLOC_MMAP_THRESHOLD_': '131072'}
M = {**E, 'MALLOC_ARENA_MAX': '1', 'PYTHONMALLOC': 'malloc'}
for name, script, env in [('H1-mot-vung', 'api_gate_trim.py', M), ('H2-tra-dinh-ky', 'api_gate_dinhky.py', M), ('H3-dinh-ky-pymalloc', 'api_gate_dinhky.py', E)]:
    srv = subprocess.Popen(['python3', script, 'serve'], env={**os.environ, 'STUDYTASK_DATA': D, 'STUDYTASK_PORT': '8788', **env}, stdout=open(name + '.api.log', 'w'), stderr=subprocess.STDOUT)
    time.sleep(3); P = srv.pid; row = {'cach': name, 'khoi_dong_kb': status(P, 'VmRSS')}
    samples, on = [], [True]
    def sample():
        while on[0]:
            try: samples.append(status(P, 'VmRSS'))
            except OSError: return
            time.sleep(0.2)
    try:
        sk, tk = login(stu['username'], stu['password']), login(staff, spw)
        row['bam_sv'] = hashlib.sha256(call('GET', '/api/doc/sharedData/global', sk)[1]).hexdigest()[:12]
        row['bam_nv'] = hashlib.sha256(call('GET', '/api/doc/sharedData/global', tk)[1]).hexdigest()[:12]
        row['sv20_p95'], e2 = burst(200, 20, sk); time.sleep(10); row['sv20_kb'] = status(P, 'VmRSS')
        row['nv10_p95'], e3 = burst(100, 10, tk); time.sleep(10); row['nv10_kb'] = status(P, 'VmRSS'); row['loi'] = e2 + e3
        th = threading.Thread(target=sample, daemon=True); th.start()
        subprocess.run(['python3', 'loadtest_studytask.py', 'run', '--base', 'http://127.0.0.1:8788', '--accounts', 'accounts.csv', '--users', '50', '--ramp', '15', '--duration', '90',
                        '--think-ms', '3000', '--seed', '7', '--json', name + '.json'], capture_output=True)
        on[0] = False; th.join()
        r = json.load(open(name + '.json')); time.sleep(20); samples.sort()
        row.update(tai50_loi=r['errors'], tai50_p95=round(r['p95_ms']), trong_tai_giua_kb=samples[len(samples)//2], trong_tai_p95_kb=samples[int(len(samples)*.95)], tai50_sau_kb=status(P, 'VmRSS'), dinh_kb=status(P, 'VmHWM'))
        time.sleep(60); row['nghi_60s_kb'] = status(P, 'VmRSS')
    finally:
        on[0] = False; srv.terminate(); srv.wait()
    print(json.dumps(row), flush=True)
for f in ('studytask.db', 'studytask.db-wal', 'studytask.db-shm', 'accounts.csv', 'api_gate.py', 'api_gate_trim.py', 'api_gate_dinhky.py'):
    if os.path.exists(f): os.remove(f)
print('XONG', flush=True)
