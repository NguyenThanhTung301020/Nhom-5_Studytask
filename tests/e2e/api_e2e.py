#!/usr/bin/env python3
"""API tạm cho kiểm thử đầu cuối (việc 1 tuần 10): cổng 8787, dữ liệu tạm, xóa khi dừng."""
import http.client, json, os, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
API = os.path.join(HERE, '..', '..', 'server', 'studytask_api.py')
D = tempfile.mkdtemp(prefix='st-e2e-')
ENV = dict(os.environ, STUDYTASK_DATA=D, STUDYTASK_PORT='8787', PYTHONIOENCODING='utf-8')
subprocess.run([sys.executable, API, 'create-user', 'ad01', 'adminpass1', 'admin', 'Admin E2E'], env=ENV, check=True, capture_output=True)
srv = subprocess.Popen([sys.executable, API, 'serve'], env=ENV)


def req(m, p, b=None, ck=''):
    c = http.client.HTTPConnection('127.0.0.1', 8787, timeout=5)
    c.request(m, p, json.dumps(b) if b is not None else None, {'Content-Type': 'application/json', 'Cookie': ck})
    r = c.getresponse(); sc = r.getheader('Set-Cookie') or ''; r.read()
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
    for u, role in (('gv01', 'teacher'), ('sv01', 'student')):
        req('POST', '/api/admin/users', {'username': u, 'password': 'matkhau123',
            'profile': {'name': u.upper() + ' E2E', 'role': role, 'subjectIds': [1]}}, ad)
    req('PUT', '/api/doc/sharedData/global', {'data': {
        'subjects': [{'id': 1, 'code': 'E2E01', 'name': 'Toán E2E'}],
        'homeworks': [{'id': 7, 'subjectId': 1, 'title': 'Bài tập E2E', 'dueDate': '2099-12-31',
                       'allowSubmit': True, 'allowedExts': ['pdf']}]}}, ad)
    gv = login('gv01', 'matkhau123')
    q = {'id': 1, 'subjectId': 1, 'title': 'Đề E2E', 'description': '', 'dueDate': '2099-12-31',
         'createdAt': '2026-12-07T00:00:00Z', 'questions': [
             {'id': 1, 'text': 'Câu 1', 'type': 'single',
              'answers': [{'id': a, 'text': a.upper(), 'correct': a == 'b'} for a in 'abcd']}]}
    req('PUT', '/api/doc/sharedData/global', {'data': {'quizzes': [{**q, 'status': 'draft'}]}}, gv)
    req('PUT', '/api/doc/sharedData/global', {'data': {'quizzes': [{**q, 'status': 'active'}]}}, gv)
    print('E2E: du lieu mau san sang', flush=True)
    srv.wait()
finally:
    srv.terminate(); shutil.rmtree(D, ignore_errors=True)