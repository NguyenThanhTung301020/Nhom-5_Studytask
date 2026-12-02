#!/usr/bin/env python3
"""Kiểm thử link minh chứng của phiếu xét tốt nghiệp: máy chủ chỉ nhận http(s).
Chạy trên API tạm (cổng 8797, dữ liệu tạm): python3 tests/server/test_graduation.py"""
import http.client, json, os, shutil, subprocess, sys, tempfile, time

DATA = tempfile.mkdtemp()
ENV = dict(os.environ, STUDYTASK_DATA=DATA, STUDYTASK_PORT='8797')
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
PW = 'pass123456'
for name, role in (('sv01', 'student'), ('sv02', 'student'), ('tr01', 'training')):
    subprocess.run([sys.executable, API, 'create-user', name, PW, role, name.upper()], env=ENV, check=True, capture_output=True)
LOG = open(os.path.join(DATA, 'srv.log'), 'w')
srv = subprocess.Popen([sys.executable, API, 'serve'], env=ENV, stderr=LOG, stdout=LOG)
time.sleep(1.5)
fails = []


def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + ((' | ' + str(extra)) if (extra and not cond) else ''))
    if not cond:
        fails.append(name)


class C:
    def __init__(self, user):
        self.cookie = ''
        _, j = self.req('POST', '/api/auth/login', {'username': user, 'password': PW})
        self.uid = j['user']['uid']

    def req(self, method, path, body=None):
        c = http.client.HTTPConnection('127.0.0.1', 8797, timeout=30)
        h = {'Cookie': self.cookie, 'Origin': 'http://127.0.0.1:8797'}
        data = None
        if body is not None:
            data = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
        c.request(method, path, body=data, headers=h)
        r = c.getresponse()
        sc = r.getheader('Set-Cookie')
        if sc and 'st_session=' in sc:
            self.cookie = sc.split(';')[0]
        txt = r.read().decode()
        try:
            return r.status, json.loads(txt)
        except ValueError:
            return r.status, txt

    def put(self, uid, data):
        return self.req('PUT', f'/api/doc/graduationApps/{uid}', {'data': data, 'merge': True})[0]


try:
    sv, sv2, tr = C('sv01'), C('sv02'), C('tr01')

    for bad in ('javascript:alert(1)', 'JaVaScRiPt:alert(1)', '  javascript:alert(1)', 'data:text/html,x', 'x.vn/a', 'https://x.vn/a b', 123):
        check(f'Tạo phiếu với evidence {bad!r}: bị từ chối', sv.put(sv.uid, {'status': 'submitted', 'evidence': bad}) == 403)

    check('Tạo phiếu không có link: được', sv2.put(sv2.uid, {'status': 'submitted'}) == 200)
    check('Sửa phiếu với link https: được', sv2.put(sv2.uid, {'status': 'submitted', 'evidence': 'https://x.vn/a.pdf'}) == 200)
    check('Sửa phiếu với link http: được', sv2.put(sv2.uid, {'status': 'submitted', 'evidence': 'http://x.vn/a.pdf'}) == 200)
    check('Sửa phiếu đang có sang javascript: bị từ chối', sv2.put(sv2.uid, {'status': 'submitted', 'evidence': 'javascript:alert(1)'}) == 403)
    check('Xóa link khỏi phiếu: được', sv2.put(sv2.uid, {'status': 'submitted', 'evidence': ''}) == 200)

    # Phiếu cũ đã lưu link sai không được làm kẹt việc duyệt
    db = os.path.join(DATA, 'studytask.db')
    code = ('import sqlite3,sys,json;c=sqlite3.connect(sys.argv[1]);'
            "c.execute('INSERT OR REPLACE INTO docs VALUES (?,?,?)',('graduationApps',sys.argv[2],"
            "json.dumps({'status':'submitted','evidence':'javascript:alert(1)'})));c.commit()")
    subprocess.run([sys.executable, '-c', code, db, sv.uid], check=True)
    check('Đào tạo vẫn duyệt được phiếu cũ có link sai', tr.put(sv.uid, {'status': 'needsFix', 'review': 'Sửa link'}) == 200)
    check('Sinh viên nộp lại mà giữ link sai: bị từ chối', sv.put(sv.uid, {'status': 'submitted'}) == 403)
    check('Sinh viên sửa link rồi nộp lại: được', sv.put(sv.uid, {'status': 'submitted', 'evidence': 'https://x.vn/moi.pdf'}) == 200)

    # R5 (review PR9 lần 2, ca E15): Đào tạo/Admin trước đây ghi được link javascript: vào phiếu của sinh viên
    for bad in ('javascript:alert(1)', 'JaVaScRiPt:alert(1)', 'data:text/html,x', '//x.vn/a', 123):
        check(f'Đào tạo đổi evidence thành {bad!r}: bị từ chối', tr.put(sv.uid, {'evidence': bad}) == 403)
    check('…và link trên phiếu vẫn là link cũ', tr.req('GET', f'/api/doc/graduationApps/{sv.uid}')[1]['data'].get('evidence') == 'https://x.vn/moi.pdf')
    check('Đào tạo sửa link sang https khác: được', tr.put(sv.uid, {'evidence': 'https://x.vn/khac.pdf'}) == 200)
    check('Đào tạo xóa link: được', tr.put(sv.uid, {'evidence': ''}) == 200)
    check('Đào tạo duyệt mà không đổi link: được', tr.put(sv.uid, {'status': 'approved', 'review': 'ok'}) == 200)

    # ── Xét tốt nghiệp: minh chứng theo chuẩn đầu ra, lịch sử, môn công nhận; quyền đọc/ghi ──
    ev = lambda **k: {'status': 'submitted', **k}
    for bad in ({'english': 'javascript:alert(1)'}, {'english': 'https://x.vn/a b'}, {'khac': 'https://x.vn/a'}, {'it': 5}, 'https://x.vn', ['https://x.vn']):
        check(f'SV nộp certEvidence {bad!r}: bị từ chối', sv2.put(sv2.uid, ev(certEvidence=bad)) == 403)
    check('SV nộp certEvidence hợp lệ: được', sv2.put(sv2.uid, ev(certEvidence={'english': 'https://x.vn/toeic.pdf', 'it': 'http://x.vn/it.pdf'})) == 200)
    check('SV tự ghi history: bị từ chối', sv2.put(sv2.uid, ev(history=[{'at': '2027-01-01T00:00:00Z', 'by': 'x', 'changes': ['a']}])) == 403)
    check('SV tự ghi waived: bị từ chối', sv2.put(sv2.uid, ev(waived=[{'code': 'MATH1'}])) == 403)
    check('SV tự ghi review: bị từ chối', sv2.put(sv2.uid, ev(review='Đạt rồi')) == 403)

    hist = [{'at': '2027-01-01T00:00:00Z', 'by': 'Phòng Đào tạo', 'changes': ['Trạng thái: a → b']}]
    check('Đào tạo ghi history + waived hợp lệ: được', tr.put(sv2.uid, {'history': hist, 'waived': [{'code': 'MATH1', 'name': 'Toán 1', 'credits': 3}], 'review': 'cập nhật'}) == 200)
    d = tr.req('GET', f'/api/doc/graduationApps/{sv2.uid}')[1]['data']
    check('…phiếu lưu đủ history, waived, certEvidence', d.get('history') == hist and d['waived'][0]['code'] == 'MATH1' and d['certEvidence']['english'].startswith('https://'))
    check('SV nộp lại phiếu có history/waived do Đào tạo ghi: được (không đổi các trường đó)', sv2.put(sv2.uid, ev(certEvidence={'english': 'https://x.vn/toeic2.pdf'})) == 200)
    for bad in ({'english': 'javascript:alert(1)'}, {'zzz': 'https://x.vn'}):
        check(f'Đào tạo đổi certEvidence thành {bad!r}: bị từ chối', tr.put(sv2.uid, {'certEvidence': bad}) == 403)
    for bad in ([{'at': 1, 'by': 'x', 'changes': []}], [{'at': 'x', 'by': 'x', 'changes': [1]}], [{'at': 'x', 'extra': 1, 'changes': []}], 'x', [hist[0]] * 101):
        check(f'Đào tạo ghi history sai dạng ({str(bad)[:30]}…): bị từ chối', tr.put(sv2.uid, {'history': bad}) == 403)
    for bad in ([{'code': ''}], [{'code': 'A', 'credits': -1}], [{'code': 'A', 'credits': 'x'}], [{'name': 'x'}], 'x'):
        check(f'Đào tạo ghi waived sai dạng ({str(bad)[:30]}): bị từ chối', tr.put(sv2.uid, {'waived': bad}) == 403)

    check('SV đọc phiếu của mình: được', sv2.req('GET', f'/api/doc/graduationApps/{sv2.uid}')[0] == 200)
    check('SV đọc phiếu của người khác: bị từ chối', sv2.req('GET', f'/api/doc/graduationApps/{sv.uid}')[0] == 403)
    check('SV ghi phiếu của người khác: bị từ chối', sv2.put(sv.uid, {'status': 'submitted'}) == 403)
    lst = lambda c: [x.get('id') for x in (c.req('GET', '/api/doc/graduationApps')[1] or {}).get('docs', [])]
    check('SV liệt kê phiếu: chỉ thấy phiếu của mình', lst(sv2) == [sv2.uid], lst(sv2))
    check('Đào tạo liệt kê phiếu: thấy cả hai SV', set(lst(tr)) >= {sv.uid, sv2.uid}, lst(tr))
    check('Đào tạo đọc phiếu mọi SV: được', tr.req('GET', f'/api/doc/graduationApps/{sv.uid}')[0] == 200)
finally:
    srv.terminate()
    try:
        srv.wait(5)
    except Exception:
        srv.kill()
    LOG.close()
    shutil.rmtree(DATA, ignore_errors=True)

print('KẾT QUẢ:', 'ĐẠT' if not fails else 'CÓ LỖI: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
