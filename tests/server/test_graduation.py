#!/usr/bin/env python3
"""Kiểm thử link minh chứng của phiếu xét tốt nghiệp: máy chủ chỉ nhận http(s).
Chạy trên API tạm (cổng 8797, dữ liệu tạm): python3 tests/server/test_graduation.py"""
import http.client, json, os, shutil, subprocess, sys, tempfile, time

DATA = tempfile.mkdtemp()
ENV = dict(os.environ, STUDYTASK_DATA=DATA, STUDYTASK_PORT='8797')
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
PW = 'pass123456'
for name, role in (('sv01', 'student'), ('sv02', 'student'), ('sv03', 'student'), ('tr01', 'training'), ('gv01', 'teacher'), ('ad01', 'admin')):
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

    def raw(self, method, path, data=None):
        c = http.client.HTTPConnection('127.0.0.1', 8797, timeout=30)
        try:
            c.request(method, path, body=data, headers={'Cookie': self.cookie, 'Origin': 'http://127.0.0.1:8797'})
            r = c.getresponse()
            return r.status, r.read()
        except ConnectionError:        # máy chủ ngắt kết nối khi file vượt giới hạn
            return 413, b''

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

    # ── Việc ngoài kế hoạch (bản 2): file minh chứng tải trực tiếp, nhắc sinh viên, điểm đối chiếu ──
    gv, ad = C('gv01'), C('ad01')
    PDF = b'%PDF-1.4 test'
    up = lambda c, name, data, extra='&purpose=graduation': c.raw('POST', f'/api/upload?filename={name}{extra}', data)
    st, body = up(sv2, 'toeic.pdf', PDF)
    furl = json.loads(body)['url'] if st == 200 else ''
    check('SV tải minh chứng .pdf: được, trả đường dẫn /uploads/graduation/', st == 200 and furl.startswith('/uploads/graduation/'), (st, body))
    check('SV tải file .exe: bị từ chối', up(sv2, 'x.exe', b'MZ')[0] == 400)
    check('SV tải .pdf sai nội dung: bị từ chối', up(sv2, 'x.pdf', b'khong phai pdf')[0] == 400)
    check('SV tải file quá 3 MB: bị từ chối', up(sv2, 'big.pdf', b'%PDF' + b'0' * (3 * 1024 * 1024))[0] in (400, 413))
    check('Giáo viên tải minh chứng tốt nghiệp: bị từ chối', up(gv, 'a.pdf', PDF)[0] == 403)
    check('Đào tạo tải minh chứng tốt nghiệp: bị từ chối', up(tr, 'a.pdf', PDF)[0] == 403)
    check('Tải lên có purpose lạ không vào được thư mục tốt nghiệp', up(sv2, 'x.pdf', PDF, '&purpose=khac')[0] == 403)

    stored = furl.rsplit('/', 1)[-1]
    check('SV nộp phiếu kèm file của chính mình: được', sv2.put(sv2.uid, ev(certEvidence={'english': furl})) == 200)
    check('SV khác dùng file của SV này làm minh chứng: bị từ chối', sv.put(sv.uid, ev(certEvidence={'english': furl, 'evidence': ''}, evidence='https://x.vn/moi.pdf')) == 403)
    check('SV dùng đường dẫn file không tồn tại: bị từ chối', sv2.put(sv2.uid, ev(certEvidence={'english': '/uploads/graduation/0123456789abcdef_x.pdf'})) == 403)
    check('SV dùng đường dẫn file bài nộp thường làm minh chứng: bị từ chối', sv2.put(sv2.uid, ev(certEvidence={'english': '/uploads/submissions/' + stored})) == 403)
    check('SV tải lại file của mình qua API: được', sv2.raw('GET', '/api/files/graduation/' + stored)[0] == 200)
    check('SV khác tải file này: bị từ chối', sv.raw('GET', '/api/files/graduation/' + stored)[0] == 403)
    check('Giáo viên tải file này: bị từ chối', gv.raw('GET', '/api/files/graduation/' + stored)[0] == 403)
    check('Đào tạo tải file này: được', tr.raw('GET', '/api/files/graduation/' + stored)[0] == 200)
    check('Admin tải file này: được', ad.raw('GET', '/api/files/graduation/' + stored)[0] == 200)
    check('Đào tạo giữ nguyên minh chứng là file của SV khi duyệt: được', tr.put(sv2.uid, {'status': 'approved', 'review': 'ok'}) == 200)
    for i in range(9):
        up(sv2, f'f{i}.pdf', PDF)
    check('Quá 10 file minh chứng: bị từ chối', up(sv2, 'qua.pdf', PDF)[0] == 400)

    notice = {'at': '2027-02-01T00:00:00Z', 'by': 'Phòng Đào tạo', 'message': 'Bổ sung chứng chỉ ngoại ngữ', 'link': 'https://x.vn/bieu-mau'}
    check('Đào tạo gửi nhắc sinh viên: được', tr.put(sv2.uid, {'notices': [notice]}) == 200)
    check('Admin gửi nhắc sinh viên: được', ad.put(sv2.uid, {'notices': [notice, {**notice, 'link': ''}]}) == 200)
    check('SV tự ghi notices: bị từ chối', sv2.put(sv2.uid, ev(notices=[notice])) == 403)
    check('Giáo viên ghi notices: bị từ chối', gv.put(sv2.uid, {'notices': [notice]}) == 403)
    for bad in ([{**notice, 'link': 'javascript:alert(1)'}], [{**notice, 'message': ''}], [{**notice, 'message': 'x' * 601}], [{**notice, 'extra': 1}], [notice] * 51, 'x'):
        check(f'Đào tạo ghi notices sai dạng ({str(bad)[:30]}): bị từ chối', tr.put(sv2.uid, {'notices': bad}) == 403)
    check('SV đọc được nhắc của mình', sv2.req('GET', f'/api/doc/graduationApps/{sv2.uid}')[1]['data'].get('notices', [{}])[0].get('message') == notice['message'])

    check('Đào tạo ghi điểm đối chiếu 7.5: được', tr.put(sv2.uid, {'waived': [{'code': 'MATH1', 'score': 7.5}]}) == 200)
    for bad in (-1, 10.5, 'x'):
        check(f'Đào tạo ghi điểm đối chiếu {bad!r}: bị từ chối', tr.put(sv2.uid, {'waived': [{'code': 'MATH1', 'score': bad}]}) == 403)
    check('SV ghi điểm đối chiếu: bị từ chối', sv2.put(sv2.uid, ev(waived=[{'code': 'MATH1', 'score': 10}])) == 403)
    # ── Tuần 12 việc 3: họ tên, lớp, ngành theo hồ sơ sinh viên ──
    sv3 = C('sv03')
    get = lambda c, uid: c.req('GET', f'/api/doc/graduationApps/{uid}')[1]['data']
    setprof = lambda **k: ad.req('PUT', f'/api/doc/userData/{sv3.uid}', {'data': {'profile': k}, 'merge': True})[0]
    check('Chưa có hồ sơ học vụ: giữ giá trị sinh viên khai', sv3.put(sv3.uid, ev(name='Ten Khai', className='L-KHAI', major='N-KHAI')) == 200
          and get(sv3, sv3.uid)['className'] == 'L-KHAI')
    check('…họ tên vẫn theo tài khoản', get(tr, sv3.uid)['name'] == 'SV03')
    check('Admin ghi hồ sơ lớp, ngành', setprof(className='CNTT-K45', major='Công nghệ thông tin') == 200)
    d = get(tr, sv3.uid)
    check('Đào tạo thấy lớp, ngành theo hồ sơ dù sinh viên chưa nộp lại', d['className'] == 'CNTT-K45' and d['major'] == 'Công nghệ thông tin', d)
    check('…kèm danh sách ô lấy từ hồ sơ', d['profileFields'] == ['className', 'major', 'name'], d.get('profileFields'))
    row = next(x for x in tr.req('GET', '/api/doc/graduationApps')[1]['docs'] if x['id'] == sv3.uid)
    check('Danh sách phiếu cũng theo hồ sơ', row['className'] == 'CNTT-K45')
    check('Sinh viên ghi đè lớp khác: máy chủ vẫn lấy theo hồ sơ', sv3.put(sv3.uid, ev(className='L-KHAC', name='Ten Khac', profileFields=[])) == 200
          and get(tr, sv3.uid)['className'] == 'CNTT-K45' and get(tr, sv3.uid)['name'] == 'SV03')
    check('Đào tạo duyệt', tr.put(sv3.uid, {'status': 'approved', 'review': 'ok'}) == 200)
    setprof(className='CNTT-K46')
    d = get(tr, sv3.uid)
    check('Phiếu đã duyệt giữ lớp lúc xét, không còn profileFields', d['className'] == 'CNTT-K45' and 'profileFields' not in d, d)
    check('Đào tạo mở lại phiếu: theo hồ sơ mới', tr.put(sv3.uid, {'status': 'needsFix', 'review': 'x'}) == 200 and get(tr, sv3.uid)['className'] == 'CNTT-K46')

    # ── Tuần 12 việc 3: dọn tệp minh chứng đã gỡ hoặc thay ──
    folder = os.path.join(DATA, 'uploads', 'graduation')
    def newfile(name):
        url = json.loads(up(sv3, name, PDF)[1])['url']
        return url, os.path.join(folder, url.rsplit('/', 1)[-1])
    a, fa = newfile('a.pdf'); b, fb = newfile('b.pdf')
    check('Nộp phiếu kèm tệp a, b: giữ cả hai', sv3.put(sv3.uid, ev(certEvidence={'english': a, 'it': b})) == 200 and os.path.exists(fa) and os.path.exists(fb))
    c_, fc = newfile('c.pdf')
    check('Thay a bằng c, gỡ b rồi nộp lại: được', sv3.put(sv3.uid, ev(certEvidence={'english': c_})) == 200)
    check('…phiếu không còn khóa đã gỡ', get(sv3, sv3.uid)['certEvidence'] == {'english': c_}, get(sv3, sv3.uid)['certEvidence'])
    check('…tệp a, b đã bị xóa, c còn', not os.path.exists(fa) and not os.path.exists(fb) and os.path.exists(fc))
    check('…không tải lại được a', sv3.raw('GET', '/api/files/graduation/' + a.rsplit('/', 1)[-1])[0] in (403, 404))

    # lệnh dọn tệp tồn đọng: mặc định chỉ liệt kê, bỏ qua tệp mới tải
    d_, fd = newfile('d.pdf')
    cli = lambda *x: subprocess.run([sys.executable, API, 'prune-graduation', *x], env=ENV, check=True, capture_output=True).stdout.decode('utf-8', 'replace')
    cli('--apply')
    check('Tệp mới tải (dưới 24 giờ) không bị lệnh dọn xóa', os.path.exists(fd))
    subprocess.run([sys.executable, '-c', 'import sqlite3,sys;c=sqlite3.connect(sys.argv[1]);'
                    "c.execute(\"UPDATE submission_files SET created=created-90000 WHERE hw='graduation' AND uid=?\",(sys.argv[2],));c.commit()", db, sv3.uid], check=True)
    out = cli()
    check('Chạy thử: liệt kê tệp mồ côi nhưng không xóa', os.path.basename(fd) in out and os.path.basename(fc) not in out and os.path.exists(fd), out)
    cli('--apply')
    check('--apply: xóa tệp mồ côi, giữ tệp phiếu đang dùng', not os.path.exists(fd) and os.path.exists(fc))
    check('Admin xóa tài khoản: xóa luôn tệp minh chứng và phiếu', ad.req('DELETE', f'/api/admin/users/{sv3.uid}')[0] == 200
          and not os.path.exists(fc) and get(tr, sv3.uid) is None)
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
