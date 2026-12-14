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

# Bản thử có giữ sẵn tài liệu chung đã phân tích (chỉ cho đường GET)
code = open('/opt/studytask/studytask_api.py', encoding='utf-8').read()
old_line = "            old = doc_get(col, id_)\n            if len(p) == 3 and method == 'GET':"
assert code.count(old_line) == 1
code = code.replace(old_line, "            old = shared_cached() if (method == 'GET' and col == 'sharedData' and id_ == 'global') else doc_get(col, id_)\n            if len(p) == 3 and method == 'GET':")
helper = '''_SHARED = {}
def shared_cached():
    r = db().execute("SELECT data FROM docs WHERE col='sharedData' AND id='global'").fetchone()
    if not r:
        return None
    hit = _SHARED.get('v')
    if not hit or hit[0] != r[0]:
        hit = _SHARED['v'] = (r[0], json.loads(r[0]))
    return hit[1]


def doc_put(col, id_, data):'''
assert code.count('def doc_put(col, id_, data):') == 1
open('api_cache.py', 'w', encoding='utf-8').write(code.replace('def doc_put(col, id_, data):', helper))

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

A = '/opt/studytask/studytask_api.py'
variants = [('V0-hien-tai', A, {}), ('V1-arena2', A, {'MALLOC_ARENA_MAX': '2'}),
            ('V2-arena2-trim', A, {'MALLOC_ARENA_MAX': '2', 'MALLOC_TRIM_THRESHOLD_': '131072', 'MALLOC_MMAP_THRESHOLD_': '131072'}),
            ('V3-giu-san', 'api_cache.py', {}), ('V4-giu-san-arena2', 'api_cache.py', {'MALLOC_ARENA_MAX': '2'})]
for name, script, env in variants:
    srv = subprocess.Popen(['python3', script, 'serve'], env={**os.environ, 'STUDYTASK_DATA': D, 'STUDYTASK_PORT': '8788', **env}, stdout=open(name + '.api.log', 'w'), stderr=subprocess.STDOUT)
    time.sleep(3); P = srv.pid; row = {'cach': name, 'khoi_dong_kb': status(P, 'VmRSS')}
    try:
        sk, tk = login(stu['username'], stu['password']), login(staff, spw)
        row['bam_sv'] = hashlib.sha256(call('GET', '/api/doc/sharedData/global', sk)[1]).hexdigest()[:12]
        row['bam_nv'] = hashlib.sha256(call('GET', '/api/doc/sharedData/global', tk)[1]).hexdigest()[:12]
        row['sv1_p95'], e1 = burst(100, 1, sk)
        time.sleep(10); row['sv1_kb'] = status(P, 'VmRSS')
        row['sv20_p95'], e2 = burst(200, 20, sk)
        time.sleep(10); row['sv20_kb'] = status(P, 'VmRSS')
        row['nv10_p95'], e3 = burst(100, 10, tk)
        time.sleep(10); row['nv10_kb'] = status(P, 'VmRSS'); row['loi'] = e1 + e2 + e3
        subprocess.run(['python3', 'loadtest_studytask.py', 'run', '--base', 'http://127.0.0.1:8788', '--accounts', 'accounts.csv', '--users', '50', '--ramp', '15', '--duration', '90',
                        '--think-ms', '3000', '--seed', '7', '--json', name + '.json'], capture_output=True)
        r = json.load(open(name + '.json')); time.sleep(20)
        row.update(tai50_yc=r['requests'], tai50_loi=r['errors'], tai50_p95=round(r['p95_ms']), tai50_sau_kb=status(P, 'VmRSS'), dinh_kb=status(P, 'VmHWM'))
    finally:
        srv.terminate(); srv.wait()
    print(json.dumps(row), flush=True)
for f in ('studytask.db', 'studytask.db-wal', 'studytask.db-shm', 'accounts.csv'):
    if os.path.exists(f): os.remove(f)
print('XONG', flush=True)
