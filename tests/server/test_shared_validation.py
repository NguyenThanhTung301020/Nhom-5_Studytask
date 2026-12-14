#!/usr/bin/env python3
"""Việc 1 tuần 11 ([Bảng 2] mục 8, [D3] mục 5): máy chủ kiểm tra cấu trúc và kiểu dữ liệu khi ghi deadline, bài tập, tài liệu,
lịch học và điểm nhập tay vào sharedData/global (trước đây chỉ kiểm tra quyền ghi).

Mỗi nhóm dữ liệu có: dữ liệu hợp lệ được nhận, thiếu trường bắt buộc (mục không có `subjectId` là mục chung, hợp lệ), sai kiểu, giá trị không hợp lệ, dữ liệu biên hợp lệ.
Mỗi ca kiểm tra cả mã HTTP lẫn CSDL SQLite sau thao tác (ca bị từ chối: CSDL không đổi; ca được nhận: mục có trong CSDL).
Thêm: mục cũ không đổi vẫn ghi lại được, quyền của sinh viên/giáo viên/Phòng Tài chính không đổi, tuyến append cũng được kiểm tra.

Chạy trên API tạm (cổng 8831, dữ liệu tạm):
    python3 tests/server/test_shared_validation.py
    python3 -m unittest tests/server/test_shared_validation.py -v
"""
import copy, http.client, json, os, shutil, sqlite3, subprocess, sys, tempfile, time, unittest

PORT = 8831
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
PW = 'matkhau123'
MAX_UPLOAD = 25 * 1024 * 1024
S = {}      # trạng thái dùng chung của module: thư mục dữ liệu, tiến trình API, cookie, uid


def req(method, path, body=None, ck=''):
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=30)
    c.request(method, path, json.dumps(body) if body is not None else None,
              {'Content-Type': 'application/json', 'Cookie': ck, 'Origin': f'http://127.0.0.1:{PORT}'})
    r = c.getresponse()
    sc = r.getheader('Set-Cookie')
    raw = r.read().decode()
    c.close()
    try:
        js = json.loads(raw) if raw else {}
    except ValueError:
        js = {}
    return r.status, js, (sc.split(';')[0] if sc and 'st_session=' in sc else '')


def login(user, pw=PW):
    return req('POST', '/api/auth/login', {'username': user, 'password': pw})[2]


def stored():
    """Đọc thẳng sharedData/global trong SQLite (không qua API, không bị lọc theo người đọc)."""
    con = sqlite3.connect(os.path.join(S['data'], 'studytask.db'))
    try:
        row = con.execute("SELECT data FROM docs WHERE col='sharedData' AND id='global'").fetchone()
    finally:
        con.close()
    return json.loads(row[0]) if row else None


def write_raw(doc):
    """Ghi thẳng vào SQLite: giả lập dữ liệu cũ có từ trước khi máy chủ kiểm tra cấu trúc."""
    con = sqlite3.connect(os.path.join(S['data'], 'studytask.db'))
    try:
        con.execute("INSERT OR REPLACE INTO docs VALUES ('sharedData','global',?)", (json.dumps(doc, ensure_ascii=False),))
        con.commit()
    finally:
        con.close()


# ── Dữ liệu hợp lệ mẫu, theo đúng form nhập ở giao diện ───────────────────────────────────────────────────
SUBJECTS = [{'id': 1, 'code': 'MH01', 'name': 'Toán'}, {'id': 2, 'code': 'MH02', 'name': 'Lý'}]
DL = {'id': 101, 'subjectId': 1, 'title': 'Bài tập Chương 3', 'dueDate': '2026-12-20', 'priority': 'high',
      'status': 'pending', 'description': 'Hoàn thành bài 3.1 đến 3.5'}
HW = {'id': 201, 'subjectId': 1, 'title': 'Bài tập 1', 'type': 'assign', 'allowSubmit': True, 'allowedExts': ['pdf', 'docx'],
      'dueDate': '2026-12-19', 'description': 'Nộp bản PDF', 'fileUrl': '/uploads/0123456789abcdef_de_bai.pdf', 'fileName': 'Đề bài.pdf'}
MAT = {'id': 301, 'subjectId': 1, 'title': 'Giáo trình Toán', 'type': 'giaoTrinh', 'description': 'Tài liệu chính',
       'url': '/uploads/0123456789abcdef_giao_trinh.pdf', 'fileName': 'giao trinh.pdf', 'uploadedBy': 'GV01', 'uploadedAt': '2026-12-01'}
SCH = {'id': 401, 'subjectId': 1, 'day': 2, 'start': '07:30', 'end': '09:45', 'tietStart': 1, 'tietEnd': 3, 'room': 'A1.203',
       'teacher': 'GV01', 'format': 'offline', 'description': '', 'link': '', 'classId': '', 'className': '',
       'startDate': '2026-09-07', 'endDate': '2026-12-20'}
CELL = {'att': 9, 'gk': 7.5, 'ck': 8, 'hw': {'201': 9}, 'quiz': {'5': 10}, 'attData': {'score': 9}}


def base():
    """Bản sharedData/global ban đầu của mỗi ca: mỗi nhóm có sẵn một mục hợp lệ."""
    return {'subjects': copy.deepcopy(SUBJECTS), 'deadlines': [dict(DL)], 'homeworks': [copy.deepcopy(HW)],
            'materials': [dict(MAT)], 'schedule': [dict(SCH)], 'grades': {S['sv']: {'1': copy.deepcopy(CELL)}}}


def setUpModule():
    S['data'] = tempfile.mkdtemp()
    env = dict(os.environ, STUDYTASK_DATA=S['data'], STUDYTASK_PORT=str(PORT))
    subprocess.run([sys.executable, API, 'create-user', 'ad01', 'adminpass1', 'admin', 'AD'], env=env, check=True, capture_output=True)
    S['log'] = open(os.path.join(S['data'], 'srv.log'), 'w')
    S['srv'] = subprocess.Popen([sys.executable, API, 'serve'], env=env, stdout=S['log'], stderr=S['log'])
    end = time.time() + 20
    while True:
        if S['srv'].poll() is not None:
            raise RuntimeError(f'API thoát ngay khi khởi động (mã {S["srv"].returncode}), có thể trùng cổng {PORT}')
        try:
            if req('GET', '/api/auth/me')[0] == 200:
                break
        except OSError:
            pass
        if time.time() > end:
            raise RuntimeError('API không sẵn sàng sau 20 giây')
        time.sleep(0.2)
    S['ad'] = login('ad01', 'adminpass1')
    for name, role, subs in (('gv01', 'teacher', [1]), ('sv01', 'student', [1]), ('tc01', 'finance', []), ('tr01', 'training', [])):
        st, js, _ = req('POST', '/api/admin/users', {'username': name, 'password': PW, 'profile': {'name': name.upper(), 'role': role, 'subjectIds': subs}}, S['ad'])
        assert st == 200, js
        S[name + '_uid'] = js['uid']
    S['sv'] = S['sv01_uid']
    for name in ('gv01', 'sv01', 'tc01', 'tr01'):
        S[name] = login(name)


def tearDownModule():
    S['srv'].terminate()
    try:
        S['srv'].wait(10)
    except subprocess.TimeoutExpired:
        S['srv'].kill()
    S['log'].close()
    shutil.rmtree(S['data'], ignore_errors=True)


class Base(unittest.TestCase):
    def setUp(self):
        st, js, _ = req('PUT', '/api/doc/sharedData/global', {'data': base(), 'merge': False}, S['ad'])
        self.assertEqual(st, 200, js)
        self.before = stored()

    def put(self, data, who='ad', merge=True):
        st, js, _ = req('PUT', '/api/doc/sharedData/global', {'data': data, 'merge': merge}, S[who])
        return st, js

    def assert_rejected(self, data, code, who='ad', status=400):
        st, js = self.put(data, who)
        self.assertEqual(st, status, js)
        if code:
            self.assertEqual(js.get('error', {}).get('code'), code, js)
            self.assertTrue(js['error'].get('message'), js)
        self.assertEqual(stored(), self.before, 'dữ liệu bị từ chối nhưng CSDL đã thay đổi')

    def assert_saved(self, key, item, who='ad'):
        """Thêm `item` vào danh sách `key` (như giao diện: gửi lại cả danh sách) → 200 và mục có trong CSDL đúng như gửi."""
        st, js = self.put({key: self.before[key] + [item]}, who)
        self.assertEqual(st, 200, js)
        got = [x for x in stored()[key] if x.get('id') == item['id']]
        self.assertEqual(got, [item])

    def assert_item_rejected(self, key, item, code, who='ad', status=400):
        self.assert_rejected({key: self.before[key] + [item]}, code, who, status)

    def run_cases(self, key, code, cases, base_item):
        """cases: [(tên ca, hàm đổi mục mẫu, True = phải được nhận | False = phải bị từ chối)]."""
        for i, (name, change, accept) in enumerate(cases):
            with self.subTest(name):
                self.setUp()
                item = copy.deepcopy(base_item)
                item['id'] = 9000 + i
                change(item)
                if accept:
                    self.assert_saved(key, item)
                else:
                    self.assert_item_rejected(key, item, code)


def setv(**kw):
    return lambda x: x.update(kw)


def drop(*keys):
    return lambda x: [x.pop(k, None) for k in keys]


# ── 1. Deadline ──────────────────────────────────────────────────────────────────────────────────────────────
class DeadlineTest(Base):
    def test_hop_le_va_bien(self):
        self.run_cases('deadlines', 'bad-deadline', [
            ('deadline đủ trường như form giao diện', lambda x: None, True),
            ('chỉ có các trường bắt buộc (id, môn, tên, ngày hết hạn)', drop('priority', 'status', 'description'), True),
            ('tên đúng 200 ký tự', setv(title='T' * 200), True),
            ('ghi chú đúng 5000 ký tự', setv(description='x' * 5000), True),
            ('ngày 29/02 năm nhuận', setv(dueDate='2028-02-29'), True),
            ('mã dạng chuỗi', setv(id='dl-abc'), True),
            ('mức ưu tiên thấp, trạng thái đang làm', setv(priority='low', status='in_progress'), True),
            ('mục chung không gắn môn (không có subjectId)', drop('subjectId'), True),
        ], DL)

    def test_thieu_truong_bat_buoc(self):
        self.run_cases('deadlines', 'bad-deadline', [
            ('thiếu tên', drop('title'), False),
            ('thiếu ngày hết hạn', drop('dueDate'), False),
            ('thiếu mã', drop('id'), False),
        ], DL)

    def test_sai_kieu(self):
        self.run_cases('deadlines', 'bad-deadline', [
            ('tên là số', setv(title=123), False),
            ('môn học là chuỗi "1"', setv(subjectId='1'), False),
            ('ngày hết hạn là số', setv(dueDate=20261220), False),
            ('mức ưu tiên là số', setv(priority=1), False),
            ('ghi chú là danh sách', setv(description=['a']), False),
            ('mã là true', setv(id=True), False),
        ], DL)

    def test_gia_tri_khong_hop_le(self):
        self.run_cases('deadlines', 'bad-deadline', [
            ('tên chỉ có khoảng trắng', setv(title='   '), False),
            ('tên 201 ký tự', setv(title='T' * 201), False),
            ('ngày không có thật 30/02', setv(dueDate='2026-02-30'), False),
            ('ngày sai định dạng dd-mm-yyyy', setv(dueDate='20-12-2026'), False),
            ('mức ưu tiên lạ', setv(priority='urgent'), False),
            ('trạng thái lạ', setv(status='done'), False),
            ('môn học không tồn tại', setv(subjectId=99), False),
            ('trường lạ', setv(isAdmin=True), False),
            ('ghi chú 5001 ký tự', setv(description='x' * 5001), False),
        ], DL)
        with self.subTest('trùng mã với deadline có sẵn'):
            self.setUp()
            self.assert_item_rejected('deadlines', {**DL, 'title': 'Bản sao'}, 'bad-deadline')
        with self.subTest('danh sách không phải mảng'):
            self.setUp()
            self.assert_rejected({'deadlines': {'id': 1}}, 'bad-deadline')

    def test_sua_muc_co_san(self):
        st, js = self.put({'deadlines': [{**DL, 'status': 'completed'}]})
        self.assertEqual(st, 200, js)
        self.assertEqual(stored()['deadlines'][0]['status'], 'completed')
        self.before = stored()
        self.assert_rejected({'deadlines': [{**DL, 'dueDate': '2026-12-32'}]}, 'bad-deadline')


# ── 2. Bài tập ────────────────────────────────────────────────────────────────────────────────────────────────
class HomeworkTest(Base):
    def test_hop_le_va_bien(self):
        self.run_cases('homeworks', 'bad-homework', [
            ('bài tập đủ trường như form giao diện', lambda x: None, True),
            ('không cho nộp bài, chưa chọn định dạng', setv(allowSubmit=False, allowedExts=[]), True),
            ('không có file đề bài', setv(fileUrl='', fileName=''), True),
            ('file đề bài là link https', setv(fileUrl='https://example.com/de.pdf'), True),
            ('chỉ có các trường bắt buộc', drop('type', 'allowSubmit', 'allowedExts', 'description', 'fileUrl', 'fileName'), True),
            ('chưa chấm điểm (score null)', setv(score=None, status='pending'), True),
            ('điểm đúng 0', setv(score=0), True),
            ('điểm đúng 10', setv(score=10, status='completed'), True),
            ('mục chung không gắn môn', drop('subjectId'), True),
            ('nhận mọi định dạng nộp bài', setv(allowedExts=sorted({'jpg', 'jpeg', 'png', 'gif', 'webp', 'pdf', 'doc', 'docx', 'ppt', 'pptx',
                                                                    'xls', 'xlsx', 'txt', 'zip', 'rar', '7z'})), True),
        ], HW)

    def test_thieu_truong_bat_buoc(self):
        self.run_cases('homeworks', 'bad-homework', [
            ('thiếu tiêu đề', drop('title'), False),
            ('thiếu hạn nộp', drop('dueDate'), False),
            ('thiếu mã', drop('id'), False),
        ], HW)

    def test_sai_kieu(self):
        self.run_cases('homeworks', 'bad-homework', [
            ('cho phép nộp bài là chuỗi "true"', setv(allowSubmit='true'), False),
            ('định dạng nộp là chuỗi', setv(allowedExts='pdf'), False),
            ('điểm là chuỗi', setv(score='9'), False),
            ('hạn nộp là số', setv(dueDate=1), False),
        ], HW)

    def test_gia_tri_khong_hop_le(self):
        self.run_cases('homeworks', 'bad-homework', [
            ('định dạng nộp ngoài danh sách cho phép (.exe)', setv(allowedExts=['exe']), False),
            ('định dạng nộp trùng nhau', setv(allowedExts=['pdf', 'pdf']), False),
            ('cho nộp bài mà không chọn định dạng', setv(allowSubmit=True, allowedExts=[]), False),
            ('file đề bài javascript:', setv(fileUrl='javascript:alert(1)'), False),
            ('file đề bài thoát khỏi /uploads', setv(fileUrl='/uploads/../studytask.db'), False),
            ('loại bài tập lạ', setv(type='exam'), False),
            ('điểm 10.5', setv(score=10.5), False),
            ('điểm âm', setv(score=-1), False),
            ('hạn nộp 31/04', setv(dueDate='2026-04-31'), False),
            ('trường lạ', setv(owner='x'), False),
        ], HW)


# ── 3. Tài liệu ───────────────────────────────────────────────────────────────────────────────────────────────
class MaterialTest(Base):
    def test_hop_le_va_bien(self):
        self.run_cases('materials', 'bad-material', [
            ('tài liệu đủ trường như form giao diện', lambda x: None, True),
            ('chỉ có các trường bắt buộc (id, môn, tên)', drop('type', 'description', 'url', 'fileName', 'uploadedBy', 'uploadedAt'), True),
            ('đường dẫn ngoài https', setv(url='https://drive.example.com/file/abc'), True),
            ('chưa có đường dẫn', setv(url=''), True),
            ('dung lượng đúng 25 MB (giới hạn tải lên)', setv(size=MAX_UPLOAD), True),
            ('loại khác', setv(type='khac'), True),
            ('mục chung không gắn môn', drop('subjectId'), True),
        ], MAT)

    def test_thieu_truong_bat_buoc(self):
        self.run_cases('materials', 'bad-material', [
            ('thiếu tên tài liệu', drop('title'), False),
            ('tên tài liệu rỗng', setv(title=''), False),
            ('thiếu mã', drop('id'), False),
        ], MAT)

    def test_sai_kieu(self):
        self.run_cases('materials', 'bad-material', [
            ('dung lượng là chuỗi', setv(size='1024'), False),
            ('ngày đăng là số', setv(uploadedAt=20261201), False),
            ('đường dẫn là đối tượng', setv(url={'href': 'x'}), False),
            ('tên là null', setv(title=None), False),
        ], MAT)

    def test_gia_tri_khong_hop_le(self):
        self.run_cases('materials', 'bad-material', [
            ('loại tài liệu lạ', setv(type='video'), False),
            ('đường dẫn javascript:', setv(url='javascript:alert(document.cookie)'), False),
            ('đường dẫn data:', setv(url='data:text/html,<script>alert(1)</script>'), False),
            ('dung lượng âm', setv(size=-1), False),
            ('dung lượng vượt 25 MB', setv(size=MAX_UPLOAD + 1), False),
            ('ngày đăng tháng 13', setv(uploadedAt='2026-13-01'), False),
            ('người đăng 101 ký tự', setv(uploadedBy='A' * 101), False),
            ('môn học không tồn tại', setv(subjectId=3), False),
        ], MAT)


# ── 4. Lịch học ───────────────────────────────────────────────────────────────────────────────────────────────
class ScheduleTest(Base):
    def test_hop_le_va_bien(self):
        self.run_cases('schedule', 'bad-schedule', [
            ('tiết học đủ trường như form giao diện', lambda x: None, True),
            ('tiết 13–16 buổi tối, Chủ nhật (biên)', setv(day=8, tietStart=13, tietEnd=16, start='18:00', end='21:00', format='online',
                                                        link='https://meet.example.com/abc'), True),
            ('Thứ Hai, một tiết', setv(day=2, tietStart=7, tietEnd=7, start='12:45', end='13:30'), True),
            ('giờ cũ không theo bảng tiết (không có tietStart/tietEnd)', lambda x: [x.pop('tietStart'), x.pop('tietEnd'),
                                                                                    x.update(start='07:00', end='09:30')], True),
            ('ngày bắt đầu/kết thúc để trống (lặp mọi tuần)', setv(startDate='', endDate=''), True),
            ('học đúng một ngày', setv(startDate='2026-12-01', endDate='2026-12-01'), True),
            ('có lớp, khóa, năm học, học kỳ như dữ liệu nạp', setv(classId='24TX01', className='24TX01', khoa='2024-2028', namHoc='2026-2027', ky=1), True),
            ('chỉ có các trường bắt buộc', drop('tietStart', 'tietEnd', 'room', 'teacher', 'format', 'description', 'link', 'classId',
                                                'className', 'startDate', 'endDate'), True),
        ], SCH)

    def test_thieu_truong_bat_buoc(self):
        self.run_cases('schedule', 'bad-schedule', [
            ('thiếu thứ', drop('day'), False),
            ('thiếu giờ bắt đầu', drop('start'), False),
            ('thiếu giờ kết thúc', drop('end'), False),
            ('thiếu mã', drop('id'), False),
        ], SCH)

    def test_sai_kieu(self):
        self.run_cases('schedule', 'bad-schedule', [
            ('thứ là chuỗi "2"', setv(day='2'), False),
            ('tiết bắt đầu là chuỗi', setv(tietStart='1'), False),
            ('giờ bắt đầu là số', setv(start=730), False),
            ('học kỳ là chuỗi', setv(ky='1'), False),
        ], SCH)

    def test_gia_tri_khong_hop_le(self):
        self.run_cases('schedule', 'bad-schedule', [
            ('thứ 1 (ngoài 2–8)', setv(day=1), False),
            ('thứ 9', setv(day=9), False),
            ('giờ 25:00', lambda x: [x.pop('tietStart'), x.pop('tietEnd'), x.update(start='25:00', end='26:00')], False),
            ('giờ kết thúc trước giờ bắt đầu', lambda x: [x.pop('tietStart'), x.pop('tietEnd'), x.update(start='09:45', end='07:30')], False),
            ('khối tiết bắc qua hai buổi (tiết 5–8)', setv(tietStart=5, tietEnd=8, start='10:45', end='14:15'), False),
            ('tiết bắt đầu sau tiết kết thúc', setv(tietStart=3, tietEnd=1), False),
            ('giờ không khớp bảng tiết', setv(start='07:00'), False),
            ('chỉ có tiết bắt đầu', drop('tietEnd'), False),
            ('tiết 17', setv(tietStart=16, tietEnd=17), False),
            ('ngày kết thúc trước ngày bắt đầu', setv(startDate='2026-12-20', endDate='2026-09-07'), False),
            ('hình thức lạ', setv(format='zoom'), False),
            ('link học javascript:', setv(link='javascript:alert(1)'), False),
            ('học kỳ 3', setv(ky=3), False),
            ('năm học sai định dạng', setv(namHoc='2026'), False),
        ], SCH)


# ── 5. Điểm nhập tay ──────────────────────────────────────────────────────────────────────────────────────────
class GradeTest(Base):
    def grade_cases(self, cases):
        """cases: [(tên ca, ô điểm | (uid, mã môn, ô điểm), True/False)]. Ghi bằng merge như GradeBook (saveSharedKey)."""
        for name, payload, accept in cases:
            with self.subTest(name):
                self.setUp()
                uid, sid, cell = payload if isinstance(payload, tuple) else (S['sv'], '2', payload)
                if accept:
                    st, js = self.put({'grades': {uid: {sid: cell}}})
                    self.assertEqual(st, 200, js)
                    self.assertEqual(stored()['grades'][uid][sid], cell)
                else:
                    self.assert_rejected({'grades': {uid: {sid: cell}}}, 'bad-grades')

    def test_hop_le_va_bien(self):
        self.grade_cases([
            ('ô điểm đủ thành phần như GradeBook', copy.deepcopy(CELL), True),
            ('điểm 0 và 10 (biên)', {'att': 0, 'gk': 10, 'ck': 0, 'th': 10, 'hw': {'201': 0}, 'quiz': {'5': 10}}, True),
            ('điểm lẻ một chữ số thập phân', {'gk': 6.7, 'ck': 8.25}, True),
            ('điểm danh theo tỉ lệ (số buổi có mặt 0)', {'attData': {'present': 0}}, True),
            ('điểm danh trừ điểm (vắng, đi muộn)', {'attData': {'unexcused': 2, 'excused': 1, 'late': 3}}, True),
            ('ô điểm trống (đã xóa hết điểm)', {}, True),
        ])

    def test_thieu_truong_bat_buoc(self):
        self.grade_cases([
            ('thiếu mã môn (khóa rỗng)', (S['sv'], '', {'gk': 8}), False),
            ('thiếu mã sinh viên (khóa rỗng)', ('', '1', {'gk': 8}), False),
            ('thiếu mã bài tập trong điểm bài tập', {'hw': {'': 9}}, False),
        ])

    def test_sai_kieu(self):
        self.grade_cases([
            ('điểm giữa kỳ là chuỗi "8"', {'gk': '8'}, False),
            ('điểm trắc nghiệm là chuỗi', {'quiz': {'5': '9'}}, False),
            ('điểm bài tập là danh sách', {'hw': [9]}, False),
            ('điểm danh là chuỗi', {'attData': 'x'}, False),
            ('ô điểm là danh sách', [8, 9], False),
            ('ô điểm là số', 8, False),
            ('điểm là true', {'ck': True}, False),
            ('điểm null (NaN từ giao diện)', {'ck': None}, False),
            ('số buổi có mặt là số lẻ 1.5', {'attData': {'present': 1.5}}, False),
        ])
        with self.subTest('điểm của sinh viên không phải bảng theo môn'):
            self.setUp()
            self.assert_rejected({'grades': {S['sv']: 8}}, 'bad-grades')
        with self.subTest('grades không phải bảng'):
            self.setUp()
            self.assert_rejected({'grades': [1, 2]}, 'bad-grades', status=400)

    def test_gia_tri_khong_hop_le(self):
        self.grade_cases([
            ('điểm cuối kỳ 10.5', {'ck': 10.5}, False),
            ('điểm chuyên cần âm', {'att': -1}, False),
            ('điểm bài tập 11', {'hw': {'201': 11}}, False),
            ('điểm danh 12', {'attData': {'score': 12}}, False),
            ('số buổi vắng âm', {'attData': {'unexcused': -1}}, False),
            ('thành phần điểm lạ', {'bonus': 2}, False),
            ('trường lạ trong điểm danh', {'attData': {'sessions': 15}}, False),
            ('môn không tồn tại', (S['sv'], '99', {'gk': 8}), False),
            ('uid là giáo viên', (S['gv01_uid'], '1', {'gk': 8}), False),
            ('uid không tồn tại', ('khong-co-uid', '1', {'gk': 8}), False),
        ])
        with self.subTest('điểm NaN'):
            self.setUp()
            body = '{"data": {"grades": {"%s": {"1": {"gk": NaN}}}}}' % S['sv']
            c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=30)
            c.request('PUT', '/api/doc/sharedData/global', body, {'Content-Type': 'application/json', 'Cookie': S['ad']})
            r = c.getresponse(); js = json.loads(r.read().decode()); c.close()
            self.assertEqual((r.status, js['error']['code']), (400, 'bad-grades'))
            self.assertEqual(stored(), self.before)

    def test_sua_diem_co_san(self):
        cell = {**CELL, 'ck': 9.5}
        st, js = self.put({'grades': {S['sv']: {'1': cell}}})
        self.assertEqual(st, 200, js)
        self.assertEqual(stored()['grades'][S['sv']]['1']['ck'], 9.5)


# ── Dữ liệu cũ, tuyến append và quyền ─────────────────────────────────────────────────────────────────────────
class LegacyAppendPermissionTest(Base):
    def test_muc_cu_khong_doi_van_ghi_lai_duoc(self):
        legacy = {**base(), 'deadlines': [{'id': 1, 'subjectId': 1}], 'schedule': [{'id': 2, 'subjectId': 1}],
                  'grades': {'uid-cu': {'7': {'gk': 'tám'}}}}
        write_raw(legacy)
        self.before = stored()
        st, js = self.put({'deadlines': legacy['deadlines'] + [dict(DL)], 'schedule': legacy['schedule'],
                           'grades': {S['sv']: {'1': {'gk': 6}}}})
        self.assertEqual(st, 200, js)
        after = stored()
        self.assertEqual(after['deadlines'], legacy['deadlines'] + [DL], 'mục cũ phải còn nguyên')
        self.assertEqual(after['grades']['uid-cu'], {'7': {'gk': 'tám'}})
        self.before = after
        with self.subTest('sửa mục cũ mà vẫn thiếu trường thì bị chặn'):
            self.assert_rejected({'deadlines': [{'id': 1, 'subjectId': 1, 'status': 'completed'}, dict(DL)]}, 'bad-deadline')

    def test_ghi_lai_nguyen_ven_nhu_giao_dien(self):
        st, js = self.put(self.before, merge=False)
        self.assertEqual(st, 200, js)
        self.assertEqual(stored(), self.before)

    def test_append(self):
        bad = {**DL, 'id': 777, 'dueDate': 'mai'}
        st, js, _ = req('POST', '/api/doc/sharedData/global/append', {'field': 'deadlines', 'value': bad}, S['ad'])
        self.assertEqual((st, js.get('error', {}).get('code')), (400, 'bad-deadline'), js)
        self.assertEqual(stored(), self.before)
        good = {**DL, 'id': 778}
        st, js, _ = req('POST', '/api/doc/sharedData/global/append', {'field': 'deadlines', 'value': good}, S['ad'])
        self.assertEqual(st, 200, js)
        self.assertIn(good, stored()['deadlines'])

    def test_sinh_vien_van_bi_tu_choi_403(self):
        for name, data in (('deadline hợp lệ', {'deadlines': [dict(DL), {**DL, 'id': 5}]}),
                           ('deadline sai', {'deadlines': [{'id': 5}]}),
                           ('tự sửa điểm của mình', {'grades': {S['sv']: {'1': {'ck': 10}}}})):
            with self.subTest(name):
                self.assert_rejected(data, 'permission-denied', who='sv01', status=403)

    def test_phong_tai_chinh_van_bi_tu_choi_403(self):
        self.assert_rejected({'materials': [dict(MAT), {**MAT, 'id': 6}]}, 'permission-denied', who='tc01', status=403)
        self.assert_rejected({'grades': {S['sv']: {'1': {'ck': 2}}}}, 'permission-denied', who='tc01', status=403)

    def test_giao_vien(self):
        with self.subTest('môn mình dạy, dữ liệu hợp lệ: 200'):
            self.assert_saved('homeworks', {**HW, 'id': 205}, who='gv01')
        with self.subTest('môn mình dạy, dữ liệu sai: 400'):
            self.setUp()
            self.assert_item_rejected('homeworks', {**HW, 'id': 206, 'dueDate': ''}, 'bad-homework', who='gv01')
        with self.subTest('môn không dạy, dữ liệu hợp lệ: vẫn 403 như trước'):
            self.setUp()
            self.assert_item_rejected('homeworks', {**HW, 'id': 207, 'subjectId': 2}, 'permission-denied', who='gv01', status=403)
        with self.subTest('giáo viên nhập điểm hợp lệ: 200'):
            self.setUp()
            st, js = self.put({'grades': {S['sv']: {'1': {'gk': 5}}}}, who='gv01')
            self.assertEqual(st, 200, js)
            self.assertEqual(stored()['grades'][S['sv']]['1']['gk'], 5)

    def test_phong_dao_tao(self):
        self.assert_saved('schedule', {**SCH, 'id': 450}, who='tr01')
        self.before = stored()
        self.assert_item_rejected('schedule', {**SCH, 'id': 451, 'day': 0}, 'bad-schedule', who='tr01')


if __name__ == '__main__':
    unittest.main(verbosity=2)
