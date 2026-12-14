#!/usr/bin/env python3
"""Việc 2 tuần 11 – máy chủ kiểm tra tỉ lệ quy chế điểm (gradingPolicies) khi ghi: tổng 100%, giới hạn theo nhóm môn,
chuyên cần tối đa, bắt buộc có cuối kỳ. Trước đây chỉ giao diện kiểm tra, gọi thẳng API vẫn lưu được tỉ lệ sai ([D3] mục 8).
API tạm cổng 8822, dữ liệu tạm, không đụng dữ liệu thật."""
import http.client, json, os, shutil, subprocess, sys, tempfile, time
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
PORT = 8822
D = tempfile.mkdtemp(); ENV = dict(os.environ, STUDYTASK_DATA=D, STUDYTASK_PORT=str(PORT))
subprocess.run([sys.executable, API, 'create-user', 'ad01', 'adminpass1', 'admin', 'AD'], env=ENV, check=True, capture_output=True)
srv = subprocess.Popen([sys.executable, API, 'serve'], env=ENV, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
ok = True


def req(m, p, b=None, ck=''):
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=5)
    c.request(m, p, json.dumps(b) if b is not None else None, {'Content-Type': 'application/json', 'Cookie': ck})
    r = c.getresponse(); sc = r.getheader('Set-Cookie'); raw = r.read().decode()
    try: js = json.loads(raw) if raw else {}
    except ValueError: js = {}
    return r.status, js, (sc.split(';')[0] if sc and 'st_session=' in sc else '')


def wait_ready(seconds=15):
    end = time.time() + seconds
    while time.time() < end:
        if srv.poll() is not None:
            print('FAIL API thoát ngay khi khởi động (mã %s), có thể trùng cổng %d' % (srv.returncode, PORT)); shutil.rmtree(D, ignore_errors=True); sys.exit(1)
        try:
            if req('GET', '/api/auth/me')[0] == 200: return
        except OSError:
            pass
        time.sleep(0.2)
    srv.terminate(); shutil.rmtree(D, ignore_errors=True); print('FAIL API không sẵn sàng sau %d giây' % seconds); sys.exit(1)


def chk(n, c):
    global ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + n)


def login(u, pw='matkhau123'):
    return req('POST', '/api/auth/login', {'username': u, 'password': pw})[2]


W = lambda cc, bt, gk, ck: {'cc': cc, 'bt': bt, 'gk': gk, 'ck': ck}
put = lambda ck, id_, data: req('PUT', f'/api/doc/gradingPolicies/{id_}', {'data': data, 'merge': False}, ck)
get = lambda ck, id_: req('GET', f'/api/doc/gradingPolicies/{id_}', ck=ck)[1].get('data') or {}

try:
    wait_ready()
    ad = login('ad01', 'adminpass1')
    for u, role, subs in (('dt01', 'training', []), ('gv01', 'teacher', [1])):
        req('POST', '/api/admin/users', {'username': u, 'password': 'matkhau123', 'profile': {'name': u, 'role': role, 'subjectIds': subs}}, ad)
    dt, gv = login('dt01'), login('gv01')
    chk('tạo đủ tài khoản thử (Đào tạo, giáo viên)', dt and gv)

    # ── tỉ lệ đúng lưu được ──
    s, _, _ = put(dt, 1, {'preset': 'L1', 'auto': False, 'weights': W(10, 15, 20, 55)})
    chk('L1 10/15/20/55 (đúng quy chế) lưu được', s == 200)
    chk('H1 thực hành 10/50/0/40 lưu được', put(dt, 2, {'preset': 'H1', 'auto': False, 'weights': W(10, 50, 0, 40)})[0] == 200)
    chk('tỉ lệ để trống ("") được coi là 0% như giao diện', put(dt, 3, {'preset': 'H1', 'auto': False, 'weights': W(10, 50, '', 40)})[0] == 200)
    chk('chưa đặt tỉ lệ (chỉ chọn loại môn) vẫn lưu được', put(dt, 4, {'preset': 'L2'})[0] == 200)
    chk('môn hướng dẫn (guided) không xét tỉ lệ', put(dt, 5, {'preset': 'HD', 'guided': True, 'weights': W(0, 0, 0, 100)})[0] == 200)

    # ── tỉ lệ sai bị từ chối, dữ liệu cũ giữ nguyên ──
    s, js, _ = put(dt, 1, {'preset': 'L1', 'auto': False, 'weights': W(10, 15, 20, 45)})
    chk('tổng 90% bị từ chối (400 bad-policy)', s == 400 and 'bad-policy' in json.dumps(js))
    chk('sau khi bị từ chối, tỉ lệ cũ của môn 1 vẫn còn', (get(dt, 1).get('weights') or {}).get('ck') == 55)
    chk('cuối kỳ 80% vượt giới hạn 50–70% của môn lý thuyết bị từ chối', put(dt, 6, {'preset': 'L1', 'weights': W(0, 10, 10, 80)})[0] == 400)
    chk('chuyên cần 25% bị từ chối', put(dt, 6, {'preset': 'Q70', 'weights': W(25, 30, 15, 30)})[0] == 400)
    chk('không có cuối kỳ bị từ chối', put(dt, 6, {'preset': 'Q70', 'weights': W(10, 60, 30, 0)})[0] == 400)
    chk('tỉ lệ không phải số bị từ chối', put(dt, 6, {'preset': 'L1', 'weights': W(10, 'abc', 20, 55)})[0] == 400)
    chk('loại môn không có trong quy chế bị từ chối', put(dt, 6, {'preset': 'XYZ', 'weights': W(10, 15, 20, 55)})[0] == 400)
    chk('môn thực hành thiếu số tín chỉ bị từ chối',
        put(dt, 6, {'preset': 'L1', 'weights': W(10, 15, 20, 55), 'practice': {'enabled': True, 'theoryCredits': 2, 'practiceCredits': 0}})[0] == 400)

    # ── không lách được qua đường append ──
    s = req('POST', '/api/doc/gradingPolicies/1/append', {'field': 'ghiChu', 'value': 'x', 'set': {'weights': W(0, 0, 0, 100)}}, dt)[0]
    chk('ghi tỉ lệ sai qua append (set) cũng bị từ chối', s == 400)
    chk('môn 1 vẫn giữ tỉ lệ đúng sau lần append bị từ chối', (get(dt, 1).get('weights') or {}).get('ck') == 55)

    # ── quyền kiểm tra trước nội dung ──
    chk('giáo viên ghi tỉ lệ sai vẫn nhận 403 (quyền), không phải 400', put(gv, 1, {'preset': 'L1', 'weights': W(0, 0, 0, 100)})[0] == 403)
finally:
    srv.terminate()
    try: srv.wait(timeout=5)
    except subprocess.TimeoutExpired: srv.kill()
    shutil.rmtree(D, ignore_errors=True)

print('\nKẾT QUẢ:', 'ĐẠT' if ok else 'CÓ LỖI')
sys.exit(0 if ok else 1)