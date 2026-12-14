# Việc 5 tuần 11: tải giả lập lên API THỬ (127.0.0.1:8788, bản sao CSDL), ghi RSS. Không gọi ghi vào API thật.
import csv, http.client, json, os, subprocess, threading, time
D = os.path.expanduser('~/loadtest/rss'); os.chdir(D); os.nice(10)
PID = int(open('api.pid').read())
phase = 'khoi-dau'; stop = threading.Event()

def status(pid, key):
    for l in open('/proc/%d/status' % pid):
        if l.startswith(key + ':'): return int(l.split()[1])

def prod_ms():
    t = time.perf_counter()
    try:
        c = http.client.HTTPConnection('127.0.0.1', 8787, timeout=5); c.request('GET', '/api/auth/me'); c.getresponse().read(); c.close()
    except OSError:
        return 9999
    return (time.perf_counter() - t) * 1000

def abort(msg):
    print('DUNG KHAN:', msg, flush=True); subprocess.run(['pkill', '-f', 'loadtest_studytask.py run']); os._exit(2)

def sampler():
    slow = 0
    prod = int(subprocess.check_output(['systemctl', 'show', '-p', 'MainPID', '--value', 'studytask-api']))
    with open('rss-tai.csv', 'w') as f:
        f.write('thoi_diem_utc,pha,rss_kb,dinh_kb,luong,api_that_ms,api_that_rss_kb,ram_con_MB\n')
        while not stop.is_set():
            ms = prod_ms()
            avail = next(int(l.split()[1]) for l in open('/proc/meminfo') if l.startswith('MemAvailable')) // 1024
            f.write('%s,%s,%s,%s,%s,%.1f,%s,%d\n' % (time.strftime('%F %T', time.gmtime()), phase, status(PID, 'VmRSS'), status(PID, 'VmHWM'), status(PID, 'Threads'), ms, status(prod, 'VmRSS'), avail)); f.flush()
            slow = slow + 1 if ms > 2000 else 0
            if slow >= 3: abort('API that phan hoi cham')
            if avail < 1500: abort('RAM con duoi 1,5 GB')
            stop.wait(2)

def login():
    a = list(csv.DictReader(open('accounts.csv')))[0]
    c = http.client.HTTPConnection('127.0.0.1', 8788, timeout=60)
    c.request('POST', '/api/auth/login', json.dumps({'username': a['username'], 'password': a['password']}), {'Content-Type': 'application/json'})
    r = c.getresponse(); r.read(); assert r.status == 200, r.status
    return r.getheader('Set-Cookie').split(';')[0]

def burst(path, n, conc, cookie):
    sizes, errs, times = [], [], []
    def w(k):
        for _ in range(k):
            t = time.perf_counter()
            try:
                c = http.client.HTTPConnection('127.0.0.1', 8788, timeout=60); c.request('GET', path, headers={'Cookie': cookie})
                r = c.getresponse(); b = r.read(); c.close()
                sizes.append(len(b)); times.append((time.perf_counter() - t) * 1000)
                if r.status != 200: errs.append(r.status)
            except OSError as e:
                errs.append(type(e).__name__)
    ts = [threading.Thread(target=w, args=(n // conc,)) for _ in range(conc)]
    [t.start() for t in ts]; [t.join() for t in ts]
    times.sort()
    return {'n': n, 'dong_thoi': conc, 'kb': round(sum(sizes) / max(1, len(sizes)) / 1024), 'loi': len(errs), 'p50_ms': round(times[len(times) // 2]), 'p95_ms': round(times[int(len(times) * .95)])}

def mark(name, extra=None):
    time.sleep(20)
    row = {'pha': name, 'rss_sau_nghi_kb': status(PID, 'VmRSS'), 'dinh_kb': status(PID, 'VmHWM'), **(extra or {})}
    print(json.dumps(row), flush=True)

threading.Thread(target=sampler, daemon=True).start()
mark('khoi-dau')
ck = login()
for name, path, n, conc in [('A1-auth-me-x20', '/api/auth/me', 400, 20), ('A2-shared-tuan-tu', '/api/doc/sharedData/global', 200, 1),
                            ('A3-shared-x20', '/api/doc/sharedData/global', 200, 20), ('A4-shared-x20-lap', '/api/doc/sharedData/global', 200, 20)]:
    phase = name; mark(name, burst(path, n, conc, ck))
rounds = [('B-20', 20), ('B-50', 50), ('B-100', 100)] + [('C%d-50' % i, 50) for i in range(1, 7)]
for i, (name, users) in enumerate(rounds):
    phase = name
    p = subprocess.run(['python3', 'loadtest_studytask.py', 'run', '--base', 'http://127.0.0.1:8788', '--accounts', 'accounts.csv', '--users', str(users),
                        '--ramp', '20', '--duration', '160', '--think-ms', '3000', '--seed', str(7 if name[0] == 'C' else i + 1), '--json', name + '.json'], capture_output=True, text=True)
    open(name + '.txt', 'w').write(p.stdout + p.stderr)
    r = json.load(open(name + '.json')) if os.path.exists(name + '.json') else {}
    mark(name, {'nguoi': users, 'yeu_cau': r.get('requests'), 'loi': r.get('errors'), 'rps': round(r.get('rps', 0), 1), 'p95_ms': round(r.get('p95_ms', 0))})
phase = 'nghi-cuoi'; time.sleep(300); mark('nghi-5-phut')
stop.set(); print('XONG', flush=True)
