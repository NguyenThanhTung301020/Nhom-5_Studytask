#!/usr/bin/env python3
"""Việc 1 tuần 12: giáo viên chỉ ghi được điểm nhập tay (sharedData/global.grades) của môn mình được phân công,
và nếu đã phân theo lớp thì chỉ ở lớp học phần mình dạy. Ô điểm của môn/lớp khác phải giữ nguyên: không sửa, không thêm, không xóa.
Admin, Phòng Đào tạo không bị giới hạn; giáo viên hồ sơ cũ chưa có subjectIds giữ như trước (dạy mọi môn).
Chạy trên API tạm (cổng 8851, dữ liệu tạm): python3 tests/server/test_teacher_grades.py"""
import http.client, json, os, shutil, subprocess, sys, tempfile, time

PORT = 8851
DATA = tempfile.mkdtemp()
ENV = dict(os.environ, STUDYTASK_DATA=DATA, STUDYTASK_PORT=str(PORT), PYTHONIOENCODING='utf-8')
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
PW = 'pass123456'
subprocess.run([sys.executable, API, 'create-user', 'ad01', PW, 'admin', 'AD01'], env=ENV, check=True, capture_output=True)
LOG = open(os.path.join(DATA, 'srv.log'), 'w')
srv = subprocess.Popen([sys.executable, API, 'serve'], env=ENV, stderr=LOG, stdout=LOG)
fails = []


def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + ((' | ' + str(extra)) if (extra and not cond) else ''))
    if not cond:
        fails.append(name)


def req(method, path, body=None, cookie=''):
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=30)
    h = {'Cookie': cookie, 'Origin': f'http://127.0.0.1:{PORT}'}
    data = None
    if body is not None:
        data = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    c.request(method, path, body=data, headers=h)
    r = c.getresponse()
    sc = r.getheader('Set-Cookie') or ''
    txt = r.read().decode()
    try:
        j = json.loads(txt)
    except ValueError:
        j = txt
    return r.status, j, (sc.split(';')[0] if 'st_session=' in sc else '')


def login(user):
    return req('POST', '/api/auth/login', {'username': user, 'password': PW})[2]


SUBJECTS = [{'id': 1, 'code': 'M1', 'name': 'Môn 1', 'credits': 3}, {'id': 2, 'code': 'M2', 'name': 'Môn 2', 'credits': 3}]

try:
    for _ in range(75):                      # chờ API trả lời
        try:
            if req('GET', '/api/auth/me')[0] == 200:
                break
        except OSError:
            pass
        time.sleep(0.2)
    AD = login('ad01')

    # ── Tài khoản: gv1 dạy môn 1 (mọi lớp); gv2 dạy môn 1 chỉ ở lớp A; gvcu hồ sơ cũ chưa có subjectIds ──
    uid = {}
    for u, role, subs in (('gv1', 'teacher', [1]), ('gv2', 'teacher', [1]), ('gvcu', 'teacher', []), ('dt1', 'training', []),
                          ('sv1', 'student', [1, 2]), ('sv2', 'student', [1, 2])):
        st, j, _ = req('POST', '/api/admin/users', {'username': u, 'password': PW,
                                                    'profile': {'name': u.upper(), 'role': role, 'subjectIds': subs}}, AD)
        uid[u] = j['uid']
    # API tạo tài khoản không nhận classId/sections và luôn thêm subjectIds: gán sau bằng /api/doc/user
    for u, extra in (('gv2', {'sections': [{'classId': 'A', 'subjectId': 1}]}), ('sv1', {'classId': 'A'}), ('sv2', {'classId': 'B'})):
        req('PUT', f'/api/doc/user/{uid[u]}', {'data': extra, 'merge': True}, AD)
    req('PUT', f'/api/doc/user/{uid["gvcu"]}', {'data': {'name': 'GVCU', 'role': 'teacher', 'username': 'gvcu'}, 'merge': False}, AD)
    CK = {u: login(u) for u in ('gv1', 'gv2', 'gvcu', 'dt1')}
    S1, S2 = uid['sv1'], uid['sv2']
    BASE = {S1: {'1': {'gk': 5}, '2': {'gk': 6}}, S2: {'1': {'gk': 7}, '2': {'gk': 8}}}

    def reset():
        st = req('PUT', '/api/doc/sharedData/global', {'data': {'subjects': SUBJECTS, 'grades': BASE}, 'merge': False}, AD)[0]
        assert st == 200, f'không tạo được dữ liệu mẫu ({st})'

    def grades():
        return req('GET', '/api/doc/sharedData/global', cookie=AD)[1]['data'].get('grades', {})

    def loaded(who):
        """Bảng điểm giáo viên tải về (bản sao để sửa), như Sổ điểm."""
        return json.loads(json.dumps(req('GET', '/api/doc/sharedData/global', cookie=CK[who])[1]['data']['grades']))

    def save(who, g):
        """Ghi như Sổ điểm (components/GradeBook.js → saveSharedKey): merge, gửi cả bảng grades."""
        return req('PUT', '/api/doc/sharedData/global', {'data': {'grades': g}, 'merge': True}, CK[who])[0]

    def replace(who, g):
        """Ghi đè cả tài liệu (merge=false), giữ nguyên các khóa khác: cách duy nhất để xóa một ô điểm."""
        doc = req('GET', '/api/doc/sharedData/global', cookie=AD)[1]['data']
        doc['grades'] = g
        return req('PUT', '/api/doc/sharedData/global', {'data': doc, 'merge': False}, CK[who])[0]

    # ── 1. Giáo viên theo môn ──
    reset(); g = loaded('gv1'); g[S1]['1'] = {'gk': 9}
    check('gv1 sửa điểm môn mình dạy (ghi cả bảng như Sổ điểm) → 200', save('gv1', g) == 200 and grades()[S1]['1'] == {'gk': 9}, grades())
    reset()
    check('gv1 tải về rồi ghi lại nguyên văn → 200, không đổi gì', save('gv1', loaded('gv1')) == 200 and grades() == BASE, grades())
    reset(); g = loaded('gv1'); g[S1]['2'] = {'gk': 1}
    check('gv1 sửa điểm môn không dạy (ghi cả bảng) → 403, điểm giữ nguyên', save('gv1', g) == 403 and grades() == BASE, grades())
    reset()
    check('gv1 sửa một ô môn không dạy → 403', save('gv1', {S1: {'2': {'gk': 1}}}) == 403 and grades() == BASE, grades())
    reset()
    check('gv1 thêm ô môn không dạy cho sinh viên chưa có điểm → 403',
          replace('gv1', {S1: BASE[S1], S2: {'1': {'gk': 7}}}) == 403 and grades() == BASE, grades())
    reset(); g = loaded('gv1'); del g[S2]['2']
    check('gv1 xóa ô môn không dạy → 403, ô còn nguyên', replace('gv1', g) == 403 and grades() == BASE, grades())
    reset(); g = loaded('gv1'); del g[S2]
    check('gv1 bỏ hẳn một sinh viên còn ô môn không dạy → 403', replace('gv1', g) == 403 and grades() == BASE, grades())
    reset(); g = loaded('gv1'); del g[S1]['1']
    check('gv1 xóa ô môn mình dạy → 200', replace('gv1', g) == 200 and '1' not in grades()[S1] and grades()[S1]['2'] == {'gk': 6}, grades())
    reset(); doc = req('GET', '/api/doc/sharedData/global', cookie=AD)[1]['data']; doc.pop('grades')
    st = req('PUT', '/api/doc/sharedData/global', {'data': doc, 'merge': False}, CK['gv1'])[0]
    check('gv1 ghi đè cả tài liệu không kèm grades (xóa sạch điểm) → bị chặn', st == 403 and grades() == BASE, (st, grades()))

    # ── 2. Giáo viên phân theo lớp học phần ──
    reset()
    check('gv2 (môn 1, lớp A) sửa điểm môn 1 sinh viên lớp A → 200', save('gv2', {S1: {'1': {'gk': 4}}}) == 200 and grades()[S1]['1'] == {'gk': 4}, grades())
    reset()
    check('gv2 sửa điểm môn 1 sinh viên lớp B (cùng môn, lớp khác) → 403', save('gv2', {S2: {'1': {'gk': 4}}}) == 403 and grades() == BASE, grades())

    # ── 3. Không làm hỏng các vai trò khác ──
    reset()
    check('giáo viên hồ sơ cũ chưa có subjectIds vẫn sửa được (như trước) → 200', save('gvcu', {S2: {'2': {'gk': 3}}}) == 200, grades())
    reset()
    check('Phòng Đào tạo sửa mọi ô → 200', save('dt1', {S1: {'2': {'gk': 2}}, S2: {'1': {'gk': 2}}}) == 200, grades())
    reset()
    check('Admin sửa mọi ô → 200', req('PUT', '/api/doc/sharedData/global', {'data': {'grades': {S2: {'2': {'gk': 1}}}}, 'merge': True}, AD)[0] == 200)

    # ── 4. Kiểm tra cấu trúc (việc 1 tuần 11) vẫn chạy sau kiểm tra quyền ──
    reset()
    check('gv1 ghi ô sai kiểu ở môn mình dạy → 400', save('gv1', {S1: {'1': {'gk': 99}}}) == 400 and grades() == BASE, grades())
    reset()
    st = req('PUT', '/api/doc/sharedData/global', {'data': {'grades': [1, 2]}, 'merge': True}, CK['gv1'])[0]
    check('gv1 ghi grades không phải bảng → bị chặn, không lỗi 500', st in (400, 403) and grades() == BASE, (st, grades()))
finally:
    srv.terminate()
    try:
        srv.wait(5)
    except Exception:
        srv.kill()
    LOG.close()
    shutil.rmtree(DATA, ignore_errors=True)

print(f'\n{len(fails)} ca không đạt' if fails else '\nTất cả đạt')
sys.exit(1 if fails else 0)
