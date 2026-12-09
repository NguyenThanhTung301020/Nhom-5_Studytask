#!/usr/bin/env python3
"""Liên hệ: hộp thư đơn vị / giáo viên, ai gửi, ai đọc, tệp đính kèm riêng tư (API tạm, cổng 8799, dữ liệu tạm)."""
import http.client, json, os, shutil, sqlite3, subprocess, sys, tempfile, time
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
D = tempfile.mkdtemp(); ENV = dict(os.environ, STUDYTASK_DATA=D, STUDYTASK_PORT='8799')
# CSDL của bản cũ (chat chưa có cột `box`): máy chủ phải tự thêm cột, tin cũ nằm ở hộp thư Admin
old = sqlite3.connect(os.path.join(D, 'studytask.db'))
old.execute('CREATE TABLE chat (id INTEGER PRIMARY KEY AUTOINCREMENT, thread TEXT NOT NULL, sender TEXT NOT NULL, from_staff INTEGER NOT NULL, text TEXT NOT NULL, ts REAL NOT NULL, read INTEGER NOT NULL DEFAULT 0)')
old.execute("INSERT INTO chat (thread,sender,from_staff,text,ts) VALUES ('cu','cu',0,'tin cũ',1)")
old.commit(); old.close()
subprocess.run([sys.executable, API, 'create-user', 'ad01', 'adminpass1', 'admin', 'AD'], env=ENV, check=True, capture_output=True)
srv = subprocess.Popen([sys.executable, API, 'serve'], env=ENV, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
ok = True


def req(m, p, b=None, ck='', raw_body=None):
    c = http.client.HTTPConnection('127.0.0.1', 8799, timeout=10)
    body = raw_body if raw_body is not None else (json.dumps(b) if b is not None else None)
    c.request(m, p, body, {'Content-Type': 'application/json', 'Cookie': ck})
    r = c.getresponse(); sc = r.getheader('Set-Cookie'); raw = r.read()
    try: js = json.loads(raw.decode()) if raw else {}
    except ValueError: js = {}
    return r.status, js, (sc.split(';')[0] if sc and 'st_session=' in sc else '')


def chk(n, c):
    global ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + n)


def send(ck, text='xin chào', **kw):
    return req('POST', '/api/chat/messages', dict(kw, text=text), ck)[0]


def msgs(ck, query):
    return req('GET', '/api/chat/messages?' + query, ck=ck)[1].get('messages', [])


def threads(ck):
    return [t['thread'] for t in req('GET', '/api/chat/threads', ck=ck)[1].get('threads', [])]


def boxes(ck):
    return {b['box']: b for b in req('GET', '/api/chat/boxes', ck=ck)[1]['boxes']}


def upload(ck, name, data):
    return req('POST', f'/api/chat/upload?filename={name}', ck=ck, raw_body=data)


try:
    for _ in range(75):
        try:
            if req('GET', '/api/auth/me')[0] == 200: break
        except OSError:
            time.sleep(0.2)
    assert srv.poll() is None, 'API thoát khi khởi động (trùng cổng 8799?)'
    ad = req('POST', '/api/auth/login', {'username': 'ad01', 'password': 'adminpass1'})[2]
    uid, ck = {}, {}
    people = (('dt01', 'training', {}), ('dt02', 'training', {}), ('tc01', 'finance', {}),
              ('gv01', 'teacher', {'subjectIds': [1]}), ('gv02', 'teacher', {'subjectIds': [2]}),
              ('sv01', 'student', {'subjectIds': [1]}), ('sv02', 'student', {'subjectIds': [2]}))
    for u, role, extra in people:
        uid[u] = req('POST', '/api/admin/users', {'username': u, 'password': 'matkhau123', 'profile': dict(extra, name=u.upper(), role=role)}, ad)[1]['uid']
        ck[u] = req('POST', '/api/auth/login', {'username': u, 'password': 'matkhau123'})[2]
    dt, dt2, tc, gv, gv2, sv, sv2 = (ck[u] for u, _, _ in people)
    S, G1, G2 = uid['sv01'], uid['gv01'], uid['gv02']

    chk('tin của bản cũ nằm ở hộp thư Admin', threads(ad) == ['cu'])
    b = boxes(sv)
    chk('sinh viên thấy 3 đơn vị và đúng giáo viên đang dạy mình', set(b) == {'admin', 'training', 'finance', G1})
    chk('giáo viên kèm môn đang dạy sinh viên', b[G1]['subjectIds'] == [1] and b[G1]['canSend'])
    chk('giáo viên chỉ thấy 3 đơn vị', set(boxes(gv)) == {'admin', 'training', 'finance'})
    chk('phòng ban chỉ gửi được Admin', set(boxes(tc)) == {'admin'})

    chk('sinh viên gửi Đào tạo', send(sv, 'khiếu nại điểm', box='training') == 200)
    chk('sinh viên gửi giáo viên của mình', send(sv, 'hỏi bài', box=G1) == 200)
    chk('sinh viên không gửi được giáo viên không dạy mình', send(sv, box=G2) == 403)
    chk('sinh viên không gửi cho sinh viên khác', send(sv, box=uid['sv02']) == 403)
    chk('giáo viên không gửi cho giáo viên khác', send(gv, box=G2) == 403)

    chk('cả hai tài khoản Đào tạo cùng đọc hộp thư chung', threads(dt) == [S] and threads(dt2) == [S])
    chk('Tài chính không thấy tin gửi Đào tạo', threads(tc) == [] and msgs(tc, 'thread=' + S) == [])
    chk('Admin không thấy tin gửi Đào tạo hay giáo viên', threads(ad) == ['cu'] and msgs(ad, 'thread=' + S) == [])
    chk('giáo viên chỉ đọc hộp thư của mình', [m['text'] for m in msgs(gv, 'thread=' + S)] == ['hỏi bài'] and msgs(gv2, 'thread=' + S) == [])
    chk('sinh viên không có hộp thư đến', req('GET', '/api/chat/threads', ck=sv)[0] == 403)
    chk('sinh viên khác không đọc được', msgs(sv2, f'thread={S}&box=training') == [])

    chk('Đào tạo trả lời', send(dt2, 'đã nhận', thread=S) == 200)
    chk('sinh viên thấy trả lời đúng hội thoại', [m['text'] for m in msgs(sv, 'box=training')] == ['khiếu nại điểm', 'đã nhận'])
    chk('số chưa đọc theo từng nơi nhận', boxes(sv)['training']['unread'] == 1 and boxes(sv)[G1]['unread'] == 0)
    req('POST', '/api/chat/read', {'box': 'training'}, sv)
    chk('đọc xong hết chưa đọc', boxes(sv)['training']['unread'] == 0)
    chk('Tài chính không nhắn trước được', send(tc, thread=S) == 403)
    chk('giáo viên không nhắn trước sinh viên mình không dạy', send(gv2, thread=S) == 403)
    S2 = uid['sv02']
    names = lambda c: [x['uid'] for x in req('GET', '/api/chat/students', ck=c)[1].get('students', [])]
    chk('danh sách để nhắn trước chỉ gồm sinh viên đang dạy', names(gv) == [S] and names(gv2) == [S2])
    chk('chỉ giáo viên lấy được danh sách này', all(req('GET', '/api/chat/students', ck=c)[0] == 403 for c in (sv, dt, tc, ad)))
    chk('giáo viên nhắn trước sinh viên mình dạy', send(gv2, 'em gặp thầy nhé', thread=S2) == 200)
    chk('sinh viên nhận được và trả lời được', boxes(sv2)[G2]['unread'] == 1 and send(sv2, 'vâng ạ', box=G2) == 200)
    chk('tin giáo viên nhắn trước là riêng tư', msgs(ad, 'thread=' + S2) == [] and msgs(gv, 'thread=' + S2) == [] and msgs(sv, f'thread={S2}&box={G2}') == [])
    chk('giáo viên không nhắn trước giáo viên hay phòng ban', send(gv, thread=G2) == 403 and send(gv, thread=uid['dt01']) == 403)

    # ── tệp đính kèm ──
    png = b'\x89PNG\r\n\x1a\n' + b'0' * 20
    st, f, _ = upload(sv, 'minh%20ch%E1%BB%A9ng.png', png)
    chk('tải ảnh minh chứng', st == 200 and f['size'] == len(png))
    chk('chặn định dạng lạ', upload(sv, 'a.exe', b'MZ')[0] == 400)
    chk('chặn nội dung giả đuôi', upload(sv, 'a.png', b'khong phai anh')[0] == 400)
    chk('người khác không đính được tệp của mình', send(sv2, box='training', files=[f['id']]) == 400)
    chk('gửi tin chỉ có tệp', send(sv, '', box='training', files=[f['id']]) == 200)
    chk('không dùng lại tệp đã gửi', send(sv, box='admin', files=[f['id']]) == 400)
    chk('tin rỗng không tệp bị chặn', send(sv, '', box='training') == 400)
    url = msgs(sv, 'box=training')[-1]['files'][0]['url']
    chk('người gửi mở được tệp', req('GET', url, ck=sv)[0] == 200)
    chk('bên nhận mở được tệp', req('GET', url, ck=dt)[0] == 200)
    chk('đơn vị khác, Admin, giáo viên, sinh viên khác không mở được', [req('GET', url, ck=c)[0] for c in (tc, ad, gv, sv2)] == [403] * 4)
    chk('chưa đăng nhập không mở được', req('GET', url)[0] == 401)
    stored = os.path.join(D, 'chat-files', f['id'])
    chk('tệp nằm ngoài thư mục uploads công khai', os.path.isfile(stored) and not os.path.isdir(os.path.join(D, 'uploads', 'chat-files')))

    # ── đổi phân công, xóa tài khoản ──
    req('PUT', f'/api/doc/user/{G1}', {'data': {'subjectIds': [3]}, 'merge': True}, ad)
    chk('hết dạy: không gửi thêm được, vẫn đọc lịch sử', send(sv, box=G1) == 403 and len(msgs(sv, 'box=' + G1)) == 1 and boxes(sv)[G1]['canSend'] is False)
    req('DELETE', '/api/admin/users/' + S, ck=ad)
    chk('xóa tài khoản xóa tin và tệp đính kèm', threads(dt) == [] and not os.path.exists(stored))
finally:
    srv.terminate(); srv.wait(); shutil.rmtree(D, ignore_errors=True)
print('KẾT QUẢ:', 'ĐẠT' if ok else 'CÓ LỖI'); sys.exit(0 if ok else 1)
