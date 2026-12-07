#!/usr/bin/env python3
"""Quyền đăng Tin tức/Thông báo/Biểu mẫu và tệp đính kèm (API tạm, cổng 8798, dữ liệu tạm)."""
import http.client, json, os, shutil, subprocess, sys, tempfile, time
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
D = tempfile.mkdtemp(); ENV = dict(os.environ, STUDYTASK_DATA=D, STUDYTASK_PORT='8798')
subprocess.run([sys.executable, API, 'create-user', 'ad01', 'adminpass1', 'admin', 'AD'], env=ENV, check=True, capture_output=True)
srv = subprocess.Popen([sys.executable, API, 'serve'], env=ENV, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
ok = True


def req(m, p, b=None, ck='', raw_body=None):
    c = http.client.HTTPConnection('127.0.0.1', 8798, timeout=10)
    body = raw_body if raw_body is not None else (json.dumps(b) if b is not None else None)
    c.request(m, p, body, {'Content-Type': 'application/json', 'Cookie': ck})
    r = c.getresponse(); sc = r.getheader('Set-Cookie'); raw = r.read()
    try: js = json.loads(raw.decode()) if raw else {}
    except ValueError: js = {}
    return r.status, js, (sc.split(';')[0] if sc and 'st_session=' in sc else '')


def wait_ready(seconds=15):
    end = time.time() + seconds
    while time.time() < end:
        if srv.poll() is not None:
            print('FAIL API thoát ngay khi khởi động, có thể trùng cổng 8798'); shutil.rmtree(D, ignore_errors=True); sys.exit(1)
        try:
            if req('GET', '/api/auth/me')[0] == 200: return
        except OSError:
            pass
        time.sleep(0.2)
    srv.terminate(); shutil.rmtree(D, ignore_errors=True); print('FAIL API không sẵn sàng'); sys.exit(1)


def chk(n, c):
    global ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + n)


def shared(ck):
    return req('GET', '/api/doc/sharedData/global', ck=ck)[1].get('data') or {}


def put(ck, data, merge=True):
    return req('PUT', '/api/doc/sharedData/global', {'data': data, 'merge': merge}, ck)[0]


def add(ck, key, item):
    return put(ck, {key: [item] + shared(ck).get(key, [])})


def edit(ck, key, id_, **change):
    return put(ck, {key: [dict(x, **change) if x['id'] == id_ else x for x in shared(ck)[key]]})


def drop(ck, key, id_):
    return put(ck, {key: [x for x in shared(ck)[key] if x['id'] != id_]})


def upload(ck, name, data):
    return req('POST', f'/api/upload?filename={name}&purpose=notice', ck=ck, raw_body=data)


try:
    wait_ready()
    ad = req('POST', '/api/auth/login', {'username': 'ad01', 'password': 'adminpass1'})[2]
    uid, ck = {}, {}
    for u, role, name in (('dt01', 'training', 'DT'), ('tc01', 'finance', 'TC'), ('gv01', 'teacher', 'Cô A'), ('gv02', 'teacher', 'Thầy B'), ('sv01', 'student', 'SV')):
        uid[u] = req('POST', '/api/admin/users', {'username': u, 'password': 'matkhau123', 'profile': {'name': name, 'role': role, 'subjectIds': [1]}}, ad)[1]['uid']
        ck[u] = req('POST', '/api/auth/login', {'username': u, 'password': 'matkhau123'})[2]
    dt, tc, gv, gv2, sv = (ck[u] for u in ('dt01', 'tc01', 'gv01', 'gv02', 'sv01'))

    old_news = {'id': 1, 'title': 'Tin cũ', 'author': 'Nhà trường'}           # dữ liệu trước khi có lĩnh vực
    chk('Admin ghi dữ liệu ban đầu', put(ad, {'subjects': [{'id': 1, 'name': 'Toan'}], 'news': [old_news], 'forms': []}) == 200)
    chk('mọi vai trò đọc được tin cũ', all(shared(c).get('news') == [old_news] for c in (ad, dt, tc, gv, sv)))

    item = lambda i, who, scope, label, key='author': {'id': i, 'title': f't{i}', 'scope': scope, 'authorUid': uid.get(who, who), key: label}

    chk('giáo viên chưa phân công không đăng được tin', add(gv, 'news', item(10, 'gv01', 'school', 'Cô A')) == 403)
    chk('giáo viên chưa phân công không đăng được biểu mẫu', add(gv, 'forms', item(11, 'gv01', 'school', 'Cô A', 'uploadedBy')) == 403)
    chk('giáo viên chưa phân công không xóa được tin', drop(gv, 'news', 1) == 403)
    chk('giáo viên chưa phân công không tải được tệp đính kèm', upload(gv, 'a.pdf', b'%PDF-1.4')[0] == 403)
    chk('giáo viên không tự phân công cho mình', req('PUT', f'/api/doc/user/{uid["gv01"]}', {'data': {'postScopes': ['school']}}, gv)[0] == 403)
    chk('sinh viên không đăng được', add(sv, 'news', item(12, 'sv01', 'school', 'SV')) == 403)
    chk('sinh viên không tải được tệp', upload(sv, 'a.pdf', b'%PDF-1.4')[0] == 403)

    chk('Đào tạo đăng tin đào tạo', add(dt, 'news', item(20, 'dt01', 'training', 'Phòng Đào tạo')) == 200)
    chk('Đào tạo không đăng tin tài chính', add(dt, 'news', item(21, 'dt01', 'finance', 'Phòng Đào tạo')) == 403)
    chk('Đào tạo không sửa tin cũ (thông báo chung)', edit(dt, 'news', 1, title='x') == 403)
    chk('Đào tạo không mạo danh phòng khác', add(dt, 'news', item(22, 'dt01', 'training', 'Phòng Tài chính')) == 403)
    chk('Đào tạo vẫn ghi được dữ liệu khác', put(dt, {'subjects': [{'id': 1, 'name': 'Toan 1'}]}) == 200)
    chk('Đào tạo không xóa cả danh sách tin bằng ghi không merge', put(dt, {'subjects': [{'id': 1, 'name': 'Toan 1'}]}, merge=False) == 403)

    chk('Tài chính đăng tin tài chính', add(tc, 'news', item(30, 'tc01', 'finance', 'Phòng Tài chính')) == 200)
    chk('Tài chính đăng biểu mẫu tài chính', add(tc, 'forms', item(31, 'tc01', 'finance', 'Phòng Tài chính', 'uploadedBy')) == 200)
    chk('Tài chính không sửa tin đào tạo', edit(tc, 'news', 20, title='x') == 403)
    chk('Tài chính không xóa tin đào tạo', drop(tc, 'news', 20) == 403)
    chk('Tài chính không chuyển tin đào tạo sang tài chính', edit(tc, 'news', 20, scope='finance') == 403)
    chk('Tài chính không chuyển tin của mình sang đào tạo', edit(tc, 'news', 30, scope='training') == 403)
    chk('Tài chính không ghi dữ liệu khác', put(tc, {'subjects': []}) == 403)
    chk('Tài chính không thêm khóa lạ', put(tc, {'grades': {'x': 1}}) == 403)
    chk('Tài chính sửa tin của mình', edit(tc, 'news', 30, title='Học phí') == 200)

    chk('Admin phân công giáo viên đăng thông báo chung', req('PUT', f'/api/doc/user/{uid["gv01"]}', {'data': {'postScopes': ['school']}}, ad)[0] == 200)
    req('PUT', f'/api/doc/user/{uid["gv02"]}', {'data': {'postScopes': ['school']}}, ad)
    notice = dict(item(40, 'gv01', 'school', 'Cô A'), category='thongBao', topic='tamNgung')
    chk('giáo viên được phân công đăng thông báo chung', add(gv, 'news', notice) == 200)
    chk('giáo viên được phân công không đăng ngoài phạm vi', add(gv, 'news', item(41, 'gv01', 'training', 'Cô A')) == 403)
    chk('giáo viên được phân công không sửa tin của Admin', edit(gv, 'news', 1, title='x') == 403)
    chk('giáo viên khác cùng phạm vi không xóa bài của đồng nghiệp', drop(gv2, 'news', 40) == 403)
    chk('giáo viên không đứng tên người khác', add(gv, 'news', item(42, uid['gv02'], 'school', 'Cô A')) == 403)
    chk('giáo viên được phân công sửa bài của mình', edit(gv, 'news', 40, title='Tạm ngưng phòng máy') == 200)
    chk('không đăng trùng mã tin', add(gv, 'news', dict(notice, title='trùng')) == 403)
    chk('Admin sửa mọi tin, kể cả gán lĩnh vực cho tin cũ', edit(ad, 'news', 1, scope='training') == 200)
    chk('phòng ghi lại nguyên danh sách thì không bị chặn', put(tc, {'news': shared(tc)['news']}) == 200)

    st, j, _ = upload(tc, 'cong-van.pdf', b'%PDF-1.4 noi dung')
    url = j.get('url', '')
    chk('Tài chính tải công văn', st == 200 and url.startswith('/uploads/notices/'))
    chk('đính kèm công văn vào tin', edit(tc, 'news', 30, attachments=[{'url': url, 'name': 'cong-van.pdf'}]) == 200)
    chk('không đính kèm đường dẫn lạ', edit(tc, 'news', 30, attachments=[{'url': 'javascript:alert(1)', 'name': 'x'}]) == 403)
    chk('không đính kèm tệp không tồn tại', edit(tc, 'news', 30, attachments=[{'url': '/uploads/notices/0123456789abcdef_x.pdf', 'name': 'x'}]) == 403)
    chk('tối đa 5 tệp mỗi tin', edit(tc, 'news', 30, attachments=[{'url': url, 'name': str(i)} for i in range(6)]) == 403)
    chk('biểu mẫu không nhận đường dẫn javascript:', edit(tc, 'forms', 31, url='javascript:alert(1)') == 403)
    path = '/api/files/notices/' + url.rsplit('/', 1)[-1]
    chk('sinh viên đã đăng nhập mở được công văn', req('GET', path, ck=sv)[0] == 200)
    chk('chưa đăng nhập không mở được', req('GET', path)[0] == 401)
    chk('sai loại tệp bị từ chối', upload(tc, 'a.zip', b'PK123')[0] == 400)
    chk('nội dung không đúng đuôi bị từ chối', upload(tc, 'a.pdf', b'khong phai pdf')[0] == 400)
    try:
        big = upload(tc, 'a.pdf', b'%PDF' + b'0' * (10 * 1024 * 1024 + 1))[0]
    except OSError:
        big = 413      # máy chủ trả lỗi và đóng kết nối trước khi nhận hết
    chk('tệp quá 10 MB bị từ chối', big == 413)
finally:
    srv.terminate(); srv.wait(); shutil.rmtree(D, ignore_errors=True)
sys.exit(0 if ok else 1)
