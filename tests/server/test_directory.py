#!/usr/bin/env python3
"""Hồ sơ sinh viên: GET /api/directory trả email, số điện thoại, mã số cho đúng phạm vi (API tạm, cổng 8813, dữ liệu tạm).
- Giáo viên nhận sinh viên thuộc lớp học phần mình dạy; sinh viên lớp khác không có trong kết quả.
- Admin, Đào tạo, Tài chính nhận mọi sinh viên; sinh viên và người chưa đăng nhập bị từ chối.
- Email lấy từ hồ sơ (profile.email), không có thì lấy email đã xác thực; số điện thoại lấy từ hồ sơ, không có thì từ tài khoản.
- Mã số lấy từ hồ sơ, không có thì từ tài khoản: tài khoản tạo bằng nhập danh sách lớp chỉ có MSSV ở tài khoản (L46).
- Không trả dữ liệu riêng khác (GPA, học kỳ…) và không trả giáo viên."""
import http.client, json, os, shutil, sqlite3, subprocess, sys, tempfile, time
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
PORT = 8813
D = tempfile.mkdtemp(); ENV = dict(os.environ, STUDYTASK_DATA=D, STUDYTASK_PORT=str(PORT))
ok, srv = True, None


def chk(n, c):
    global ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + n)


def mk(username, role):
    subprocess.run([sys.executable, API, 'create-user', username, 'matkhau123', role, username], env=ENV, check=True, capture_output=True)


def req(m, p, ck=''):
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=8)
    c.request(m, p, None, {'Cookie': ck})
    r = c.getresponse(); sc = r.getheader('Set-Cookie'); raw = r.read().decode()
    try: js = json.loads(raw) if raw else {}
    except ValueError: js = {}
    return r.status, js, (sc.split(';')[0] if sc and 'st_session=' in sc else '')


def login(u):
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=8)
    c.request('POST', '/api/auth/login', json.dumps({'username': u, 'password': 'matkhau123'}), {'Content-Type': 'application/json'})
    r = c.getresponse(); r.read(); return r.getheader('Set-Cookie').split(';')[0]


try:
    names = ('ad01', 'dt01', 'tc01', 'gva', 'gvb', 'sva', 'svb', 'svc')
    for u, r in (('ad01', 'admin'), ('dt01', 'training'), ('tc01', 'finance'), ('gva', 'teacher'), ('gvb', 'teacher'),
                 ('sva', 'student'), ('svb', 'student'), ('svc', 'student')):
        mk(u, r)
    con = sqlite3.connect(os.path.join(D, 'studytask.db'))
    uid = {n: con.execute('SELECT uid FROM accounts WHERE username=?', (n,)).fetchone()[0] for n in names}

    def patch(name, **kw):
        d = json.loads(con.execute("SELECT data FROM docs WHERE col='user' AND id=?", (uid[name],)).fetchone()[0]); d.update(kw)
        con.execute("UPDATE docs SET data=? WHERE col='user' AND id=?", (json.dumps(d), uid[name]))
    patch('gva', subjectIds=[1], sections=[{'classId': 'a1', 'subjectId': 1}])
    patch('gvb', subjectIds=[1], sections=[{'classId': 'c1', 'subjectId': 1}])
    patch('sva', subjectIds=[1], classId='a1', className='A1', phone='0900000000', studentId='2300000')
    patch('svb', subjectIds=[1], classId='a1', className='A1')
    patch('svc', subjectIds=[1], classId='c1', className='C1')
    # sva: hồ sơ đầy đủ (email tự nhập, số điện thoại trong hồ sơ khác số trên tài khoản → ưu tiên hồ sơ)
    con.execute("INSERT INTO docs VALUES ('userData',?,?)", (uid['sva'], json.dumps(
        {'profile': {'email': 'sva@example.com', 'phone': '0911111111', 'studentId': '2301001', 'faculty': 'CNTT', 'major': 'KTPM',
                     'gpa': '3.9', 'semester': 'HK1'}})))
    # svb: không có hồ sơ, chỉ có email đã xác thực
    con.execute("INSERT INTO contact_email (uid, email, verified_at) VALUES (?,?,?)", (uid['svb'], 'svb@example.com', time.time()))
    # giáo viên cũng có email đã xác thực: không được lộ qua điểm cuối này
    con.execute("INSERT INTO contact_email (uid, email, verified_at) VALUES (?,?,?)", (uid['gva'], 'gva@example.com', time.time()))
    con.commit(); con.close()

    srv = subprocess.Popen([sys.executable, API, 'serve'], env=ENV, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    for _ in range(60):
        try:
            if req('GET', '/api/auth/me')[0] == 200: break
        except OSError: time.sleep(0.2)
    ck = {n: login(n) for n in names}
    get = lambda who: req('GET', '/api/directory', ck=ck[who])
    contacts = lambda who: get(who)[1].get('contacts', {})
    uname = {v: k for k, v in uid.items()}
    seen = lambda who: sorted(uname[k] for k in contacts(who))

    chk('Chưa đăng nhập → 401', req('GET', '/api/directory')[0] == 401)
    chk('Sinh viên → 403', get('sva')[0] == 403)
    chk('GV A chỉ nhận sinh viên lớp a1 của mình (không có svc lớp c1)', seen('gva') == ['sva', 'svb'])
    chk('GV B chỉ nhận sinh viên lớp c1', seen('gvb') == ['svc'])
    for who in ('ad01', 'dt01', 'tc01'):
        chk(f'{who} nhận cả ba sinh viên, không có giáo viên', seen(who) == ['sva', 'svb', 'svc'])
    a = contacts('gva')[uid['sva']]
    chk('Email và số điện thoại ưu tiên từ hồ sơ', a.get('email') == 'sva@example.com' and a.get('phone') == '0911111111')
    chk('Có mã số, khoa, ngành', (a.get('studentId'), a.get('faculty'), a.get('major')) == ('2301001', 'CNTT', 'KTPM'))
    chk('Không lộ GPA, học kỳ hay trường khác', set(a) <= {'email', 'phone', 'studentId', 'faculty', 'major'})
    b = contacts('gva')[uid['svb']]
    chk('Không có hồ sơ: lấy email đã xác thực', b.get('email') == 'svb@example.com' and 'phone' not in b)
    chk('Sinh viên chưa có thông tin nào: trả đối tượng rỗng, không báo lỗi', contacts('gvb')[uid['svc']] == {})
    blob = json.dumps(contacts('ad01'))
    chk('Không lộ email của giáo viên', 'gva@example.com' not in blob)

    # L46: sinh viên tạo bằng nhập danh sách lớp chỉ có MSSV trên tài khoản (user), chưa có hồ sơ userData
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=8)
    c.request('POST', '/api/admin/import-students', json.dumps({'rows': [{'mssv': '2401002', 'name': 'Sinh Vien Nhap', 'classId': 'CNTT24-01'}]}),
              {'Content-Type': 'application/json', 'Cookie': ck['dt01']})
    r = c.getresponse(); res = json.loads(r.read() or b'{}').get('results') or [{}]
    chk('Đào tạo nhập danh sách lớp tạo được tài khoản', r.status == 200 and res[0].get('status') == 'created')
    imp = contacts('dt01').get(res[0].get('uid'), {})
    chk('L46: tài khoản nhập từ danh sách lớp có mã số trong danh bạ', imp.get('studentId') == '2401002')
    chk('Hồ sơ có mã số thì vẫn ưu tiên mã số trong hồ sơ', contacts('ad01')[uid['sva']].get('studentId') == '2301001')
finally:
    if srv: srv.terminate(); srv.wait(5)
    shutil.rmtree(D, ignore_errors=True)
print('KẾT QUẢ:', 'ĐẠT' if ok else 'CÓ LỖI'); sys.exit(0 if ok else 1)
