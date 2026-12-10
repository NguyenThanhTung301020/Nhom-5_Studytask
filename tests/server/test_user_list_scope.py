#!/usr/bin/env python3
"""Quyền đọc collection `user` (nhận xét số 4 của GVPB: "collection user ai cũng đọc được"; API tạm, cổng 8814, dữ liệu tạm).
- Sinh viên: chỉ hồ sơ của mình và họ tên giáo viên dạy môn mình học; không có sinh viên khác, không có tên đăng nhập, số điện thoại…
- Sinh viên đọc lẻ /api/doc/user/{uid} của người khác: 403, kể cả giáo viên dạy mình và mã không tồn tại.
- Admin, giáo viên, Đào tạo, Tài chính: vẫn nhận đủ danh sách. Chưa đăng nhập: không nhận gì.
- Tài khoản không có hồ sơ hoặc vai trò lạ: không nhận danh sách."""
import http.client, json, os, shutil, sqlite3, subprocess, sys, tempfile, time
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
PORT = 8814
D = tempfile.mkdtemp(); ENV = dict(os.environ, STUDYTASK_DATA=D, STUDYTASK_PORT=str(PORT))
ok, srv = True, None


def chk(n, c, extra=''):
    global ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + n + ('' if c else f'  {extra}'))


def req(m, p, b=None, ck=''):
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=8)
    c.request(m, p, json.dumps(b) if b is not None else None, {'Content-Type': 'application/json', 'Cookie': ck})
    r = c.getresponse(); sc = r.getheader('Set-Cookie'); raw = r.read().decode()
    try: js = json.loads(raw) if raw else {}
    except ValueError: js = {}
    return r.status, js, (sc.split(';')[0] if sc and 'st_session=' in sc else '')


ACCOUNTS = (('ad01', 'admin'), ('dt01', 'training'), ('tc01', 'finance'),
            ('gva', 'teacher'), ('gvb', 'teacher'), ('gvc', 'teacher'), ('gvd', 'teacher'), ('gve', 'teacher'), ('gvf', 'teacher'),
            ('sva', 'student'), ('svb', 'student'), ('sv0', 'student'), ('svold', 'student'), ('svx', 'student'), ('svy', 'student'))
try:
    for u, r in ACCOUNTS:
        subprocess.run([sys.executable, API, 'create-user', u, 'matkhau123', r, 'Ten ' + u], env=ENV, check=True, capture_output=True)
    con = sqlite3.connect(os.path.join(D, 'studytask.db'))
    uid = {n: con.execute('SELECT uid FROM accounts WHERE username=?', (n,)).fetchone()[0] for n, _ in ACCOUNTS}

    def patch(name, drop=(), **kw):
        d = json.loads(con.execute("SELECT data FROM docs WHERE col='user' AND id=?", (uid[name],)).fetchone()[0]); d.update(kw)
        for k in drop: d.pop(k, None)
        con.execute("UPDATE docs SET data=? WHERE col='user' AND id=?", (json.dumps(d), uid[name]))
    sec = lambda cid, sid: {'classId': cid, 'subjectId': sid}
    patch('gva', subjectIds=[1, 9], sections=[sec('a1', 1), sec('z9', 9)], phone='0901111111', avatar='/uploads/avatars/gva.jpg')
    patch('gvb', subjectIds=[1], sections=[sec('c1', 1)])                 # cùng môn 1 nhưng dạy lớp khác
    patch('gvc', subjectIds=[2])                                          # hồ sơ cũ chưa phân theo lớp
    patch('gvd', subjectIds=[2, 7], sections=[sec('z9', 7)])              # môn 2 mới được giao, chưa gắn lớp: giao diện vẫn hiện tên
    patch('gve', subjectIds=[8])                                          # không dạy môn nào của sva
    patch('gvf', subjectIds=[2], name='')                                 # hồ sơ thiếu họ tên
    patch('sva', subjectIds=[1, 2], classId='a1', className='A1', phone='0902222222', studentId='2301001')
    patch('svb', subjectIds=[1], classId='a1', className='A1')            # cùng lớp với sva
    patch('sv0', subjectIds=[])
    patch('svold', drop=('subjectIds',))                                  # hồ sơ cũ: coi là học mọi môn
    patch('svx', role='vai-tro-la')
    con.execute("DELETE FROM docs WHERE col='user' AND id=?", (uid['svy'],))   # tài khoản mất hồ sơ
    con.commit(); con.close()

    srv = subprocess.Popen([sys.executable, API, 'serve'], env=ENV, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    for _ in range(60):
        try:
            if req('GET', '/api/auth/me')[0] == 200: break
        except OSError: time.sleep(0.2)
    ck = {n: req('POST', '/api/auth/login', {'username': n, 'password': 'matkhau123'})[2] for n, _ in ACCOUNTS}
    uname = {v: k for k, v in uid.items()}
    docs = lambda who: {uname[d['id']]: d for d in req('GET', '/api/doc/user', ck=ck.get(who, ''))[1].get('docs', [])}
    one = lambda who, target: req('GET', f'/api/doc/user/{uid.get(target, target)}', ck=ck.get(who, ''))

    # ── sinh viên: danh sách ──
    a = docs('sva')
    chk('SV chỉ nhận mình và giáo viên dạy môn/lớp của mình', sorted(a) == ['gva', 'gvc', 'gvd', 'gvf', 'sva'], sorted(a))
    chk('SV không thấy bạn cùng lớp, Admin, phòng ban, giáo viên lớp khác', not set(a) & {'svb', 'sv0', 'svold', 'ad01', 'dt01', 'tc01', 'gvb', 'gve'}, sorted(a))
    chk('SV nhận đủ hồ sơ của chính mình', a['sva'].get('username') == 'sva' and a['sva'].get('phone') == '0902222222' and a['sva'].get('classId') == 'a1', a['sva'])
    chk('Thẻ giáo viên chỉ có mã, họ tên, vai trò, môn', all(set(a[g]) == {'id', 'name', 'role', 'subjectIds'} for g in a if g != 'sva'), a)
    chk('Giáo viên: chỉ các môn dạy sinh viên này (không lộ môn 7, 9)', a['gva']['subjectIds'] == [1] and a['gvd']['subjectIds'] == [2], a)
    chk('Có họ tên giáo viên để hiện trên thẻ môn học', a['gva']['name'] == 'Ten gva' and a['gva']['role'] == 'teacher', a['gva'])
    chk('Giáo viên thiếu họ tên: không lộ tên đăng nhập, không để trống', a['gvf']['name'] == 'Giảng viên', a['gvf'])
    blob = json.dumps({k: v for k, v in a.items() if k != 'sva'})
    chk('Không lộ tên đăng nhập, số điện thoại, lớp dạy của giáo viên', not any(x in blob for x in ('username', '0901111111', 'sections', 'avatars')), blob)
    chk('SV chưa học môn nào: chỉ có mình', sorted(docs('sv0')) == ['sv0'], sorted(docs('sv0')))
    o = docs('svold')
    chk('SV hồ sơ cũ (học mọi môn): không thấy sinh viên khác hay nhân viên ngoài giáo viên', {d['role'] for k, d in o.items() if k != 'svold'} == {'teacher'}
        and all('username' not in d for k, d in o.items() if k != 'svold'), o)

    # ── sinh viên: đọc lẻ ──
    s, j, _ = one('sva', 'sva')
    chk('SV đọc hồ sơ của mình: 200', s == 200 and j['data']['username'] == 'sva', (s, j))
    chk('SV đọc hồ sơ người khác: 403', all(one('sva', t)[0] == 403 for t in ('svb', 'gva', 'gvb', 'ad01', 'dt01', 'tc01')))
    chk('SV đọc mã không tồn tại: cũng 403, không phân biệt được với mã có thật', one('sva', 'khong-co-ma-nay')[0] == 403)

    # ── vai trò lạ, mất hồ sơ, chưa đăng nhập ──
    chk('Vai trò lạ: chỉ có mình, đọc người khác 403', sorted(docs('svx')) == ['svx'] and one('svx', 'sva')[0] == 403, sorted(docs('svx')))
    chk('Tài khoản không có hồ sơ: danh sách rỗng, đọc người khác 403', docs('svy') == {} and one('svy', 'sva')[0] == 403, docs('svy'))
    chk('Chưa đăng nhập: danh sách rỗng, đọc lẻ bị từ chối', docs('-') == {} and one('-', 'sva')[0] in (401, 403), docs('-'))

    # ── nhân viên giữ như cũ ──
    everyone = sorted(n for n, _ in ACCOUNTS if n != 'svy')
    for who in ('ad01', 'dt01', 'tc01', 'gva'):
        d = docs(who)
        chk(f'{who} vẫn nhận đủ danh sách với mọi trường', sorted(d) == everyone and d['sva'].get('username') == 'sva' and d['sva'].get('classId') == 'a1', sorted(d))
        chk(f'{who} vẫn đọc lẻ được hồ sơ người khác', one(who, 'sva')[0] == 200)

    # ── đổi quyền có hiệu lực ngay ──
    req('PUT', f'/api/doc/user/{uid["sva"]}', {'data': {'subjectIds': [8]}}, ck['ad01'])
    chk('Admin đổi môn của SV: danh sách giáo viên đổi theo', sorted(docs('sva')) == ['gve', 'sva'], sorted(docs('sva')))
finally:
    if srv: srv.terminate(); srv.wait(5)
    shutil.rmtree(D, ignore_errors=True)
print('KẾT QUẢ:', 'ĐẠT' if ok else 'CÓ LỖI'); sys.exit(0 if ok else 1)
