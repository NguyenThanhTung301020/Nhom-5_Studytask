#!/usr/bin/env python3
"""API tạm cho kiểm thử đầu cuối (việc 1 tuần 10): cổng 8787, dữ liệu tạm, xóa khi dừng."""
import datetime, http.client, json, os, shutil, sqlite3, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
API = os.path.join(HERE, '..', '..', 'server', 'studytask_api.py')
D = tempfile.mkdtemp(prefix='st-e2e-')
ENV = dict(os.environ, STUDYTASK_DATA=D, STUDYTASK_PORT='8787', PYTHONIOENCODING='utf-8')
subprocess.run([sys.executable, API, 'create-user', 'ad01', 'adminpass1', 'admin', 'Admin E2E'], env=ENV, check=True, capture_output=True)
# Kho sách: danh mục chỉ nạp bằng scripts/import_library.py, không ghi được qua API; ở đây ghi thẳng 2 sách giả vào CSDL tạm (không có tệp PDF)
_c = sqlite3.connect(os.path.join(D, 'studytask.db'))
for _i, _t, _g in (('sach-hoa', 'Sách Hóa E2E', 'khoa-hoc'), ('truyen-e2e', 'Truyện E2E', 'thieu-nhi')):
    _c.execute('INSERT INTO docs VALUES (?,?,?)', ('libraryBooks', _i, json.dumps({'id': _i, 'title': _t, 'genre': _g, 'author': 'Tác giả E2E', 'pages': 12,
               'size': 2048, 'year': 1950, 'sourceId': 'e2e', 'sourceUrl': 'https://archive.org/details/e2e', 'licenseLabel': 'Phạm vi công cộng'}, ensure_ascii=False)))
_c.commit(); _c.close()
# Hàng đợi kết nối mặc định của socketserver là 5: trên Windows, nhiều trang cùng mở thì kết nối thứ 6 bị từ chối (502). Chỉ nới cho API tạm này.
CHAY = "import runpy, socketserver, sys; socketserver.TCPServer.request_queue_size = 128; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')"
srv = subprocess.Popen([sys.executable, '-c', CHAY, API, 'serve'], env=ENV)


def req(m, p, b=None, ck=''):
    c = http.client.HTTPConnection('127.0.0.1', 8787, timeout=5)
    c.request(m, p, json.dumps(b) if b is not None else None, {'Content-Type': 'application/json', 'Cookie': ck})
    r = c.getresponse(); sc = r.getheader('Set-Cookie') or ''; r.read()
    if m != 'GET' and r.status >= 400: print(f'E2E: {m} {p} -> {r.status}', file=sys.stderr, flush=True)
    return r.status, (sc.split(';')[0] if 'st_session=' in sc else '')


def login(u, pw):
    return req('POST', '/api/auth/login', {'username': u, 'password': pw})[1]


try:
    for _ in range(75):                      # chờ API trả lời thật
        try:
            if req('GET', '/api/auth/me')[0] == 200: break
        except OSError: pass
        time.sleep(0.2)
    ad = login('ad01', 'adminpass1')
    # môn 3 + gv02, sv03, sv04, dt01, tc01: luồng nghiệp vụ và ca mở mọi trang (luong-nghiep-vu, mo-moi-trang), đủ loại dữ liệu để trang có nội dung
    VN = datetime.timezone(datetime.timedelta(hours=7))
    ngay = lambda n: (datetime.datetime.now(VN) + datetime.timedelta(days=n)).strftime('%Y-%m-%d')
    # môn 2 + sv02 riêng cho luồng giáo viên (giao bài, nhập điểm), không đụng dữ liệu của các ca sinh viên ở môn 1
    for u, role, subs in (('gv01', 'teacher', [1, 2]), ('sv01', 'student', [1]), ('sv02', 'student', [2]),
                          ('gv02', 'teacher', [3]), ('sv03', 'student', [3]), ('sv04', 'student', [3]), ('gv03', 'teacher', []), ('dt01', 'training', []), ('tc01', 'finance', [])):
        req('POST', '/api/admin/users', {'username': u, 'password': 'matkhau123',
            'profile': {'name': u.upper() + ' E2E', 'role': role, 'subjectIds': subs}}, ad)
    # Lớp chỉ có khi nhập danh sách lớp; gán thẳng cho sv04 để có lớp học phần mà phân công giáo viên
    _c = sqlite3.connect(os.path.join(D, 'studytask.db'))
    _c.execute("UPDATE docs SET data=json_set(data, '$.classId', 'K1', '$.className', 'Lớp K1') WHERE col='user' AND json_extract(data, '$.username')='sv04'")
    _c.commit(); _c.close()
    EXAMS = [{'id': 61, 'subjectId': 3, 'date': ngay(10), 'start': '07:30', 'end': '09:00', 'room': 'A2', 'format': 'tuLuan'},
             {'id': 62, 'subjectId': 3, 'date': ngay(-10), 'start': '13:00', 'end': '14:00', 'room': 'A3', 'format': 'tracNghiem'}]
    req('PUT', '/api/doc/sharedData/global', {'data': {
        'subjects': [{'id': 1, 'code': 'E2E01', 'name': 'Toán E2E'}, {'id': 2, 'code': 'E2E02', 'name': 'Lý E2E', 'credits': 3},
                     {'id': 3, 'code': 'E2E03', 'name': 'Hóa E2E', 'credits': 3},
                     {'id': 9, 'code': 'E2E09', 'name': 'Sử E2E cũ', 'credits': 2, 'trangThai': 'da-ket-thuc', 'khoa': '2015-2019', 'namHoc': '2015-2016', 'ky': 1}],
        'homeworks': [{'id': 7, 'subjectId': 1, 'title': 'Bài tập E2E', 'dueDate': '2099-12-31',
                       'allowSubmit': True, 'allowedExts': ['pdf']},
                      {'id': 8, 'subjectId': 3, 'title': 'Bài tập Hóa', 'dueDate': ngay(5), 'allowSubmit': True, 'allowedExts': ['pdf']},
                      {'id': 9, 'subjectId': 3, 'title': 'Bài tập Hóa cũ', 'dueDate': ngay(-5), 'allowSubmit': False}],
        'deadlines': [{'id': 31, 'subjectId': 3, 'title': 'Deadline gần', 'dueDate': ngay(2), 'priority': 'high', 'status': 'pending'},
                      {'id': 32, 'subjectId': 3, 'title': 'Deadline trễ', 'dueDate': ngay(-3), 'priority': 'low', 'status': 'in_progress'},
                      {'id': 33, 'subjectId': 3, 'title': 'Deadline xong', 'dueDate': ngay(-9), 'priority': 'medium', 'status': 'completed'}],
        'materials': [{'id': 41, 'subjectId': 3, 'title': 'Slide Hóa', 'type': 'slide', 'url': 'https://example.com/slide', 'uploadedAt': ngay(-7)}],
        'schedule': [{'id': 51, 'subjectId': 3, 'day': 2, 'start': '07:30', 'end': '09:45', 'tietStart': 1, 'tietEnd': 3, 'room': 'A1',
                      'startDate': ngay(-30), 'endDate': ngay(60)},
                     {'id': 52, 'subjectId': 3, 'day': 5, 'start': '18:00', 'end': '19:30', 'tietStart': 13, 'tietEnd': 14, 'format': 'online',
                      'link': 'https://example.com/lop', 'startDate': ngay(-30), 'endDate': ngay(60)}],
        'exams': EXAMS,
        'news': [{'id': 71, 'title': 'Tin E2E', 'category': 'hocVu', 'pinned': True, 'content': 'Nội dung tin', 'author': 'Phòng Đào tạo', 'scope': 'training', 'date': ngay(-1)}],
        'forms': [{'id': 81, 'title': 'Đơn E2E', 'category': 'donTu', 'description': 'Mẫu đơn', 'url': '', 'uploadedBy': 'Phòng Đào tạo', 'scope': 'training', 'date': ngay(-1)}]}}, ad)
    gv = login('gv01', 'matkhau123')
    q = {'id': 1, 'subjectId': 1, 'title': 'Đề E2E', 'description': '', 'dueDate': '2099-12-31',
         'createdAt': '2026-12-07T00:00:00Z', 'questions': [
             {'id': 1, 'text': 'Câu 1', 'type': 'single',
              'answers': [{'id': a, 'text': a.upper(), 'correct': a == 'b'} for a in 'abcd']}]}
    req('PUT', '/api/doc/sharedData/global', {'data': {'quizzes': [{**q, 'status': 'draft'}]}}, gv)
    req('PUT', '/api/doc/sharedData/global', {'data': {'quizzes': [{**q, 'status': 'active'}]}}, gv)
    # admin thêm đề môn 3: danh sách gửi lên phải giữ nguyên đề môn 1 đang mở
    mo1 = {**q, 'status': 'active'}
    de = lambda i, ten: {**q, 'id': i, 'subjectId': 3, 'title': ten, 'status': 'draft'}
    req('PUT', '/api/doc/sharedData/global', {'data': {'quizzes': [mo1, de(2, 'Đề Hóa'), de(3, 'Đề Hóa nháp'), de(4, 'Đề thi phòng máy')]}}, ad)
    req('PUT', '/api/doc/sharedData/global', {'data': {'quizzes': [mo1, {**de(2, 'Đề Hóa'), 'status': 'active'}, de(3, 'Đề Hóa nháp'),
                                                                   {**de(4, 'Đề thi phòng máy'), 'status': 'active'}]}}, ad)
    req('PUT', '/api/doc/sharedData/global', {'data': {'exams': EXAMS + [      # ca thi trực tuyến mở cả ngày hôm nay
        {'id': 63, 'subjectId': 3, 'date': ngay(0), 'start': '00:00', 'end': '23:59', 'room': 'Phòng máy 1', 'format': 'online', 'quizId': 4}]}}, ad)
    print('E2E: du lieu mau san sang', flush=True)
    srv.wait()
finally:
    srv.terminate(); shutil.rmtree(D, ignore_errors=True)