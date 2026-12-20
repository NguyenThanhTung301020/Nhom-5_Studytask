#!/usr/bin/env python3
"""Giả lập số liệu học kỳ (scripts/seed_semester.py) trên CSDL tạm do seed_curriculum tạo:
đủ cột điểm cho mọi sinh viên ở mọi môn đang học, kết quả trắc nghiệm chấm đúng khóa đáp án, học phí, phiếu tốt nghiệp,
đề tài đồ án; không ghi đè dữ liệu đã có; chạy lại ra đúng số liệu cũ; --purge trả CSDL về như trước."""
import json, os, sqlite3, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
CUR = os.path.join(ROOT, 'scripts', 'seed_curriculum.py')
SEM = os.path.join(ROOT, 'scripts', 'seed_semester.py')
ENV = dict(os.environ, PYTHONUTF8='1')
ok = True


def chk(n, c):
    global ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + n)


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding='utf-8', env=ENV)


def snapshot(d):
    con = sqlite3.connect(os.path.join(d, 'studytask.db'))
    rows = {(c, i): json.loads(x) for c, i, x in con.execute('SELECT col, id, data FROM docs')}
    con.close()
    return rows


def put(d, col, id_, data):
    con = sqlite3.connect(os.path.join(d, 'studytask.db'))
    con.execute('INSERT OR REPLACE INTO docs VALUES (?,?,?)', (col, id_, json.dumps(data, ensure_ascii=False)))
    con.commit(); con.close()


d = tempfile.mkdtemp()
r = run(CUR, '--data-dir', d, '--preset', 'small', '--no-files', '--nam-hoc', '2026', '--hoc-ky', '1')
chk('tạo dữ liệu nền bằng seed_curriculum', r.returncode == 0)
put(d, 'financeConfig', 'current', {'semester': 'HK1 2026–2027', 'pricePerCredit': 500000, 'practicePricePerCredit': 650000,
                                    'dueDate': '2026-12-30', 'reminderDays': [14, 7, 3, 1]})
before0 = snapshot(d)
students = {i: x for (c, i), x in before0.items() if c == 'user' and x.get('role') == 'student'}
keep_uid = sorted(students)[0]                        # dữ liệu "thật" đã có: không được ghi đè
put(d, 'tuition', keep_uid, {'payments': [{'amount': 1, 'date': '2026-11-12'}], 'discount': 0})
shared0 = before0[('sharedData', 'global')]
shared0['grades'] = {keep_uid: {'1': {'gk': 9}}}
put(d, 'sharedData', 'global', shared0)
before = snapshot(d)

AL = ('--alumni', '60')
r = run(SEM, '--data-dir', d, '--as-of', '2026-12-31', '--ck-as-of', '2026-12-31', *AL)
chk('nạp được', r.returncode == 0)
print(r.stdout[-600:] if r.returncode == 0 else r.stderr[-2000:])
after = snapshot(d)
sh = after[('sharedData', 'global')]
cur = {s['id']: s for s in sh['subjects'] if s.get('trangThai') == 'dang-hoc'}
hws = [h for h in sh['homeworks'] if h.get('seed') == 'semester-v1']
dls = [x for x in sh['deadlines'] if x.get('seed') == 'semester-v1']
chk('mỗi học phần đang học có bài tập và deadline', all(any(h['subjectId'] == s for h in hws) and any(x['subjectId'] == s for x in dls) for s in cur))
chk('bài tập, deadline nằm trong học kỳ (trước 31/12)', all('2026-09-01' <= x['dueDate'] <= '2026-12-31' for x in hws + dls))
g = sh['grades']
chk('không ghi đè điểm đã có', g[keep_uid] == {'1': {'gk': 9}})
missing = [(u, s) for u, x in students.items() if u != keep_uid for s in x.get('subjectIds', []) if s in cur and str(s) not in g.get(u, {})]
chk('mọi sinh viên có cột điểm ở mọi môn đang học', not missing)
nonguided = [(u, s) for u in g if u != keep_uid for s, c in g[u].items() if int(s) in cur and cur[int(s)].get('kieuHoc') != 'huong-dan']
chk('môn thường có chuyên cần, giữa kỳ, bài tập', all(('att' in g[u][s] or 'attData' in g[u][s]) and 'gk' in g[u][s] and g[u][s].get('hw') for u, s in nonguided))
chk('đa số có điểm cuối kỳ (thi 21–29/12)', sum('ck' in g[u][s] for u, s in nonguided) / len(nonguided) > 0.95)
chk('mọi điểm trong thang 0–10', all(0 <= v <= 10 for u in g for c in g[u].values() for k, v in c.items() if k in ('att', 'gk', 'ck'))
    and all(0 <= v <= 10 for u in g for c in g[u].values() for v in (c.get('hw') or {}).values()))
guided = [s for s in cur.values() if s.get('kieuHoc') == 'huong-dan']
chk('môn đồ án: điểm tổng kết do giáo viên hướng dẫn nhập (ck), không có giữa kỳ',
    guided and all('gk' not in g[u][str(s['id'])] for s in guided for u in g if str(s['id']) in g[u]))

sys.path.insert(0, os.path.join(ROOT, 'server'))
os.environ['STUDYTASK_DATA'] = d
import studytask_api as api
api_hash = api.hash_pw
res = {i: x for (c, i), x in after.items() if c == 'quizResults'}
quizzes = {str(q['id']): q for q in sh['quizzes']}
good = all(api.grade_quiz(quizzes[str(x['quizId'])], after[('quizKeys', str(x['quizId']))], x['answers'])[3] == x['score'] for x in res.values())
chk(f'kết quả trắc nghiệm ({len(res)}) chấm đúng theo khóa đáp án của máy chủ', res and good)
chk('không có trắc nghiệm nộp sau hạn', all(x['submittedAt'][:10] <= quizzes[str(x['quizId'])]['dueDate'] for x in res.values()))

tu = {i: x for (c, i), x in after.items() if c == 'tuition'}
chk('không ghi đè học phí đã có', tu[keep_uid] == {'payments': [{'amount': 1, 'date': '2026-11-12'}], 'discount': 0})
seeded_tu = [x for u, x in tu.items() if x.get('seed') == 'semester-v1' and u in students]   # khóa đã học xong kiểm riêng ở dưới
chk('học phí cho các sinh viên còn lại', len(seeded_tu) == len(students) - 1)
paid_none = sum(1 for x in seeded_tu if not x['payments'])
chk('có cả người nộp đủ, nộp thiếu và chưa nộp', 0 < paid_none < len(seeded_tu) * 0.3 and any(x.get('notices') and x['payments'] for x in seeded_tu))
chk('ngày nộp không sau ngày chốt và hạn nộp', all(p['date'] <= '2026-12-30' for x in seeded_tu for p in x['payments']))

ga = [x for (c, i), x in after.items() if c == 'graduationApps']
final = min({s['khoa'] for s in cur.values()})
alumni_khoa = f'{int(final[:4]) - 1}-{int(final[:4]) + 3}'
alum = {i: x for (c, i), x in after.items() if c == 'user' and x.get('seed') == 'semester-v1'}
al_subj = [x for x in sh['subjects'] if x.get('khoa') == alumni_khoa]
required = next(x for (c, i), x in after.items() if c == 'curriculum')['totalCredits']
chk(f'khóa đã học xong {alumni_khoa}: 60 sinh viên chia lớp, học đủ chương trình',
    len(alum) == 60 and all(x['cohort'] == alumni_khoa and x['classId'].startswith('CNTT22-') for x in alum.values())
    and al_subj and all(x['trangThai'] == 'da-ket-thuc' for x in al_subj) and sum(int(x['credits']) for x in al_subj) == required
    and all(sorted(x['subjectIds']) == sorted(y['id'] for y in al_subj) for x in alum.values()))
con = sqlite3.connect(os.path.join(d, 'studytask.db'))
accs = {u: (salt, h) for u, salt, h in con.execute('SELECT uid, salt, pwhash FROM accounts')}
con.close()
chk('tài khoản khóa đã học xong đăng nhập được (student123)',
    all(u in accs for u in alum) and api_hash('student123', accs[next(iter(alum))][0]) == accs[next(iter(alum))][1])
cls = [x for (c, i), x in after.items() if c == 'classes' and x.get('seed') == 'semester-v1']
chk('lớp của khóa đã học xong có đủ danh sách sinh viên', sorted(u for x in cls for u in x['studentUids']) == sorted(alum))
chk('phiếu xét tốt nghiệp chỉ của khóa đã học xong toàn bộ chương trình', ga and all(x['uid'] in alum for x in ga))
chk('phiếu có đề tài khóa luận, GPA, tín chỉ', all(x['thesisTitle'] and 0 <= float(x['gpa']) <= 4 and x['credits'] > 0 for x in ga))
chk('phiếu được duyệt thì tích lũy đủ tín chỉ chương trình', all(x['credits'] == required for x in ga if x['status'] == 'approved'))
chk('đủ các trạng thái duyệt', {x['status'] for x in ga} >= {'submitted', 'approved', 'needsFix'})
titles = [x['thesisTitle'] for x in ga]
chk('đề tài không trùng', len(set(titles)) == len(titles))
mat = [m for m in sh['materials'] if m.get('seed') == 'semester-v1']
chk('danh sách đề tài gắn vào tài liệu môn đồ án', mat and all(m['subjectId'] in {s['id'] for s in guided} for m in mat))

ud = {i: x for (c, i), x in after.items() if c == 'userData'}
past = {}
for x in sh['subjects']:
    if x.get('trangThai') == 'da-ket-thuc' and x.get('khoa'):
        past.setdefault(x['khoa'], []).append(x)
chk('mọi sinh viên có điểm mọi học phần đã kết thúc của khóa mình',
    all(str(x['id']) in g[u] and 'ck' in g[u][str(x['id'])] for u, st in students.items() if u != keep_uid for x in past.get(st.get('cohort'), [])))
chk('không ghi điểm học phần của khóa khác',
    all(not (cur.get(int(k)) is None and int(k) not in {x['id'] for x in past.get(students[u].get('cohort'), [])}) for u in g if u in students and u != keep_uid for k in g[u]))
chk('GPA ghi vào hồ sơ mọi sinh viên đã có học phần kết thúc',
    all(ud.get(u, {}).get('profile', {}).get('gpa') for u, st in students.items() if u != keep_uid and past.get(st.get('cohort'))))
act = {i: x for (c, i), x in after.items() if c == 'activities'}
chk('nhật ký nộp bài/xem tài liệu hợp lệ với máy chủ', act and all(api.valid_activity_event(e) and e['type'] != 'quiz' for x in act.values() for e in x['events']))
chk('sharedData dưới giới hạn ghi 5 MB', len(json.dumps(sh, ensure_ascii=False).encode()) < 5 * 1024 * 1024)

# Đối chiếu với trang web: utils/transcript.js tính tín chỉ tích lũy, GPA từ bảng điểm phải trùng phiếu tốt nghiệp và hồ sơ
pol = {i: x for (c, i), x in after.items() if c == 'gradingPolicies'}
payload = {'subjects': sh['subjects'], 'grades': {u: x for u, x in g.items() if u != keep_uid}, 'policies': pol,
           'quizzes': sh['quizzes'], 'homeworks': sh['homeworks'],
           'quizResults': [x for (c, i), x in after.items() if c == 'quizResults'], 'enrolled': {u: st.get('subjectIds', []) for u, st in {**students, **alum}.items()},
           'cfg': after[('financeConfig', 'current')], 'tuition': {i: x for (c, i), x in after.items() if c == 'tuition'}}
nd = subprocess.run(['node', os.path.join(HERE, 'transcript_check.mjs')], input=json.dumps(payload, ensure_ascii=False),
                    capture_output=True, text=True, encoding='utf-8')
web = json.loads(nd.stdout) if nd.returncode == 0 else {}
if nd.returncode:
    print(nd.stderr[-1500:])
chk(f'phiếu tốt nghiệp ({len(ga)}): tín chỉ, GPA trùng trang Bảng điểm',
    web and all(web[x['uid']]['earned'] == x['credits'] and web[x['uid']]['gpa'] == x['gpa'] for x in ga))
chk('GPA trong hồ sơ trùng trang Bảng điểm',
    web and all(ud[u]['profile'].get('gpa') == web[u]['gpa'] for u in web if ('userData', u) in after and web[u]['gpa']))
chk('khóa đã học xong: đủ điểm mọi học phần; tín chỉ tích lũy = tín chỉ chương trình trừ môn chưa đạt',
    all(web[u]['graded'] == required and web[u]['earned'] + web[u]['failedCredits'] == required for u in alum))
nfail = sum(1 for u in alum if web[u]['failed'])
chk(f'có sinh viên nợ môn ({nfail}/{len(alum)}) nhưng đa số học đủ', 0 < nfail < len(alum) * 0.3)
chk('phiếu của sinh viên còn nợ môn không được duyệt', all(x['status'] != 'approved' for x in ga if web[x['uid']]['failed']))
# Công nợ khóa đã học xong (trang Học phí): chỉ phiếu bị từ chối vì nợ học phí, và sinh viên nợ môn (học phí học lại đúng các môn chưa đạt)
app_of = {x['uid']: x for x in ga}
debt_rej = {u for u, x in app_of.items() if x['status'] == 'rejected' and 'nợ học phí' in x.get('review', '')}
tu = {i: x for (c, i), x in after.items() if c == 'tuition'}
chk(f'có phiếu bị từ chối vì nợ học phí ({len(debt_rej)}), sinh viên đó còn nợ trên trang Học phí', debt_rej and all(web[u]['debt'] > 0 for u in debt_rej))
chk('khóa đã học xong: còn nợ học phí khi và chỉ khi bị từ chối vì nợ học phí hoặc đang học lại môn chưa đạt',
    all((web[u]['debt'] > 0) == (u in debt_rej or bool(web[u]['failed'])) for u in alum))
chk('học phí học lại đúng các môn chưa đạt theo trang Bảng điểm',
    all(sorted(c['code'] for c in tu.get(u, {}).get('charges', []) if c['kind'] == 'hoc-lai') == sorted(web[u]['failed']) for u in alum))
chk('phiếu cần bổ sung (không nợ môn) hoặc bị từ chối vì GPA (không nợ môn) không có công nợ',
    all(web[u]['debt'] == 0 for u, x in app_of.items() if not web[u]['failed'] and u not in debt_rej and x['status'] in ('needsFix', 'rejected')))

r = run(SEM, '--data-dir', d)
chk('chạy lần hai bị từ chối (đã có dữ liệu)', r.returncode != 0)
r = run(SEM, '--data-dir', d, '--replace', '--as-of', '2026-12-31', '--ck-as-of', '2026-12-31', *AL)
again = snapshot(d)
same = all(again.get(k) == v for k, v in after.items() if k[0] in ('quizResults', 'tuition', 'graduationApps', 'activities')) \
    and again[('sharedData', 'global')]['grades'] == sh['grades']
chk('--replace ra đúng số liệu cũ (cùng hạt giống)', r.returncode == 0 and same)

r = run(SEM, '--data-dir', d, '--replace', '--as-of', '2026-12-31', '--ck-as-of', '2026-12-22', *AL)
pa = snapshot(d)[('sharedData', 'global')]
cells = [(cur[int(s)], c) for u, x in pa['grades'].items() if u != keep_uid for s, c in x.items() if int(s) in cur]
exam = {}
for e in pa['exams']:
    if e.get('subjectId') in cur:
        exam[e['subjectId']] = min(exam.get(e['subjectId'], e['date']), e['date'])
chk('--ck-as-of 22/12: chỉ môn đã thi có điểm cuối kỳ, điểm quá trình vẫn đủ',
    r.returncode == 0 and all(('ck' in c) <= (exam.get(s['id'], '9') <= '2026-12-22') for s, c in cells if s.get('kieuHoc') != 'huong-dan')
    and any('ck' in c for s, c in cells) and all('gk' in c and c.get('hw') for s, c in cells if s.get('kieuHoc') != 'huong-dan')
    and pa['grades'] != sh['grades']
    and all(x['status'] == ('completed' if x['dueDate'] <= '2026-12-22' else 'pending')
            for x in pa['deadlines'] if x.get('seed') == 'semester-v1' and x['title'].startswith(('Thi cuối kỳ', 'Bảo vệ'))))

r = run(SEM, '--data-dir', d, '--as-of', '2026-11-26', '--replace', *AL)
mid = snapshot(d)[('sharedData', 'global')]
mg = [c for u, x in mid['grades'].items() if u != keep_uid for c in x.values() if 'hw' in c]
chk('--as-of 26/11: chưa có điểm cuối kỳ, deadline tháng 12 còn mở',
    r.returncode == 0 and not any('ck' in c for u, x in mid['grades'].items() if u != keep_uid for s, c in x.items() if int(s) in cur)
    and all(x['status'] == 'pending' for x in mid['deadlines'] if x.get('seed') == 'semester-v1' and x['dueDate'] > '2026-11-26'))

r = run(SEM, '--data-dir', d, '--purge')
con = sqlite3.connect(os.path.join(d, 'studytask.db'))
left = con.execute('SELECT COUNT(*) FROM accounts WHERE uid IN (%s)' % ','.join('?' * len(alum)), list(alum)).fetchone()[0]
con.close()
chk('--purge trả CSDL về đúng như trước khi nạp (kể cả tài khoản khóa đã học xong)', r.returncode == 0 and snapshot(d) == before and left == 0)
print('ĐẠT' if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)
