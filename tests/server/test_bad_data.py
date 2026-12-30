#!/usr/bin/env python3
"""Bảng dữ liệu sai gửi thẳng tới API (tăng độ phủ tuần 13): mỗi ca phải bị từ chối đúng mã lỗi, không ghi gì và không gây mã 500.
Kèm hai hàm có bản sao ở giao diện: tỉ lệ điểm tự động phải bằng utils/grading.js (chạy bằng Node), khung giờ thi và hạn làm bài.
API tạm cổng 8854, dữ liệu tạm, không đụng dữ liệu thật."""
import http.client, json, os, shutil, subprocess, sys, tempfile, threading, time
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
API = os.path.join(ROOT, 'server', 'studytask_api.py')
PORT = 8854
D = tempfile.mkdtemp()
os.environ.update(STUDYTASK_DATA=D, STUDYTASK_PORT=str(PORT), PYTHONIOENCODING='utf-8')
sys.path.insert(0, os.path.join(ROOT, 'server'))
import studytask_api as api      # noqa: E402 -- cần STUDYTASK_DATA trước khi nạp; chỉ gọi các hàm tính toán, không mở cổng
ok = True


def chk(n, c, extra=''):
    global ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + n + (f' | {extra}' if extra != '' and not c else ''))


def req(m, p, b=None, ck='', raw=None):
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=10)
    c.request(m, p, raw if raw is not None else json.dumps(b) if b is not None else None, {'Content-Type': 'application/json', 'Cookie': ck})
    r = c.getresponse(); sc = r.getheader('Set-Cookie') or ''; txt = r.read().decode('utf-8', 'replace'); c.close()
    j = json.loads(txt) if txt.startswith('{') else {}
    return r.status, (j.get('error') or {}).get('code') or '', j, (sc.split(';')[0] if 'st_session=' in sc else '')


login = lambda u: req('POST', '/api/auth/login', {'username': u, 'password': 'matkhau123'})[3]
G = '/api/doc/sharedData/global'
chung = lambda: req('GET', G, ck=ad)[2]['data']
ghi = lambda ck, merge=True, **d: req('PUT', G, {'data': d, 'merge': merge}, ck)


def bi_chan(ten, kq, status, code=None):
    chk(f'{ten}: {status}{" " + code if code else ""}', kq[0] == status and (code is None or kq[1] == code), kq[:2])


srv = None
try:
    # ── tỉ lệ điểm tự động: máy chủ và giao diện phải ra cùng số ──
    js = "import { autoWeights, suggestDropLowest } from './utils/grading.js'; const o = {}; for (const p of ['L1','L2','L3','H1','Q50','Q70']) for (let n = 0; n <= 25; n++) o[p + n] = [autoWeights(p, n), suggestDropLowest(n)]; console.log(JSON.stringify(o))"
    r = subprocess.run(['node', '--input-type=module', '-e', js], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    chk('chạy được utils/grading.js bằng Node', r.returncode == 0, r.stderr[-300:])
    web, lech = json.loads(r.stdout or '{}'), []
    for p in api.POLICY_PRESETS:
        for n in range(26):
            w, drop = api.auto_weights(p, n)
            j, jd = web.get(f'{p}{n}', [None, None])
            j = (j or {}).get('weights', j)
            if not j or any(abs(w[k] - j[k]) > 1e-9 for k in w) or drop != jd: lech.append((p, n, w, j))
    chk(f'tỉ lệ tự động của 6 loại môn × 0–25 bài trùng giao diện ({len(web)} trường hợp)', len(web) == 156 and not lech, lech[:2])

    # ── khung giờ thi, hạn làm bài ──
    w = lambda **e: api.exam_window(e)
    chk('lịch thi thiếu ngày, sai giờ, ngày không có thật: không có khung giờ', not any((w(), w(date='2026-01-05', start='25:00'), w(date='2026-02-30', start='07:00'))))
    dai = lambda x: x and x[1] - x[0]
    chk('thiếu giờ kết thúc hoặc kết thúc trước bắt đầu: tính 90 phút', dai(w(date='2026-01-05', start='07:00')) == 5400 == dai(w(date='2026-01-05', start='07:00', end='06:00')))
    chk('đủ giờ: đúng thời lượng', dai(w(date='2026-01-05', start='07:00', end='07:45')) == 2700)
    qua = lambda d: api.quiz_due_passed({'dueDate': d})
    chk('hạn làm bài: đã qua, chưa tới, sai dạng hoặc không có thật thì không giới hạn', [qua(x) for x in ('2020-01-01', '2099-01-01', 'mai', None, '2026-02-30')] == [True, False, False, False, False])

    subprocess.run([sys.executable, API, 'create-user', 'ad01', 'matkhau123', 'admin', 'AD'], check=True, capture_output=True)
    srv = subprocess.Popen([sys.executable, API, 'serve'], stderr=subprocess.PIPE, stdout=subprocess.DEVNULL)
    loi_sv = []
    threading.Thread(target=lambda: loi_sv.extend(srv.stderr), daemon=True).start()
    for _ in range(100):
        try:
            if req('GET', '/api/auth/me')[0] == 200: break
        except OSError: pass
        time.sleep(0.15)
    ad = login('ad01')
    for u, role, subs in (('gv01', 'teacher', [1]), ('gv02', 'teacher', [2]), ('sv01', 'student', [1]), ('dt01', 'training', []), ('tc01', 'finance', [])):
        req('POST', '/api/admin/users', {'username': u, 'password': 'matkhau123', 'profile': {'name': u, 'role': role, 'subjectIds': subs}}, ad)
    gv, gv2, sv, dt, tc = (login(u) for u in ('gv01', 'gv02', 'sv01', 'dt01', 'tc01'))
    cau = lambda **k: {'id': 1, 'text': 'Câu 1', 'type': 'single', 'answers': [{'id': 'a', 'text': 'A', 'correct': True}, {'id': 'b', 'text': 'B', 'correct': False}], **k}
    de = lambda i=1, **k: {'id': i, 'subjectId': 1, 'title': 'Đề', 'dueDate': '2099-01-01', 'status': 'draft', 'questions': [cau()], **k}
    s = ghi(ad, subjects=[{'id': 1, 'name': 'Toán', 'credits': 3}, {'id': 2, 'name': 'Đồ án chuyên ngành', 'credits': 3}],
            homeworks=[{'id': i, 'subjectId': 1, 'title': f'BT{i}', 'dueDate': '2099-01-01', 'type': 'quiz' if i < 3 else 'assign'} for i in range(1, 7)], quizzes=[de()])[0]
    chk('nạp dữ liệu nền', s == 200 and all((gv, gv2, sv, dt, tc)), s)

    # ── đề trắc nghiệm ──
    nen = chung()['quizzes']
    dap = lambda n: [{'id': chr(97 + i), 'text': 'x', 'correct': i == 0} for i in range(n)]
    for ten, q in {
        'thiếu tiêu đề': de(title=' '), 'tiêu đề quá dài': de(title='x' * 201), 'hạn không phải ngày': de(dueDate='mai'), 'không có câu hỏi': de(questions=[]),
        'câu hỏi không phải đối tượng': de(questions=['x']), 'hai câu trùng mã': de(questions=[cau(), cau()]), 'nội dung câu không phải chuỗi': de(questions=[cau(text=5)]),
        'câu dài quá 5000 ký tự': de(questions=[cau(text='x' * 5001)]), 'loại câu lạ': de(questions=[cau(type='tuluan')]), 'chỉ một đáp án': de(questions=[cau(answers=dap(1))]),
        'quá 10 đáp án': de(questions=[cau(answers=dap(11))]), 'đáp án trùng mã': de(questions=[cau(answers=[dap(1)[0], dap(1)[0]])]),
        'nội dung đáp án không phải chuỗi': de(questions=[cau(answers=[{'id': 'a', 'text': 1}, {'id': 'b', 'text': 'B'}])]),
        'điền khuyết 0 chỗ trống': de(questions=[cau(type='fill', blanks=0, answers=[])]), 'mã môn không phải số': de(subjectId='1'),
    }.items():
        kq = ghi(ad, quizzes=[q])
        chk(f'đề {ten}: bị từ chối, đề cũ còn nguyên', kq[0] in (400, 403) and chung()['quizzes'] == nen, kq[:2])
    bi_chan('danh sách đề không phải mảng', ghi(ad, quizzes={'a': 1}), 400, 'bad-quizzes')
    bi_chan('hai đề trùng mã', ghi(ad, quizzes=[de(), de()]), 400, 'bad-quizzes')
    bi_chan('đề thiếu mã', ghi(ad, quizzes=[{'title': 'x'}]), 400, 'bad-quizzes')
    bi_chan('đề nháp chuyển thẳng sang đã đóng', ghi(ad, quizzes=[de(status='closed')]), 403, 'quiz-locked')
    bi_chan('mở đề khi câu chưa có đáp án đúng', ghi(ad, quizzes=[de(status='active', questions=[cau(answers=[{**a, 'correct': False} for a in dap(2)])])]), 400, 'quiz-no-key')
    bi_chan('đổi môn của đề', ghi(ad, quizzes=[de(subjectId=2)]), 403, 'quiz-locked')
    bi_chan('giáo viên môn khác xóa đề nháp bằng cách gửi danh sách rỗng', ghi(gv2, quizzes=[de(5)]), 403)
    chk('mở đề hợp lệ', ghi(gv, quizzes=[de(status='active')])[0] == 200)
    bi_chan('sửa nội dung đề đã mở', ghi(gv, quizzes=[de(status='active', title='Khác')]), 403, 'quiz-locked')
    bi_chan('xóa đề đã mở', ghi(gv, quizzes=[]), 403, 'quiz-locked')
    bi_chan('ghi đè cả dữ liệu chung mà bỏ mất đề đã mở', ghi(ad, merge=False, subjects=chung()['subjects']), 403, 'quiz-locked')

    # ── mục dùng chung: lịch, bài tập, deadline, tài liệu ──
    lich = lambda **k: {'id': 9, 'subjectId': 1, 'day': 2, 'start': '07:30', 'end': '09:00', **k}
    for khoa, code, ten, muc in (
        ('deadlines', 'bad-deadline', 'mục không phải đối tượng', 'x'), ('deadlines', 'bad-deadline', 'thiếu mã', {'title': 'x', 'dueDate': '2099-01-01'}),
        ('deadlines', 'bad-deadline', 'ngày không có thật', {'id': 1, 'title': 'x', 'dueDate': '2026-02-30'}), ('deadlines', 'bad-deadline', 'môn không tồn tại', {'id': 1, 'subjectId': 99, 'title': 'x', 'dueDate': '2099-01-01'}),
        ('materials', 'bad-material', 'liên kết javascript:', {'id': 1, 'title': 'x', 'url': 'javascript:alert(1)'}), ('materials', 'bad-material', 'đường dẫn đi ngược thư mục', {'id': 1, 'title': 'x', 'url': '/uploads/../mail.json'}),
        ('schedule', 'bad-schedule', 'kết thúc trước bắt đầu', lich(end='07:00')), ('schedule', 'bad-schedule', 'thiếu tiết kết thúc', lich(tietStart=1)),
        ('schedule', 'bad-schedule', 'khối tiết qua hai buổi', lich(tietStart=5, tietEnd=8)), ('schedule', 'bad-schedule', 'giờ không khớp tiết', lich(tietStart=1, tietEnd=3)),
        ('schedule', 'bad-schedule', 'học đến ngày trước ngày bắt đầu', lich(startDate='2026-05-01', endDate='2026-04-01')),
        ('homeworks', 'bad-homework', 'cho nộp bài mà không chọn định dạng', {'id': 99, 'subjectId': 1, 'title': 'x', 'dueDate': '2099-01-01', 'allowSubmit': True, 'allowedExts': []}),
    ):
        cu = chung().get(khoa) or []
        bi_chan(f'{khoa}: {ten}', ghi(ad, **{khoa: cu + [muc]}), 400, code)
        chk(f'{khoa}: {ten}: không ghi gì', (chung().get(khoa) or []) == cu)
    bi_chan('xóa toàn bộ dữ liệu dùng chung', req('DELETE', G, ck=ad), 403)

    # ── quy chế điểm và cột tính điểm ──
    qc = lambda ck, id_, **d: req('PUT', f'/api/doc/gradingPolicies/{id_}', {'data': d, 'merge': False}, ck)
    bi_chan('quy chế: tỉ lệ là danh sách', qc(dt, 1, preset='L1', auto=False, weights=[10, 15, 20, 55]), 400, 'bad-policy')
    bi_chan('quy chế: loại môn lạ', qc(dt, 1, preset='XX'), 400, 'bad-policy')
    bi_chan('quy chế: tỉ lệ là chữ', qc(dt, 1, preset='L1', auto=False, weights={'cc': 'mười', 'bt': 15, 'gk': 20, 'ck': 55}), 400, 'bad-policy')
    cot = lambda ck, id_, c: req('PUT', f'/api/doc/gradingColumns/{id_}', {'data': {'counted': c}, 'merge': False}, ck)
    bi_chan('cột tính điểm không phải {mã: hệ số}', cot(gv, 1, ['hw:1']), 400, 'bad-columns')
    chk('môn hướng dẫn (đồ án): lưu cột không bị xét tỉ lệ bài tập', cot(gv2, 2, {})[0] == 200)
    bi_chan('7 cột bỏ 1 bài, bài tập 10%: mỗi bài dưới 2% điểm môn', qc(dt, 1, preset='L1', auto=False, dropLowest=1, weights={'cc': 10, 'bt': 10, 'gk': 20, 'ck': 60}), 400, 'bad-policy')
    chk('7 cột bỏ 1 bài, bài tập 15%: lưu được', qc(dt, 1, preset='L1', auto=False, dropLowest=1, weights={'cc': 10, 'bt': 15, 'gk': 20, 'ck': 55})[0] == 200)
    bi_chan('một bài chiếm quá 10% điểm môn', (qc(dt, 1, preset='L2', auto=False, dropLowest=0, weights={'cc': 10, 'bt': 45, 'gk': 0, 'ck': 45}), cot(gv, 1, {'hw:3': 1}))[1], 400, 'bad-columns')
    bi_chan('giáo viên ghi cột của môn có mã không phải số', cot(gv, 'abc', {}), 403)

    # ── JSON hỏng, đường dẫn lạ, thiếu quyền: báo lỗi rõ, không 500 ──
    bi_chan('thân yêu cầu không phải JSON', req('POST', '/api/auth/login', raw='{hỏng'.encode()), 400, 'bad-json')
    bi_chan('JSON là danh sách', req('POST', '/api/auth/login', [1]), 400, 'bad-json')
    bi_chan('ghi tài liệu thiếu data', req('PUT', G, {}, ad), 400, 'bad-json')
    for m, p, ck, st in (('GET', '/khac', '', 404), ('GET', '/api/khong-co', ad, 404), ('GET', '/api/doc/laLam/1', ad, 403), ('GET', '/api/exam/99/room', ad, 404),
                         ('GET', '/api/files/chat/x', ad, 404), ('GET', '/api/files/chat/' + 'a' * 32 + '.pdf', sv, 404), ('GET', '/api/files/theses/..%2Fmail.json', ad, 404),
                         ('GET', '/api/files/submissions/..%2Fstudytask.db', ad, 404), ('POST', '/api/chat/messages', ad, 400), ('POST', '/api/quiz/99/submit', sv, 404),
                         ('POST', '/api/quiz/la/la', sv, 404), ('PUT', '/api/quizbank/khongco', ad, 404), ('GET', '/api/quizbank/khongco', gv, 404)):
        kq = req(m, p, {'text': 'x'} if m != 'GET' else None, ck)
        chk(f'{m} {p}: {st}', kq[0] == st, kq[:2])
    bi_chan('tin nhắn cho người không tồn tại', req('POST', '/api/chat/messages', {'thread': 'khongco', 'text': 'x'}, ad), 404)
    bi_chan('tin nhắn kèm quá nhiều tệp', req('POST', '/api/chat/messages', {'text': 'x', 'files': [str(i) for i in range(50)]}, sv), 400, 'bad-message')
    bi_chan('tải lên tệp rỗng trong liên hệ', req('POST', '/api/chat/upload?filename=a.pdf', raw=b'', ck=sv), 400, 'empty')
    kq = [req('POST', '/api/chat/messages', {'text': f'tin {i}'}, sv)[0] for i in range(21)]
    chk('gửi 21 tin trong một phút: tin thứ 21 bị chặn 429', kq[:20] == [200] * 20 and kq[20] == 429, kq)
    bi_chan('dọn dữ liệu cũ khi không có gì để dọn', req('POST', '/api/admin/old-data/purge', {'before': 2010, 'expect': 0}, ad), 400)

    # ── kho đề ──
    kho = lambda ck, **d: req('POST', '/api/quizbank', {'title': 'Bộ 1', 'subjectId': 1, 'questions': [cau()], **d}, ck)
    bi_chan('kho đề: câu hỏi không phải đối tượng', kho(gv, questions=['x']), 400, 'bad-bank')
    bi_chan('kho đề: không có câu hỏi', kho(gv, questions=[]), 400, 'bad-bank')
    bi_chan('kho đề: thiếu tiêu đề', kho(gv, title=' '), 400, 'bad-bank')
    bi_chan('kho đề: giáo viên môn khác', kho(gv2), 403)
    ma = kho(gv)[2].get('id')
    bi_chan('kho đề: đổi tên thành rỗng', req('PUT', f'/api/quizbank/{ma}', {'title': ''}, gv), 400, 'bad-bank')

    # ── lịch thi trực tuyến thiếu giờ, đề đã đóng ──
    ghi(ad, exams=[{'id': 1, 'subjectId': 1, 'date': '2099-01-01', 'start': '07:00', 'end': '08:00', 'format': 'online', 'quizId': 1}])
    bi_chan('vào phòng thi khi chưa đến giờ', req('POST', '/api/exam/1/start', {'code': 'X'}, sv), 400, 'exam-not-started')
    bi_chan('đường dẫn phòng thi lạ', req('GET', '/api/exam/1/la', ck=sv), 404)
    chk('đóng đề', ghi(gv, quizzes=[de(status='closed')])[0] == 200)
    bi_chan('vào phòng thi khi đề đã đóng', req('POST', '/api/exam/1/start', {'code': 'X'}, sv), 400, 'quiz-closed')

    # ── phòng ban, sinh viên ghi ngoài quyền ──
    bi_chan('Phòng Tài chính sửa môn học', ghi(tc, subjects=[]), 403)
    bi_chan('sinh viên ghi dữ liệu dùng chung', ghi(sv, news=[]), 403)
    phieu = lambda **d: req('PUT', '/api/doc/graduationApps/' + uid, {'data': d}, dt)
    uid = req('GET', '/api/auth/me', ck=sv)[2]['user']['uid']
    chk('sinh viên nộp phiếu xét tốt nghiệp', req('PUT', '/api/doc/graduationApps/' + uid, {'data': {'status': 'submitted', 'name': 'sv01'}}, sv)[0] == 200)
    for ten, d in (('nhắc quá dài', {'notices': [{'at': 'x', 'message': 'x' * 601}]}), ('nhắc kèm liên kết javascript:', {'notices': [{'at': 'x', 'message': 'x', 'link': 'javascript:1'}]}),
                   ('lịch sử sai dạng', {'history': [{'at': 1}]}), ('môn miễn sai dạng', {'waived': ['x']})):
        bi_chan(f'phiếu tốt nghiệp: {ten}', phieu(**d), 403)
    time.sleep(0.3)
    log = b''.join(loi_sv).decode('utf-8', 'replace')
    chk('máy chủ không ghi lỗi 500 nào trong cả bảng ca', 'Traceback' not in log, log[-600:])
finally:
    if srv: srv.terminate(); srv.wait(10)
    try: api.db().close()
    except Exception: pass
    shutil.rmtree(D, ignore_errors=True)
print('KẾT QUẢ:', 'TẤT CẢ ĐẠT' if ok else 'CÓ MỤC HỎNG')
sys.exit(0 if ok else 1)
