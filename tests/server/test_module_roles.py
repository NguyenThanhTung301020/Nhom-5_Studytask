#!/usr/bin/env python3
"""Việc 2 tuần 10 – quyền đọc/ghi các collection nghiệp vụ trong can(): quy chế điểm (gradingPolicies, gradingColumns),
học phí (financeConfig, tuition), chương trình đào tạo (curriculum), khóa luận (theses).
Trước đây chỉ rules test trên Firestore Emulator kiểm tra các quyền này (đã bỏ); nay kiểm tra thẳng trên API máy chủ.
API tạm cổng 8821, dữ liệu tạm, không đụng dữ liệu thật."""
import http.client, json, os, shutil, subprocess, sys, tempfile, time
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
PORT = 8821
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


put = lambda ck, col, id_, data: req('PUT', f'/api/doc/{col}/{id_}', {'data': data}, ck)[0]
get = lambda ck, col, id_: req('GET', f'/api/doc/{col}/{id_}', ck=ck)[0]
delete = lambda ck, col, id_: req('DELETE', f'/api/doc/{col}/{id_}', ck=ck)[0]
denied = lambda s: s in (401, 403)

try:
    wait_ready()
    ad = login('ad01', 'adminpass1')
    mku = lambda u, role, subs: req('POST', '/api/admin/users', {'username': u, 'password': 'matkhau123',
                                                                  'profile': {'name': u, 'role': role, 'subjectIds': subs}}, ad)[1].get('uid')
    uid = {u: mku(u, role, subs) for u, role, subs in (('dt01', 'training', []), ('tc01', 'finance', []), ('gv01', 'teacher', [1]),
                                                      ('sv01', 'student', [1]), ('sv02', 'student', [1]))}
    dt, tc, gv, sv1, sv2 = (login(u) for u in ('dt01', 'tc01', 'gv01', 'sv01', 'sv02'))
    chk('tạo đủ tài khoản thử (Đào tạo, Tài chính, giáo viên môn 1, 2 sinh viên)', all(uid.values()) and all((dt, tc, gv, sv1, sv2)))

    # ── Quy chế điểm: tỉ lệ điểm theo môn (gradingPolicies) ──
    chk('Phòng Đào tạo ĐƯỢC đặt tỉ lệ điểm môn 1', put(dt, 'gradingPolicies', 1, {'preset': 'L1'}) == 200)
    chk('Admin ĐƯỢC đặt tỉ lệ điểm', put(ad, 'gradingPolicies', 2, {'preset': 'L2'}) == 200)
    chk('giáo viên KHÔNG sửa được tỉ lệ điểm', denied(put(gv, 'gradingPolicies', 1, {'preset': 'L2'})))
    chk('sinh viên KHÔNG sửa được tỉ lệ điểm', denied(put(sv1, 'gradingPolicies', 1, {'preset': 'L2'})))
    chk('Phòng Tài chính KHÔNG sửa được tỉ lệ điểm', denied(put(tc, 'gradingPolicies', 1, {'preset': 'L2'})))
    chk('sinh viên ĐỌC được tỉ lệ điểm', get(sv1, 'gradingPolicies', 1) == 200)
    chk('chưa đăng nhập KHÔNG đọc được tỉ lệ điểm', denied(get('', 'gradingPolicies', 1)))

    # ── Quy chế điểm: cột bài tập tính điểm (gradingColumns), giáo viên chỉ chọn cho môn mình dạy ──
    chk('giáo viên ĐƯỢC chọn cột bài tập cho môn mình dạy (môn 1)', put(gv, 'gradingColumns', 1, {'counted': {'7': True}}) == 200)
    chk('giáo viên KHÔNG chọn cột cho môn không dạy (môn 5)', denied(put(gv, 'gradingColumns', 5, {'counted': {}})))
    chk('Phòng Đào tạo KHÔNG chọn cột bài tập', denied(put(dt, 'gradingColumns', 1, {'counted': {}})))
    chk('sinh viên KHÔNG chọn cột bài tập', denied(put(sv1, 'gradingColumns', 1, {'counted': {}})))
    chk('Admin ĐƯỢC chọn cột cho mọi môn', put(ad, 'gradingColumns', 5, {'counted': {}}) == 200)

    # ── Chương trình đào tạo (curriculum) và khóa luận (theses): chỉ Admin, Phòng Đào tạo ghi ──
    for col, id_, label in (('curriculum', 'khung-thu', 'chương trình đào tạo'), ('theses', 't1', 'công bố khóa luận')):
        chk(f'Phòng Đào tạo ĐƯỢC ghi {label}', put(dt, col, id_, {'title': 'Thử'}) == 200)
        chk(f'giáo viên KHÔNG ghi được {label}', denied(put(gv, col, id_, {'title': 'Sửa'})))
        chk(f'sinh viên KHÔNG ghi được {label}', denied(put(sv1, col, id_, {'title': 'Sửa'})))
        chk(f'Phòng Tài chính KHÔNG ghi được {label}', denied(put(tc, col, id_, {'title': 'Sửa'})))
        if col == 'theses':          # đề tài chưa hoàn thành, sinh viên không thuộc đề tài thì không đọc được (test_theses.py kiểm phần còn lại)
            chk(f'sinh viên không liên quan KHÔNG đọc được {label} đang làm', get(sv1, col, id_) == 403)
            put(dt, col, id_, {'title': 'Thử', 'defenseDate': '2020-06-01'})
        chk(f'sinh viên ĐỌC được {label}', get(sv1, col, id_) == 200)
        chk(f'sinh viên KHÔNG xóa được {label}', denied(delete(sv1, col, id_)))
    chk('Phòng Đào tạo ĐƯỢC xóa khóa luận', delete(dt, 'theses', 't1') == 200)

    # ── Học phí: đơn giá (financeConfig) chỉ Admin, Phòng Tài chính ghi ──
    chk('Phòng Tài chính ĐƯỢC đặt đơn giá tín chỉ', put(tc, 'financeConfig', 'current', {'pricePerCredit': 500000}) == 200)
    chk('Phòng Đào tạo KHÔNG sửa được đơn giá', denied(put(dt, 'financeConfig', 'current', {'pricePerCredit': 1})))
    chk('sinh viên KHÔNG sửa được đơn giá', denied(put(sv1, 'financeConfig', 'current', {'pricePerCredit': 1})))
    chk('sinh viên ĐỌC được đơn giá', get(sv1, 'financeConfig', 'current') == 200)

    # ── Học phí: công nợ từng sinh viên (tuition) ──
    chk('Phòng Tài chính ĐƯỢC ghi nhận thanh toán của sinh viên', put(tc, 'tuition', uid['sv01'], {'payments': [{'amount': 1000000}]}) == 200)
    chk('sinh viên KHÔNG tự ghi đã nộp tiền', denied(put(sv1, 'tuition', uid['sv01'], {'payments': [{'amount': 99999999}]})))
    chk('sinh viên XEM được công nợ của mình', get(sv1, 'tuition', uid['sv01']) == 200)
    chk('sinh viên KHÔNG xem được công nợ của người khác', denied(get(sv2, 'tuition', uid['sv01'])))
    chk('giáo viên, Phòng Đào tạo KHÔNG xem được công nợ của sinh viên', denied(get(gv, 'tuition', uid['sv01'])) and denied(get(dt, 'tuition', uid['sv01'])))
    chk('Phòng Đào tạo KHÔNG ghi được công nợ', denied(put(dt, 'tuition', uid['sv01'], {'payments': []})))
    d = req('GET', f'/api/doc/tuition/{uid["sv01"]}', ck=tc)[1].get('data') or {}
    chk('lần ghi bị chặn không làm đổi số tiền đã ghi nhận', d.get('payments') == [{'amount': 1000000}])
finally:
    srv.terminate()
    try: srv.wait(timeout=5)
    except subprocess.TimeoutExpired: srv.kill()
    shutil.rmtree(D, ignore_errors=True)

print('\nKẾT QUẢ:', 'ĐẠT' if ok else 'CÓ LỖI')
sys.exit(0 if ok else 1)
