#!/usr/bin/env python3
"""Khóa luận (việc 7 tuần 11): gắn đúng tài khoản sinh viên, giảng viên hướng dẫn; quyền tải tệp minh chứng lên và về; bộ nạp mẫu.
Chạy trên API tạm (cổng 8796, dữ liệu tạm): python3 tests/server/test_theses.py"""
import http.client, json, os, shutil, sqlite3, subprocess, sys, tempfile, time

DATA = tempfile.mkdtemp()
ENV = dict(os.environ, STUDYTASK_DATA=DATA, STUDYTASK_PORT='8796', PYTHONIOENCODING='utf-8')
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
API = os.path.join(ROOT, 'server', 'studytask_api.py')
SEED = os.path.join(ROOT, 'scripts', 'seed_theses.py')
PW = 'pass123456'
for name, role in (('sv01', 'student'), ('sv02', 'student'), ('sv03', 'student'), ('gv01', 'teacher'), ('gv02', 'teacher'),
                   ('tr01', 'training'), ('fi01', 'finance'), ('ad01', 'admin')):
    subprocess.run([sys.executable, API, 'create-user', name, PW, role, name.upper()], env=ENV, check=True, capture_output=True)
LOG = open(os.path.join(DATA, 'srv.log'), 'w')
srv = subprocess.Popen([sys.executable, API, 'serve'], env=ENV, stderr=LOG, stdout=LOG)
fails = []


def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + ((' | ' + str(extra)) if (extra and not cond) else ''))
    if not cond:
        fails.append(name)


class C:
    def __init__(self, user=None):
        self.cookie = self.uid = ''
        if user:
            _, j = self.req('POST', '/api/auth/login', {'username': user, 'password': PW})
            self.uid = json.loads(j)['user']['uid']

    def req(self, method, path, body=None):
        c = http.client.HTTPConnection('127.0.0.1', 8796, timeout=30)
        data = json.dumps(body).encode() if isinstance(body, dict) else body
        try:
            c.request(method, path, body=data, headers={'Cookie': self.cookie, 'Origin': 'http://127.0.0.1:8796'})
            r = c.getresponse(); body = r.read()
        except ConnectionError:        # máy chủ ngắt kết nối khi tệp vượt giới hạn
            return 413, b''
        sc = r.getheader('Set-Cookie')
        if sc and 'st_session=' in sc:
            self.cookie = sc.split(';')[0]
        return r.status, body

    def upload(self, name, data=b'%PDF-1.4 minh chung'):
        st, body = self.req('POST', f'/api/upload?purpose=thesis&filename={name}', data)
        return st, (json.loads(body) if st == 200 else {})

    def thesis(self, doc_id, data):
        return self.req('PUT', f'/api/doc/theses/{doc_id}', {'data': data, 'merge': False})[0]

    def get_file(self, url):          # nginx chuyển /uploads/theses/* sang /api/files/theses/*
        return self.req('GET', url.replace('/uploads/theses/', '/api/files/theses/'))[0]


try:
    for _ in range(75):
        try:
            if C().req('GET', '/api/auth/me')[0] == 200:
                break
        except OSError:
            pass
        time.sleep(0.2)
    sv1, sv2, sv3, gv1, gv2, tr, fi, ad = (C(x) for x in ('sv01', 'sv02', 'sv03', 'gv01', 'gv02', 'tr01', 'fi01', 'ad01'))

    for who, c in (('sinh viên', sv1), ('giảng viên', gv1), ('phòng Tài chính', fi)):
        check(f'Tải tệp minh chứng bằng {who}: bị từ chối', c.upload('a.pdf')[0] == 403)
    check('Chưa đăng nhập tải lên: bị từ chối', C().upload('a.pdf')[0] == 401)
    check('Đuôi .exe: bị từ chối', tr.upload('a.exe')[0] == 400)
    check('Nội dung không phải PDF: bị từ chối', tr.upload('a.pdf', b'MZ khong phai pdf')[0] == 400)
    check('Tệp quá 10 MB: bị từ chối', tr.upload('to.pdf', b'%PDF' + b'0' * (10 * 1024 * 1024))[0] == 413)
    st, f = tr.upload('bien-ban.pdf')
    check('Phòng Đào tạo tải tệp minh chứng: được', st == 200 and f.get('url', '').startswith('/uploads/theses/'), (st, f))

    base = {'title': 'Đề tài', 'studentName': 'SV01', 'advisor': 'GV01', 'year': 2026, 'studentUid': sv1.uid, 'advisorUid': gv1.uid, 'evidence': [f]}
    check('Gắn giảng viên vào ô sinh viên: bị từ chối', tr.thesis('t1', {**base, 'studentUid': gv2.uid}) == 403)
    check('Gắn sinh viên vào ô giảng viên: bị từ chối', tr.thesis('t1', {**base, 'advisorUid': sv2.uid}) == 403)
    check('Uid không tồn tại: bị từ chối', tr.thesis('t1', {**base, 'studentUid': 'khong-co'}) == 403)
    check('Tệp minh chứng trỏ ra ngoài: bị từ chối', tr.thesis('t1', {**base, 'evidence': [{**f, 'url': 'https://x.vn/a.pdf'}]}) == 403)
    check('Tệp minh chứng chưa tải lên: bị từ chối', tr.thesis('t1', {**base, 'evidence': [{**f, 'url': '/uploads/theses/0123456789abcdef_a.pdf'}]}) == 403)
    check('Quá 5 tệp: bị từ chối', tr.thesis('t1', {**base, 'evidence': [f] * 6}) == 403)
    check('Sinh viên tự công bố khóa luận: bị từ chối', sv1.thesis('t1', base) == 403)
    check('Phòng Đào tạo công bố khóa luận gắn tài khoản và tệp: được', tr.thesis('t1', base) == 200)
    check('Khóa luận cũ chưa gắn tài khoản vẫn lưu được', tr.thesis('cu', {'title': 'Cũ', 'studentName': 'A', 'advisor': 'B', 'year': 2025}) == 200)

    for who, c, want in (('sinh viên thực hiện', sv1, 200), ('giảng viên hướng dẫn', gv1, 200), ('Phòng Đào tạo', tr, 200), ('Admin', ad, 200),
                         ('sinh viên khác', sv2, 403), ('giảng viên khác', gv2, 403), ('phòng Tài chính', fi, 403)):
        got = c.get_file(f['url'])
        check(f'Tải tệp minh chứng bằng {who}: {want}', got == want, got)
    check('Chưa đăng nhập tải tệp: 401', C().get_file(f['url']) == 401)

    check('Đổi sinh viên thực hiện', tr.thesis('t1', {**base, 'studentUid': sv2.uid}) == 200)
    check('Sinh viên cũ không còn mở được tệp', sv1.get_file(f['url']) == 403)
    check('Sinh viên mới mở được tệp', sv2.get_file(f['url']) == 200)
    # ── một đề tài nhiều sinh viên ──
    mem = lambda *cs: [{'uid': c.uid, 'studentId': '', 'name': 'SV'} for c in cs]
    group = {**base, 'studentUid': sv2.uid, 'members': mem(sv2, sv1)}
    check('Nhóm có giảng viên trong danh sách sinh viên: bị từ chối', tr.thesis('t1', {**group, 'members': mem(sv2, gv2)}) == 403)
    check('Nhóm trùng một sinh viên hai lần: bị từ chối', tr.thesis('t1', {**group, 'members': mem(sv2, sv2)}) == 403)
    check('Nhóm quá 3 sinh viên: bị từ chối', tr.thesis('t1', {**group, 'members': mem(sv2, sv1, sv3, sv1)}) == 403)
    check('Người đầu nhóm khác studentUid: bị từ chối', tr.thesis('t1', {**group, 'members': mem(sv1, sv2)}) == 403)
    check('Công bố đề tài 2 sinh viên: được', tr.thesis('t1', group) == 200)
    check('Cả hai thành viên mở được tệp', sv1.get_file(f['url']) == 200 and sv2.get_file(f['url']) == 200)
    check('Sinh viên ngoài nhóm không mở được', sv3.get_file(f['url']) == 403)
    check('Bỏ một thành viên thì người đó hết quyền', tr.thesis('t1', {**group, 'members': mem(sv2)}) == 200 and sv1.get_file(f['url']) == 403)
    check('Gỡ khóa luận', tr.req('DELETE', '/api/doc/theses/t1')[0] == 200)
    check('Gỡ rồi thì sinh viên, giảng viên không mở được tệp', sv2.get_file(f['url']) == 403 and gv1.get_file(f['url']) == 403)

    # ── tham khảo trong thư viện và ẩn với sinh viên không liên quan ──
    mine_count = lambda c: json.loads(c.req('GET', '/api/theses/mine')[1])['count']
    listed = lambda c: {d['id']: d for d in json.loads(c.req('GET', '/api/doc/theses')[1])['docs']}
    st, f2 = tr.upload('b.pdf')
    done = {**base, 'title': 'Đã xong', 'studentUid': sv2.uid, 'members': mem(sv2), 'studentId': '2201002', 'score': 8.5,
            'council': 'HĐ 1', 'evidence': [f2], 'defenseDate': '2020-06-01'}
    check('Công bố đề tài đã bảo vệ và đề tài đang làm', tr.thesis('xong', done) == 200
          and tr.thesis('dang', {**done, 'title': 'Đang làm', 'defenseDate': '2099-06-01', 'year': 2099}) == 200)
    check('Đếm đề tài của mình', (mine_count(sv2), mine_count(sv3)) == (2, 0))
    check('Chưa đăng nhập không đếm được', C().req('GET', '/api/theses/mine')[0] == 401)
    other = listed(sv3)
    check('Sinh viên không liên quan thấy đề tài đã xong, không thấy đề tài đang làm', 'xong' in other and 'dang' not in other)
    check('Bản tham khảo không có MSSV, uid, điểm, hội đồng, tệp minh chứng',
          not {'studentUid', 'studentId', 'advisorUid', 'score', 'council', 'evidence'} & set(other['xong'])
          and other['xong']['members'] == [{'uid': '', 'studentId': '', 'name': 'SV'}], other['xong'])
    check('Mở thẳng đề tài đang làm của người khác: bị từ chối', sv3.req('GET', '/api/doc/theses/dang')[0] == 403)
    check('Mở thẳng đề tài đã xong: chỉ bản tham khảo', 'evidence' not in json.loads(sv3.req('GET', '/api/doc/theses/xong')[1])['data'])
    own = listed(sv2)
    check('Thành viên thấy đầy đủ đề tài của mình', own['xong']['evidence'] and own['dang']['score'] == 8.5)
    check('Phòng Đào tạo, giảng viên vẫn thấy đầy đủ', 'evidence' in listed(tr)['dang'] and 'evidence' in listed(gv2)['xong'])
    check('Dọn hai đề tài thử', tr.req('DELETE', '/api/doc/theses/xong')[0] == 200 and tr.req('DELETE', '/api/doc/theses/dang')[0] == 200)

    # ── bộ nạp khóa luận mẫu ──
    con = sqlite3.connect(os.path.join(DATA, 'studytask.db'))
    for i, c in enumerate((sv1, sv2, sv3), 1):
        u = json.loads(con.execute("SELECT data FROM docs WHERE col='user' AND id=?", (c.uid,)).fetchone()[0])
        u.update(cohort='2022-2026', studentId=f'2201{i:03d}', daHocXong=True)
        con.execute("UPDATE docs SET data=? WHERE col='user' AND id=?", (json.dumps(u), c.uid))
    con.commit()

    def seed(*args):
        r = subprocess.run([sys.executable, SEED, '--data-dir', DATA, *args], env=ENV, capture_output=True, text=True, encoding='utf-8')
        return r.returncode, r.stdout + r.stderr

    count = lambda: con.execute("SELECT COUNT(*) FROM docs WHERE col='theses'").fetchone()[0]
    rc, out = seed('--dry-run', '--lam-lai', '4')
    accounts = lambda: con.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]
    before = accounts()
    check('Xem trước: không ghi gì, báo số sinh viên làm lại', rc == 0 and count() == 1 and accounts() == before and 'cần tạo 4 tài khoản' in out, out)
    rc, out = seed('--lam-lai', '4')
    rows = [json.loads(r[0]) for r in con.execute("SELECT data FROM docs WHERE col='theses' AND id LIKE 'kl-%'")]
    people = [m['uid'] for t in rows for m in t['members']]
    check('Mỗi đề tài 1–3 sinh viên, mỗi sinh viên đúng một đề tài', rc == 0 and rows and all(1 <= len(t['members']) <= 3 for t in rows)
          and len(people) == len(set(people)) == 7, out)
    check('Có đủ sinh viên khóa trước làm lại', accounts() == before + 4
          and sum(1 for t in rows for m in t['members'] if m['studentId'].startswith('2199')) == 4, out)
    check('Mỗi khóa luận gắn giảng viên và có tệp', all(t['advisorUid'] in (gv1.uid, gv2.uid) and t['evidence']
          and t['studentUid'] == t['members'][0]['uid'] for t in rows))
    mine = next(t for t in rows if any(m['uid'] == sv1.uid for m in t['members']))
    other = next(c for c in (sv2, sv3) if all(m['uid'] != c.uid for m in mine['members'])) if len(mine['members']) < 3 else None
    check('Thành viên mở được tệp mẫu của nhóm mình', sv1.get_file(mine['evidence'][0]['url']) == 200
          and (other is None or other.get_file(mine['evidence'][0]['url']) == 403))
    # ── bảng điểm mẫu các kỳ trước cho sinh viên mẫu làm lại ──
    def shared():
        row = con.execute("SELECT data FROM docs WHERE col='sharedData' AND id='global'").fetchone()
        return json.loads(row[0]) if row else {}
    other_grades = {sv1.uid: {'9001': {'att': 9, 'gk': 8, 'ck': 7}}}
    base_shared = {'subjects': [{'id': 9000 + i, 'code': f'M{i}', 'name': f'Môn {i}', 'credits': 3, 'khoa': '2022-2026', 'namHoc': '2022-2023',
                                 'ky': 1, 'trangThai': 'da-ket-thuc'} for i in (1, 2, 3)], 'grades': other_grades}
    con.execute("INSERT OR REPLACE INTO docs VALUES ('sharedData','global',?)", (json.dumps(base_shared),))
    con.execute("INSERT OR REPLACE INTO docs VALUES ('gradingPolicies','9001',?)", (json.dumps({'weights': {'cc': 10, 'bt': 0, 'gk': 30, 'ck': 60}}),))
    con.commit()

    def diem(*args):
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'seed_bang_diem_lam_lai.py'), '--data-dir', DATA, *args],
                           env=ENV, capture_output=True, text=True, encoding='utf-8')
        return r.returncode, r.stdout + r.stderr

    rc, out = diem('--dry-run')
    check('Điểm làm lại, xem trước: không ghi gì', rc == 0 and shared() == base_shared and 'nạp điểm cho 4 người' in out, out)
    rc, out = diem()
    s = shared()
    copies = [x for x in s['subjects'] if x.get('khoa') == '2021-2025']
    samples = [i for i, d in con.execute("SELECT id, data FROM docs WHERE col='user'") if json.loads(d).get('seed') == 'theses-lam-lai']
    check('Chép 3 học phần, lùi một năm học', rc == 0 and len(copies) == 3 and {x['namHoc'] for x in copies} == {'2021-2022'}, out)
    check('Mỗi sinh viên mẫu có đủ điểm, người khác giữ nguyên', len(samples) == 4 and all(len(s['grades'][u]) == 3 for u in samples)
          and s['grades'][sv1.uid] == other_grades[sv1.uid])
    check('Quy chế điểm được chép theo', con.execute("SELECT COUNT(*) FROM docs WHERE col='gradingPolicies'").fetchone()[0] == 2)
    rc, out = diem()
    check('Điểm làm lại, chạy lại không trùng', rc == 0 and shared() == s, out)
    rc, out = diem('--remove')
    check('Gỡ điểm mẫu: trả về như cũ', rc == 0 and shared() == base_shared
          and con.execute("SELECT COUNT(*) FROM docs WHERE col='gradingPolicies'").fetchone()[0] == 1, out)
    diem()

    total = count()
    rc, out = seed('--lam-lai', '4')
    check('Chạy lại không nạp trùng', rc == 0 and count() == total and accounts() == before + 4, out)
    rc, out = seed('--remove')
    left = con.execute("SELECT COUNT(*) FROM submission_files WHERE uid='seed-theses'").fetchone()[0]
    check('Gỡ dữ liệu mẫu: giữ khóa luận người dùng tạo, xóa tài khoản mẫu', rc == 0 and count() == 1 and left == 0 and accounts() == before, out)
    check('Gỡ tài khoản mẫu thì điểm của họ cũng mất, điểm người khác còn', set(shared()['grades']) == {sv1.uid}, list(shared()['grades']))
    con.close()
finally:
    srv.terminate(); srv.wait(); LOG.close()
    shutil.rmtree(DATA, ignore_errors=True)

print(f'\n{len(fails)} lỗi')
sys.exit(1 if fails else 0)
