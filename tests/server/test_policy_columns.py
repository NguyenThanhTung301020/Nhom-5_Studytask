#!/usr/bin/env python3
"""Việc 2 tuần 12: máy chủ kiểm tra hai quy tắc quy chế điểm phụ thuộc cột tính điểm của giáo viên (gradingColumns):
mỗi bài tập chiếm 2–10% điểm môn; đánh giá trực tuyến không quá 50%. Trước đây chỉ giao diện kiểm tra (biên bản sửa lỗi 23, mục giới hạn).
API tạm cổng 8852, dữ liệu tạm, không đụng dữ liệu thật."""
import http.client, json, os, shutil, subprocess, sys, tempfile, time

PORT = 8852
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


try:
    for _ in range(75):
        try:
            if req('GET', '/api/auth/me')[0] == 200:
                break
        except OSError:
            pass
        time.sleep(0.2)
    AD = login('ad01')
    for u, role, subs in (('gv1', 'teacher', [1, 2, 3]), ('dt1', 'training', [])):
        req('POST', '/api/admin/users', {'username': u, 'password': PW, 'profile': {'name': u.upper(), 'role': role, 'subjectIds': subs}}, AD)
    GV, DT = login('gv1'), login('dt1')

    # Môn 1: 10 bài tập thường + 4 đề trắc nghiệm (trực tuyến). Môn 2: 3 bài tập. Môn 3: không có cột nào.
    hws = [{'id': 100 + i, 'subjectId': 1, 'title': f'BT{i}', 'dueDate': '2099-12-31'} for i in range(10)] + \
          [{'id': 200 + i, 'subjectId': 2, 'title': f'BT{i}', 'dueDate': '2099-12-31'} for i in range(3)]
    def quiz(qid, status):
        return {'id': qid, 'subjectId': 1, 'title': f'TN{qid}', 'description': '', 'dueDate': '2099-12-31', 'status': status,
                'createdAt': '2026-12-01T00:00:00Z', 'questions': [
                    {'id': 1, 'text': 'Câu 1', 'type': 'single', 'answers': [{'id': a, 'text': a.upper(), 'correct': a == 'b'} for a in 'abcd']}]}
    subjects = [{'id': i, 'code': f'M{i}', 'name': f'Môn {i}', 'credits': 3} for i in (1, 2, 3)]
    # Đề mới phải tạo ở trạng thái nháp rồi mới mở (guard_quizzes): ghi hai lần. Đề 399 giữ nháp.
    for opened in (False, True):
        qs = [quiz(300 + i, 'active' if opened else 'draft') for i in range(4)] + [quiz(399, 'draft')]
        st = req('PUT', '/api/doc/sharedData/global', {'data': {'subjects': subjects, 'homeworks': hws, 'quizzes': qs}}, AD)[0]
    check('admin tạo dữ liệu mẫu', st == 200, st)

    def pol(sid, w, **kw):
        body = dict({'preset': 'L1', 'auto': False, 'weights': w, 'dropLowest': 0, 'ckOnline': False}, **kw)
        return req('PUT', f'/api/doc/gradingPolicies/{sid}', {'data': body, 'merge': False}, DT)

    def cols(sid, counted):
        return req('PUT', f'/api/doc/gradingColumns/{sid}', {'data': {'counted': counted}, 'merge': False}, GV)

    def code(j):
        return (j.get('error') or {}).get('code') if isinstance(j, dict) else None

    def get(col, sid):
        return req('GET', f'/api/doc/{col}/{sid}', cookie=AD)[1].get('data')

    W = {'cc': 10, 'bt': 30, 'gk': 10, 'ck': 50}
    hw1 = {f'hw:{100 + i}': 1 for i in range(10)}

    # ── Quy chế (Phòng Đào tạo ghi gradingPolicies) ──
    check('quy chế đúng, 10 cột × 3% → 200', cols(1, hw1)[0] == 200 and pol(1, W)[0] == 200)
    st, j, _ = pol(1, W, dropLowest=7)
    check('bỏ 7 bài: còn 3 bài, mỗi bài 10% → 200', st == 200, j)
    st, j, _ = pol(1, W, dropLowest=8)
    check('bỏ 8 bài: mỗi bài 15% (> 10%) → 400 bad-policy, quy chế cũ còn',
          st == 400 and code(j) == 'bad-policy' and get('gradingPolicies', 1)['dropLowest'] == 7, (st, j))
    st, j, _ = pol(2, {'cc': 10, 'bt': 35, 'gk': 10, 'ck': 45}, preset='L2')
    check('môn 2 (3 cột) bài tập 35%: mỗi bài 11,7% → 400', st == 400, (st, j))
    st, j, _ = pol(2, {'cc': 10, 'bt': 30, 'gk': 15, 'ck': 45}, preset='L2')
    check('môn 2 (3 cột) bài tập 30%: mỗi bài 10% (đúng biên) → 200', st == 200, (st, j))
    cols(1, {**hw1, **{f'q:{300 + i}': 1 for i in range(4)}})
    st, j, _ = pol(1, W, dropLowest=0, ckOnline=True)
    check('cuối kỳ thi trực tuyến 50% + đề trắc nghiệm → trực tuyến 58,6% → 400', st == 400 and 'trực tuyến' in str(j), (st, j))
    st, j, _ = pol(1, W, dropLowest=0, ckOnline=False)
    check('cuối kỳ không trực tuyến → trực tuyến 8,6% → 200', st == 200, (st, j))
    st, j, _ = pol(3, W)
    check('môn chưa có cột nào: không xét hai quy tắc → 200', st == 200, (st, j))
    st, j, _ = pol(1, {'cc': 10, 'bt': 30, 'gk': 10, 'ck': 50}, auto=True, dropLowest='auto')
    check('quy chế tự động (auto) theo số cột → 200', st == 200, (st, j))

    # ── Cột tính điểm (giáo viên ghi gradingColumns) ──
    pol(1, W, dropLowest=0)
    st, j, _ = cols(1, {'hw:100': 1, 'hw:101': 1})
    check('giáo viên chỉ chọn 2 cột: mỗi bài 15% → 400 bad-columns, cột cũ còn',
          st == 400 and code(j) == 'bad-columns' and len(get('gradingColumns', 1)['counted']) == 14, (st, j))
    st, j, _ = cols(1, {f'hw:{100 + i}': 1 for i in range(3)})
    check('chọn 3 cột: mỗi bài 10% → 200', st == 200, (st, j))
    st, j, _ = cols(1, {**{f'hw:{100 + i}': 1 for i in range(3)}, 'q:399': 1, 'hw:999': 1})
    check('đề nháp, bài đã xóa không tính là cột → vẫn 3 cột → 200', st == 200, (st, j))
    st, j, _ = cols(1, {'hw:100': 1, 'hw:101': 1, 'hw:102': 1, 'q:300': 1, 'q:301': 1})
    check('chọn 5 cột (2 trực tuyến) vẫn đúng → 200', st == 200, (st, j))
    pol(2, {'cc': 10, 'bt': 30, 'gk': 15, 'ck': 45}, preset='L2', ckOnline=True)
    st, j, _ = cols(2, {f'hw:{200 + i}': 1 for i in range(3)})
    check('môn 2: 3 bài tập không trực tuyến, cuối kỳ trực tuyến 45% → 200', st == 200, (st, j))
    st, j, _ = cols(3, {})
    check('môn chưa có quy chế, chưa có cột → 200', st == 200, (st, j))
    st, j, _ = req('PUT', '/api/doc/gradingColumns/1', {'data': {'counted': ['hw:100']}, 'merge': False}, GV)
    check('counted không phải bảng → 400', st == 400, (st, j))
    st, j, _ = req('PUT', '/api/doc/gradingColumns/2', {'data': {'counted': {}}, 'merge': False}, DT)
    check('Phòng Đào tạo ghi cột vẫn bị 403 (quyền), không phải 400', st == 403, st)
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
