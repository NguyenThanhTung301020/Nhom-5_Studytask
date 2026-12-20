#!/usr/bin/env python3
"""Giả lập số liệu trọn HỌC KỲ ĐANG HỌC cho các sinh viên đang có (chạy sau scripts/seed_curriculum.py).

Ghi thẳng vào CSDL SQLite của máy chủ (bảng `docs`), không sửa mã máy chủ, không tạo hay đổi tài khoản:
  - bài tập (sharedData.homeworks) và deadline (sharedData.deadlines) cho từng học phần đang học, rải từ đầu học kỳ đến hết
    tháng 12: bài tập/bài thực hành hằng tuần, kiểm tra giữa kỳ, nộp bài lớn, thi cuối kỳ (theo lịch thi đã có);
  - quy chế điểm (gradingPolicies) theo loại môn: lý luận chính trị L3, toán L1, môn lập trình thực hành Q50, môn IT khác L2,
    đồ án là môn hướng dẫn (giáo viên hướng dẫn nhập thẳng điểm tổng kết);
  - CỘT ĐIỂM của mọi sinh viên ở mọi môn đang học (sharedData.grades): chuyên cần, bài tập, giữa kỳ, cuối kỳ; điểm trắc nghiệm
    là kết quả chính thức (quizResults) chấm đúng theo khóa đáp án; bài nộp (userData.homeworkSubs) và nhật ký nộp bài, xem tài
    liệu (activities) để Báo cáo lớp có số liệu;
  - học phí (tuition): đa số đã nộp đủ, một phần nộp thiếu, một số quá hạn có thông báo công nợ, vài trường hợp miễn giảm;
  - sinh viên sắp tốt nghiệp (khóa đang ở năm cuối): phiếu xét tốt nghiệp (graduationApps) có GPA, tín chỉ tích lũy, chứng chỉ,
    trạng thái duyệt; GPA tích lũy ghi vào hồ sơ (userData.profile.gpa) của mọi sinh viên chưa có GPA;
  - danh sách đề tài Đồ án chuyên ngành của khóa năm cuối: đề tài, giáo viên hướng dẫn, mốc nộp, ngày bảo vệ, điểm; xuất thêm
    một tệp CSV gắn vào tài liệu của học phần đồ án.

Mọi mục chỉ tính đến ngày --as-of (mặc định 31/12 của học kỳ 1): mục có hạn sau ngày đó để trống điểm, chưa nộp.
Không ghi đè dữ liệu thật: sinh viên đã có điểm, học phí, phiếu tốt nghiệp, kết quả trắc nghiệm thì giữ nguyên phần đó.
Mọi bản ghi do script tạo được ghi lại trong docs('meta', 'seed_semester_v1') nên --purge gỡ đúng phần đã thêm.

Ví dụ:
  python scripts/seed_semester.py --data-dir ./du-lieu-thu --dry-run      # chỉ in thống kê, không ghi
  python scripts/seed_semester.py --data-dir ./du-lieu-thu                # nạp
  python scripts/seed_semester.py --data-dir ./du-lieu-thu --replace      # gỡ bản cũ rồi nạp lại
  python scripts/seed_semester.py --data-dir ./du-lieu-thu --purge        # gỡ

Chỉ dùng thư viện chuẩn. Nên sao lưu studytask.db trước khi chạy trên máy chủ thật.
"""
import argparse, csv, hashlib, io, json, math, os, random, secrets, sys, time
from decimal import Decimal, ROUND_HALF_UP
from datetime import date, datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER_DIR = os.path.join(HERE, '..', 'server')

TAG = 'semester-v1'
META_ID = 'seed_semester_v1'
CURRICULUM_META = 'seed_curriculum_v1'
HW_BASE, DL_BASE, MAT_BASE = 500000, 600000, 700000
ALUMNI_SUB_BASE = 800000                     # mã học phần của khóa đã học xong (khóa trước khóa năm cuối)
ALUMNI_DEFAULT = 200                         # số sinh viên khóa đã học xong (--alumni)
SHARED_LIMIT = int(4.5 * 1024 * 1024)       # máy chủ nhận ghi JSON ≤ 5 MB; chừa chỗ cho giáo viên sửa thêm

LAB_CODES = set('IT102 IT103 IT201 IT202 IT204 IT304 IT305 IT306 IT307'.split())   # giống seed_curriculum.LAB_COURSES
PRESET_WEIGHTS = {
    'L1':  dict(cc=10, bt=15, gk=20, ck=55),
    'L2':  dict(cc=10, bt=30, gk=15, ck=45),
    'L3':  dict(cc=5,  bt=10, gk=25, ck=60),
    'Q50': dict(cc=10, bt=25, gk=15, ck=50),
}

# ── Đề tài đồ án (ghép ngẫu nhiên, không trùng) ────────────────────────────────────────────────
DA_ACTIONS = ['Xây dựng', 'Thiết kế và xây dựng', 'Phát triển', 'Xây dựng và triển khai']
DA_PRODUCTS = ['website', 'ứng dụng di động', 'hệ thống', 'ứng dụng web']
DA_DOMAINS = [
    'quản lý thư viện trường học', 'đặt lịch khám bệnh', 'quản lý ký túc xá', 'bán hàng trực tuyến cho cửa hàng thời trang',
    'quản lý quán cà phê', 'đặt vé xe khách liên tỉnh', 'quản lý phòng trọ', 'theo dõi chi tiêu cá nhân',
    'quản lý nhân sự và chấm công', 'học từ vựng tiếng Anh', 'quản lý điểm rèn luyện sinh viên', 'đặt sân thể thao',
    'quản lý kho hàng', 'tìm việc làm bán thời gian cho sinh viên', 'quản lý phòng khám thú y', 'gọi món tại nhà hàng',
    'quản lý câu lạc bộ sinh viên', 'ôn thi trắc nghiệm', 'quản lý tiệm sửa xe máy', 'chia sẻ tài liệu học tập',
    'quản lý lịch giảng dạy', 'mua bán sách cũ', 'quản lý trung tâm ngoại ngữ', 'tra cứu tuyến xe buýt',
    'quản lý sự kiện của khoa', 'theo dõi sức khỏe cá nhân', 'quản lý thiết bị phòng máy', 'đặt phòng homestay',
    'quản lý đoàn viên', 'đăng ký học phần trực tuyến', 'quản lý tiệm thuốc', 'quản lý giải bóng đá phong trào',
]
DA_TECHS = ['ReactJS và Node.js', 'Flutter và Firebase', 'Laravel và MySQL', 'Spring Boot và PostgreSQL', 'ASP.NET Core và SQL Server',
            'Django và PostgreSQL', 'Vue.js và Express', 'React Native và Supabase', 'Kotlin và Room', 'Next.js và MongoDB']
DA_SPECIAL = [   # đề tài nghiên cứu/ứng dụng (dùng một lần mỗi đề)
    'Nhận diện biển số xe máy bằng YOLOv8', 'Chatbot tư vấn tuyển sinh dùng mô hình ngôn ngữ và truy hồi tài liệu (RAG)',
    'Phân loại cảm xúc bình luận sản phẩm tiếng Việt bằng PhoBERT', 'Hệ thống gợi ý sản phẩm bằng lọc cộng tác',
    'Điểm danh sinh viên bằng nhận diện khuôn mặt', 'Phát hiện thư rác tiếng Việt bằng học máy',
    'Dự đoán kết quả học tập của sinh viên từ dữ liệu điểm quá trình', 'Giám sát mạng nội bộ và cảnh báo xâm nhập với Snort',
    'Xây dựng hệ thống CI/CD cho ứng dụng web bằng GitHub Actions và Docker', 'Triển khai cụm Kubernetes cho ứng dụng nhiều dịch vụ',
    'Nhận dạng chữ viết tay tiếng Việt bằng mạng nơ-ron tích chập', 'Tóm tắt văn bản tin tức tiếng Việt tự động',
    'Phân tích log máy chủ web bằng ELK Stack', 'Ứng dụng blockchain lưu vết văn bằng chứng chỉ',
    'Phát hiện gian lận giao dịch thẻ bằng học máy', 'Đếm và phân loại phương tiện giao thông từ camera',
]


# ── Tiện ích ───────────────────────────────────────────────────────────────────────────────────
def iso(d):
    return d.isoformat()


def pdate(s):
    return date.fromisoformat(s)


def clamp(x, lo=0.0, hi=10.0):
    return max(lo, min(hi, x))


def half(x):
    """Làm tròn đến 0,5 (điểm bài tập, chuyên cần)."""
    return round(clamp(x) * 2) / 2


def tenth(x):
    return round(clamp(x), 1)


def stable_rng(*parts):
    """Bộ sinh số ngẫu nhiên riêng theo (hạt giống, sinh viên, môn…) nên chạy lại ra đúng số liệu cũ."""
    h = hashlib.sha256('|'.join(map(str, parts)).encode()).hexdigest()
    return random.Random(int(h[:16], 16))


def ev_hash(uid, e):
    return hashlib.sha1((uid + json.dumps(e, sort_keys=True, ensure_ascii=False)).encode()).hexdigest()[:12]


# Quy đổi điểm học phần → điểm chữ, hệ 4: giống utils/studyTools.js (LETTER_SCALE)
LETTER_SCALE = [(8.5, 'A', 4.0), (8.0, 'B+', 3.5), (7.0, 'B', 3.0), (6.5, 'C+', 2.5),
                (5.5, 'C', 2.0), (5.0, 'D+', 1.5), (4.0, 'D', 1.0), (0, 'F', 0.0)]
PASS_SCORE = 4.0
PAST_WEIGHTS = dict(cc=10, bt=0, gk=30, ck=60)          # học phần đã kết thúc: không giả lập từng bài tập


def gpa4_of(v):
    return next(g for lo, _, g in LETTER_SCALE if v >= lo)


def js_round1(x):
    """round1 của utils/grading.js: Math.round((x + 1e-9) * 10) / 10."""
    return math.floor((x + 1e-9) * 10 + 0.5) / 10


def js_fixed2(x):
    """Number.prototype.toFixed(2): làm tròn nửa lên trên đúng giá trị nhị phân."""
    return str(Decimal(x).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


# ── Quy chế tự động (utils/grading.js: PRESETS, LIMITS, autoWeights, homeworkScore) – chép đúng để điểm khớp trang web ──
PRESET_CAT = {'L1': 'lt', 'L2': 'qt', 'L3': 'lt', 'H1': 'th', 'Q50': 'lt', 'Q70': 'qt'}
JS_PRESETS = {'L1': dict(cc=10, bt=15, gk=20, ck=55), 'L2': dict(cc=10, bt=30, gk=15, ck=45), 'L3': dict(cc=5, bt=10, gk=25, ck=60),
              'H1': dict(cc=10, bt=50, gk=0, ck=40), 'Q50': dict(cc=10, bt=25, gk=15, ck=50), 'Q70': dict(cc=10, bt=35, gk=25, ck=30)}
LIMITS = {'lt': dict(cc=(0, 10), bt=(10, 35), gk=(10, 30), ck=(50, 70)),
          'th': dict(cc=(5, 15), bt=(40, 60), gk=(0, 20), ck=(30, 50)),
          'qt': dict(cc=(0, 15), bt=(10, 60), gk=(0, 30), ck=(30, 70))}
CC_MAX_GLOBAL, ITEM_MAX_SHARE = 20, 10


def js_round(x):
    return math.floor(x + 0.5)


def suggest_bt(n, cat):
    if n <= 0:
        return 0
    if cat == 'th':
        return 40 if n < 4 else 50 if n < 8 else 60
    if n <= 4:
        return {1: 10, 2: 15, 3: 20, 4: 25}[n]
    if n <= 7:
        return 30 if n == 5 else 35
    return 40 if n <= 10 else 45


def suggest_drop(n):
    return 0 if n < 5 else 1 if n < 12 else 2


def auto_weights(preset, n):
    p = JS_PRESETS.get(preset) or JS_PRESETS['L1']
    lim = LIMITS[PRESET_CAT.get(preset, 'lt')]
    drop = suggest_drop(n)
    eff = max(0, n - drop)
    bt = 0 if n == 0 else clamp(suggest_bt(n, PRESET_CAT.get(preset, 'lt')), *lim['bt'])
    if eff > 0 and bt / eff > ITEM_MAX_SHARE and eff * ITEM_MAX_SHARE >= lim['bt'][0]:
        bt = eff * ITEM_MAX_SHARE
    others = ['cc', 'gk', 'ck']
    base = sum(p[k] for k in others) or 1
    w = {'bt': bt}
    for k in others:
        w[k] = js_round((100 - bt) * p[k] / base)
    for k in others:
        w[k] = clamp(w[k], lim[k][0], min(lim[k][1], CC_MAX_GLOBAL if k == 'cc' else 100))
    diff = 100 - sum(w[k] for k in ('cc', 'bt', 'gk', 'ck'))
    for k in ('ck', 'gk', 'cc'):
        if diff == 0:
            break
        lo, hi = lim[k]
        nv = clamp(w[k] + diff, lo, min(hi, CC_MAX_GLOBAL) if k == 'cc' else hi)
        diff -= nv - w[k]
        w[k] = nv
    return w, drop


def final_of(pol, cell, guided=False, n_cols=0, quiz_scores=()):
    """Điểm học phần như utils/graduationAudit.finalScoreFromGrades: n_cols = số cột của môn (mọi bài tập và đề không nháp, hệ số 1),
    quy chế tự động tính trọng số theo số cột đó; điểm bài tập lấy trung bình các cột đã có điểm (cell.hw và quiz_scores);
    chuyên cần theo phương pháp của môn."""
    if guided:
        return cell.get('ck')
    hw = list((cell.get('hw') or {}).values()) + list(quiz_scores)
    n = n_cols
    if pol.get('auto'):
        w, drop = auto_weights(pol.get('preset'), n)
    else:
        w = pol['weights']
        drop = suggest_drop(n) if pol.get('dropLowest') == 'auto' else int(pol.get('dropLowest') or 0)
    bt = None
    if hw:
        kept = sorted(hw)[min(drop, len(hw) - 1):]
        tot = 0
        for v in kept:
            tot = tot + 1 * v
        bt = tot / len(kept)
    att = pol.get('attendance') or {}
    ad = cell.get('attData') or ({'score': cell['att']} if cell.get('att') is not None else {})
    if att.get('method') == 'ratio':
        cc = None if ad.get('present') is None else max(0, min(10, ad['present'] / (att.get('sessions') or 0) * 10)) if att.get('sessions') else None
    else:
        cc = None if ad.get('score') is None else ad['score']
    scores = {'cc': cc, 'bt': bt, 'gk': cell.get('gk'), 'ck': cell.get('ck')}
    used = [k for k in ('cc', 'bt', 'gk', 'ck') if w[k] > 0]
    if any(scores[k] is None for k in used):
        return None
    lt = 0
    for k in used:
        lt = lt + w[k] / 100 * scores[k]
    return js_round1(lt)


def transcript_summary(rows):
    """rows: [(mã môn, tín chỉ, điểm hoặc None)] → (tín chỉ tích lũy, GPA tích lũy chuỗi 2 chữ số hoặc None, mã môn chưa đạt).
    Như utils/transcript.js: mỗi mã môn lấy điểm cao nhất; GPA tính trên các môn đã đạt, trọng số tín chỉ."""
    best = {}
    for code, cr, v in rows:
        if v is not None and (code not in best or v > best[code][1]):
            best[code] = (cr, v)
    passed = {c: x for c, x in best.items() if x[1] >= PASS_SCORE}
    credits = sum(cr for cr, _ in passed.values())
    half_points = sum(int(gpa4_of(v) * 2) * cr for cr, v in passed.values())     # hệ 4 là bội của 0,5 → cộng số nguyên cho chính xác
    gpa = js_fixed2(half_points / (2 * credits)) if credits else None
    failed = sorted(c for c, x in best.items() if x[1] < PASS_SCORE)
    return credits, gpa, failed


# ── Kế hoạch ───────────────────────────────────────────────────────────────────────────────────
def past_policy(s):
    """Quy chế cố định của học phần đã kết thúc: chuyên cần 10%, giữa kỳ 30%, cuối kỳ 60%; môn hướng dẫn: điểm tổng kết 100%."""
    guided = s.get('kieuHoc') == 'huong-dan'
    return {'preset': 'HD' if guided else 'L3', 'guided': guided, 'auto': False,
            'weights': dict(cc=0, bt=0, gk=0, ck=100) if guided else dict(PAST_WEIGHTS), 'dropLowest': 0, 'ckOnline': False,
            'attendance': {'method': 'score', 'sessions': 0 if guided else 15, 'a': 1, 'b': 0.25, 'c': 0.25, 'participation': 0},
            'practice': {'enabled': False, 'theoryCredits': s.get('credits') or 0, 'practiceCredits': 0},
            'updatedBy': (s.get('teachers') or ['Phòng Đào tạo'])[0], 'updatedAt': f"{(s.get('namHoc') or '2000')[:4]}-09-10T08:00:00Z",
            'seed': TAG, 'past': True}


def past_cell(r, a, guided):
    """Điểm một học phần đã kết thúc (a = năng lực của sinh viên ở môn đó)."""
    if guided:
        return {'ck': tenth(r.gauss(a + 0.3, 0.8))}
    return {'att': half(r.gauss(8.3 + (a - 7) * 0.4, 0.9)), 'gk': tenth(r.gauss(a - 0.2, 1.1)), 'ck': tenth(r.gauss(a, 1.1))}


def build_alumni(api, P, n, seed):
    """Khóa đã học xong toàn bộ chương trình (khóa liền trước khóa năm cuối, ví dụ 2022-2026): ~n sinh viên chia lớp 21–29 người,
    học đủ các học phần của khung (lấy theo khóa năm cuối, lùi một năm), mọi học phần đã kết thúc. Đây là khóa nộp phiếu xét tốt nghiệp."""
    final = P['final_cohort']
    if not final or n <= 0:
        return None
    start = int(final[:4]) - 1
    khoa = f'{start}-{start + 4}'
    subjects = [x for x in P['shared'].get('subjects') or [] if isinstance(x, dict)]
    if any(x.get('khoa') == khoa for x in subjects):
        print(f'Khóa {khoa} đã có học phần trong CSDL: không tạo thêm khóa đã học xong.')
        return None
    tmpl = sorted((x for x in subjects if x.get('khoa') == final and x.get('code') and int(x.get('credits') or 0) > 0),
                  key=lambda x: (x.get('namHoc') or '', x.get('ky') or 0, x['id']))
    used = {str(x.get('id')) for x in subjects}
    base = ALUMNI_SUB_BASE
    while any(str(base + i) in used for i in range(len(tmpl))):
        base += 10000
    offerings = []
    for i, x in enumerate(tmpl):
        y = int(x['namHoc'][:4]) - 1
        o = {k: v for k, v in x.items() if k != 'seed'}
        o.update(id=base + i, khoa=khoa, namHoc=f'{y}-{y + 1}', trangThai='da-ket-thuc', seed=TAG)
        offerings.append(o)
    rng = random.Random(seed * 13 + start)
    k = max(1, math.ceil(n / 25))
    sizes = [n // k + (1 if i < n % k else 0) for i in range(k)]
    for i in range(k):                                   # lớp không đều nhau, tổng vẫn đúng n
        d = rng.randint(-3, 3)
        sizes[i] += d
        sizes[(i + 1) % k] -= d
    sys.path.insert(0, HERE)
    import seed_curriculum as sc
    con = api.db()
    yy = start % 100
    students, classes = [], []
    last = f'{start + 3}-{start + 4}'
    for c, size in enumerate(sizes, 1):
        cid = f'CNTT{yy:02d}-{c:02d}'
        cl = {'id': cid, 'name': cid, 'cohort': khoa, 'namHoc': last, 'hocKy': 2, 'namThu': 4, 'size': size, 'studentUids': [],
              'sections': [], 'daHocXong': True, 'seed': TAG}
        for j in range(1, size + 1):
            sid = f'{yy:02d}{c:02d}{j:03d}'
            uname = f'sv{sid}'
            uid = hashlib.sha256(f'{seed}|alumni|{uname}'.encode()).hexdigest()[:28]
            u = {'name': sc.person_name(rng), 'role': 'student', 'subjectIds': [o['id'] for o in offerings], 'phone': '',
                 'createdAt': f'{start}-08-20', 'username': uname, 'studentId': sid, 'classId': cid, 'className': cid,
                 'cohort': khoa, 'namHoc': last, 'hocKy': 2, 'namThu': 4, 'daHocXong': True, 'seed': TAG}
            cl['studentUids'].append(uid)
            students.append((uid, u))
        classes.append(cl)
    taken = [x for (x,) in con.execute('SELECT username FROM accounts WHERE username IN (%s)' % ','.join('?' * len(students)),
                                         [u['username'] for _, u in students])]
    taken += [uid for uid, _ in students if con.execute('SELECT 1 FROM accounts WHERE uid=?', (uid,)).fetchone()]
    if taken:
        sys.exit(f'Tên đăng nhập / mã tài khoản của khóa {khoa} đã có: {taken[:5]}… Không ghi gì.')
    return {'khoa': khoa, 'offerings': offerings, 'students': students, 'classes': classes}


def build(api, seed, as_of, ck_as_of=None, alumni=ALUMNI_DEFAULT):
    con = api.db()
    shared = api.doc_get('sharedData', 'global') or {}
    subjects = shared.get('subjects') or []
    cur = [s for s in subjects if isinstance(s, dict) and s.get('trangThai') == 'dang-hoc']
    if not cur:
        sys.exit('Không có học phần nào đang học (trangThai = dang-hoc). Chạy scripts/seed_curriculum.py trước.')
    cur_ids = {s['id'] for s in cur}
    by_id = {s['id']: s for s in subjects if isinstance(s, dict)}

    users = {uid: json.loads(d) for uid, d in con.execute("SELECT id, data FROM docs WHERE col='user'")}
    students = sorted((uid, u) for uid, u in users.items()
                      if u.get('role') == 'student' and u.get('cohort') and any(i in cur_ids for i in (u.get('subjectIds') or [])))
    teachers = [u for u in users.values() if u.get('role') == 'teacher']
    advisor_of = {}          # (classId, subjectId) → tên giáo viên
    for t in teachers:
        for sec in t.get('sections') or []:
            advisor_of[(sec.get('classId'), sec.get('subjectId'))] = t.get('name') or t.get('username')

    sched = [x for x in shared.get('schedule') or [] if isinstance(x, dict) and x.get('subjectId') in cur_ids]
    starts = [pdate(x['startDate']) for x in sched if x.get('startDate')]
    ends = [pdate(x['endDate']) for x in sched if x.get('endDate')]
    t_start = min(starts) if starts else date(as_of.year if as_of.month >= 8 else as_of.year - 1, 9, 7)
    t_end = max(ends) if ends else t_start + timedelta(weeks=15)
    exams = {}               # (classId, subjectId) → ngày thi cuối kỳ
    exam_quiz = set()
    for e in shared.get('exams') or []:
        if not isinstance(e, dict):
            continue
        if e.get('quizId') is not None:
            exam_quiz.add(str(e['quizId']))
        if e.get('subjectId') in cur_ids and e.get('date'):
            k = (e.get('classId'), e['subjectId'])
            exams[k] = min(exams.get(k, e['date']), e['date'])
    exam_by_subject = {}
    for (_, sid), d in exams.items():
        exam_by_subject[sid] = min(exam_by_subject.get(sid, d), d)

    fin = api.doc_get('financeConfig', 'current') or {}
    curricula = {cid: json.loads(d) for cid, d in con.execute("SELECT id, data FROM docs WHERE col='curriculum'")}
    prog = next((c for c in curricula.values() if c.get('seed') == 'curriculum-v1'), None) or next(iter(curricula.values()), {})
    required = int(prog.get('totalCredits') or 0)
    final_cohort = min((s.get('khoa') for s in cur if s.get('khoa')), key=lambda k: int(k[:4]), default=None)   # khóa vào sớm nhất = năm cuối

    rng = random.Random(seed)
    P = dict(shared=shared, cur=cur, cur_ids=cur_ids, by_id=by_id, students=students, users=users, advisor_of=advisor_of,
             t_start=t_start, t_end=t_end, exams=exams, exam_by_subject=exam_by_subject, exam_quiz=exam_quiz, fin=fin,
             required=required, final_cohort=final_cohort, as_of=as_of, seed=seed,
             ck_as_of=min(as_of, ck_as_of or as_of))   # điểm cuối kỳ / bảo vệ chỉ có khi ngày thi đã qua

    # 1. Bài tập và deadline theo từng học phần đang học
    homeworks, deadlines, policies = [], [], {}
    hw_id, dl_id = HW_BASE, DL_BASE
    used_ids = {str(x.get('id')) for k in ('homeworks', 'deadlines') for x in shared.get(k) or [] if isinstance(x, dict)}
    while any(str(i) in used_ids for i in range(HW_BASE, HW_BASE + 2000)) or any(str(i) in used_ids for i in range(DL_BASE, DL_BASE + 2000)):
        hw_id += 10000; dl_id += 10000      # tránh trùng id đã có (không xảy ra với dữ liệu hiện tại)
    mid_week = t_start + timedelta(weeks=7)              # tuần 8: kiểm tra giữa kỳ
    for idx, s in enumerate(sorted(cur, key=lambda x: x['id'])):
        code, sid = s.get('code', ''), s['id']
        guided = s.get('kieuHoc') == 'huong-dan'
        lab = code in LAB_CODES
        items = []
        if guided:
            items = [('Đăng ký đề tài đồ án', 'submit', 2, 'Nộp tên đề tài, mục tiêu và kế hoạch thực hiện đã thống nhất với giáo viên hướng dẫn.'),
                     ('Báo cáo tiến độ lần 1', 'submit', 6, 'Nộp bản phân tích yêu cầu và thiết kế (đặc tả, sơ đồ use case, cơ sở dữ liệu).'),
                     ('Báo cáo tiến độ lần 2', 'submit', 11, 'Nộp bản demo chức năng chính và nhật ký làm việc.'),
                     ('Nộp báo cáo và sản phẩm đồ án', 'submit', 14, 'Nộp quyển báo cáo (PDF), mã nguồn và video demo trước khi bảo vệ.')]
        else:
            n = 6 if lab else 4
            weeks = [2 + round(i * 11 / (n - 1)) for i in range(n)]
            for i, w in enumerate(weeks):
                if w == 7:
                    w = 6
                if lab:
                    title = f'Bài thực hành số {i + 1}' if i < n - 1 else 'Bài tập lớn (sản phẩm nhóm)'
                    desc = ('Làm tại phòng máy, nộp mã nguồn nén .zip.' if i < n - 1
                            else 'Nộp mã nguồn, báo cáo ngắn và video demo của nhóm 2–3 sinh viên.')
                else:
                    title = f'Bài tập chương {i + 1}' if i < n - 1 else 'Tiểu luận cuối học phần'
                    desc = ('Làm các bài tập cuối chương trong giáo trình, nộp bản PDF.' if i < n - 1
                            else 'Viết tiểu luận 8–12 trang theo đề tài giáo viên giao, nộp bản PDF.')
                items.append((title, 'assign' if i < n - 1 else 'submit', w, desc))
        for title, typ, w, desc in items:
            due = t_start + timedelta(weeks=w - 1, days=4 + (idx % 3))
            homeworks.append({'id': hw_id, 'subjectId': sid, 'title': title, 'type': typ, 'dueDate': iso(due), 'status': 'pending',
                              'description': desc, 'fileUrl': '', 'fileName': '', 'score': None, 'seed': TAG})
            hw_id += 1
        dls = []
        if guided:
            defense = date(t_end.year, 12, 22) + timedelta(days=idx % 4)
            dls.append(('Bảo vệ Đồ án chuyên ngành trước hội đồng', defense, 'high',
                        'Mỗi sinh viên trình bày 10 phút, hội đồng hỏi 10 phút. Mang theo quyển báo cáo và bản demo.'))
            P.setdefault('defense', {})[sid] = defense
        else:
            dls.append(('Kiểm tra giữa kỳ', mid_week + timedelta(days=idx % 5), 'high', 'Kiểm tra tại lớp 45–60 phút, nội dung từ đầu học phần đến hết tuần 7.'))
            last = next(h for h in reversed(homeworks) if h['subjectId'] == sid)
            dls.append((f'Hoàn thành {last["title"].lower()}', pdate(last['dueDate']), 'medium', last['description']))
            ex = exam_by_subject.get(sid)
            if ex:
                dls.append(('Thi cuối kỳ', pdate(ex), 'high', 'Xem phòng thi, giờ thi của lớp mình ở trang Lịch thi.'))
        for title, due, prio, desc in dls:
            cut = P['ck_as_of'] if title.startswith(('Thi cuối kỳ', 'Bảo vệ')) else as_of     # buổi thi chưa diễn ra thì chưa hoàn thành
            deadlines.append({'id': dl_id, 'title': title, 'subjectId': sid, 'dueDate': iso(due), 'priority': prio,
                              'status': 'completed' if due <= cut else 'pending', 'description': desc, 'seed': TAG})
            dl_id += 1
        P.setdefault('midterm', {})[sid] = mid_week + timedelta(days=idx % 5)
        # Quy chế điểm của môn
        if guided:
            pol = {'preset': 'HD', 'guided': True, 'auto': False, 'weights': dict(cc=0, bt=0, gk=0, ck=100), 'dropLowest': 0, 'ckOnline': False,
                   'attendance': {'method': 'score', 'sessions': 0, 'a': 1, 'b': 0.25, 'c': 0.25, 'participation': 0}}
        else:
            preset = 'L3' if code.startswith('GEN') else 'L1' if code.startswith('MTH') else 'Q50' if lab else 'L2'
            att = ({'method': 'ratio', 'sessions': 15, 'a': 1, 'b': 0.25, 'c': 0.25, 'participation': 0} if lab
                   else {'method': 'score', 'sessions': 15, 'a': 1, 'b': 0.25, 'c': 0.25, 'participation': 40})
            pol = {'preset': preset, 'auto': True, 'weights': dict(PRESET_WEIGHTS[preset]), 'dropLowest': 'auto', 'ckOnline': False, 'attendance': att}
        pol.update({'practice': {'enabled': False, 'theoryCredits': s.get('credits') or 0, 'practiceCredits': 0},
                    'updatedBy': (s.get('teachers') or ['Phòng Đào tạo'])[0], 'updatedAt': f'{iso(t_start + timedelta(days=5))}T08:00:00Z', 'seed': TAG})
        policies[str(sid)] = pol
    # Học phần đã kết thúc của từng khóa (lịch sử học tập): điểm chuyên cần, giữa kỳ, cuối kỳ; quy chế cố định
    past_by_cohort = {}
    for s in sorted((x for x in subjects if isinstance(x, dict) and x.get('trangThai') == 'da-ket-thuc' and x.get('khoa')
                     and x.get('code') and int(x.get('credits') or 0) > 0), key=lambda x: (x.get('namHoc') or '', x.get('ky') or 0, x['id'])):
        if api.doc_get('gradingPolicies', str(s['id'])):
            print(f"Bỏ qua {s.get('code')} ({s['id']}): đã có quy chế điểm riêng, không giả lập lịch sử.")
            continue
        past_by_cohort.setdefault(s['khoa'], []).append(s)
        policies[str(s['id'])] = past_policy(s)
    P.update(homeworks=homeworks, deadlines=deadlines, policies=policies, past_by_cohort=past_by_cohort)

    # 2. Đề trắc nghiệm đã có của học phần đang học (do seed_curriculum tạo) → kết quả chính thức
    cm = api.doc_get('meta', CURRICULUM_META) or {}
    seeded_quiz = {str(q) for q in cm.get('quizIds', [])}
    quizzes = [q for q in shared.get('quizzes') or [] if isinstance(q, dict) and q.get('subjectId') in cur_ids
               and str(q.get('id')) in seeded_quiz and str(q.get('id')) not in exam_quiz and q.get('status') != 'draft'
               and q.get('dueDate') and pdate(q['dueDate']) <= as_of]
    keys = {}
    for q in quizzes:
        k = api.doc_get('quizKeys', str(q['id']))
        if k:
            keys[str(q['id'])] = k
    P['quizzes'] = [q for q in quizzes if str(q['id']) in keys]
    P['keys'] = keys
    P['materials'] = [m for m in shared.get('materials') or [] if isinstance(m, dict) and m.get('subjectId') in cur_ids]
    P['alumni'] = build_alumni(api, P, alumni, seed)
    for o in (P['alumni'] or {}).get('offerings', []):
        policies[str(o['id'])] = past_policy(o)
        P['by_id'][o['id']] = o
    return P


def student_ability(seed, uid):
    r = stable_rng(seed, 'ability', uid)
    return clamp(r.gauss(7.4, 1.05), 3.5, 9.7)


def simulate(api, P):
    """Sinh điểm, bài nộp, kết quả trắc nghiệm, học phí, phiếu tốt nghiệp. Trả về các thay đổi (chưa ghi)."""
    seed, as_of = P['seed'], P['as_of']
    shared = P['shared']
    old_grades = shared.get('grades') if isinstance(shared.get('grades'), dict) else {}
    hw_by_sub, q_by_sub, mat_by_sub = {}, {}, {}
    for h in P['homeworks']:
        hw_by_sub.setdefault(h['subjectId'], []).append(h)
    for q in P['quizzes']:
        q_by_sub.setdefault(q['subjectId'], []).append(q)
    for m in P['materials']:
        mat_by_sub.setdefault(m['subjectId'], []).append(m)

    grades, results, subs, events, tuition, grad, gpa, finals, earned = {}, {}, {}, {}, {}, {}, {}, {}, {}
    topics = {}
    fin = P['fin']
    price, pprice = int(fin.get('pricePerCredit') or 0), int(fin.get('practicePricePerCredit') or 0) or int(fin.get('pricePerCredit') or 0)
    due = pdate(fin['dueDate']) if fin.get('dueDate') else None
    topic_pool = make_topics(seed, sum(1 for _, u in P['students'] if u.get('cohort') == P['final_cohort']))

    for uid, u in P['students']:
        ab = student_ability(seed, uid)
        cls = u.get('classId')
        mine = [P['by_id'][i] for i in (u.get('subjectIds') or []) if i in P['cur_ids'] and i in P['by_id']]
        has_old = uid in old_grades
        cells, fin_scores = {}, {}
        for s in mine:
            sid = s['id']
            r = stable_rng(seed, 'mon', uid, sid)
            a = clamp(ab + r.gauss(0, 0.6), 1.5, 10)
            diligence = clamp((a - 3) / 6, 0.35, 0.99)       # khả năng nộp bài đúng hạn
            pol = P['policies'][str(sid)]
            cell = {}
            hw_scores = []
            for h in hw_by_sub.get(sid, []):
                d = pdate(h['dueDate'])
                if d > as_of:
                    continue
                if r.random() < diligence:
                    sc = half(r.gauss(a + 0.3, 1.0))
                    at = d - timedelta(days=r.randint(0, 4))
                    note = ''
                    if s.get('kieuHoc') == 'huong-dan' and h['title'].startswith('Đăng ký đề tài'):
                        topics[uid] = topics.get(uid) or topic_pool.pop()
                        note = f'Đề tài: {topics[uid]}'
                    subs.setdefault(uid, {})[str(h['id'])] = {'status': 'completed', 'url': '', 'fileName': '', 'note': note, 'at': iso(at)}
                    events.setdefault(uid, []).append({'type': 'homework', 'at': iso(at), 'subjectId': sid, 'refId': h['id'],
                                                       'refTitle': h['title'], 'url': '', 'fileName': '', 'note': note})
                else:
                    sc = 0.0                                      # không nộp → giáo viên cho 0
                cell.setdefault('hw', {})[str(h['id'])] = sc
                hw_scores.append(sc)
            for q in q_by_sub.get(sid, []):
                if r.random() < min(0.97, diligence + 0.1):
                    res = quiz_result(api, q, P['keys'][str(q['id'])], uid, a, r)
                    results[f"{q['id']}_{uid}"] = res
                    hw_scores.append(res['score'])
            for m in mat_by_sub.get(sid, []):
                if r.random() < 0.55 + diligence * 0.4:
                    at = clamp_date(pdate(m.get('uploadedAt') or iso(P['t_start'])) + timedelta(days=r.randint(0, 40)), P['t_start'], as_of)
                    events.setdefault(uid, []).append({'type': 'material', 'at': iso(at), 'subjectId': sid, 'refId': m['id'], 'refTitle': m.get('title', '')})
            if s.get('kieuHoc') == 'huong-dan':
                dfd = P.get('defense', {}).get(sid)
                if dfd and dfd <= P['ck_as_of'] and uid in topics:
                    cell['ck'] = tenth(r.gauss(a + 0.4, 0.8))
                fin_scores[sid] = cell.get('ck')
            else:
                if pol['attendance']['method'] == 'ratio':
                    absent = min(15, int(abs(r.gauss(0, 1.8 * (1.2 - diligence)))))
                    weeks_done = 15 if as_of >= P['t_end'] else max(0, min(15, (as_of - P['t_start']).days // 7 + 1))
                    if weeks_done:
                        cell['attData'] = {'present': max(0, weeks_done - absent)}
                    att = (cell['attData']['present'] / 15 * 10) if weeks_done else None
                else:
                    att = half(r.gauss(8.3 + (a - 7) * 0.4, 0.9))
                    cell['att'] = att
                    cell['attData'] = {'score': att}
                if P['midterm'][sid] <= as_of:
                    cell['gk'] = tenth(r.gauss(a - 0.2, 1.2))
                ex = P['exams'].get((cls, sid)) or P['exam_by_subject'].get(sid)
                if ex and pdate(ex) <= P['ck_as_of'] and r.random() > 0.02:       # ~2% vắng thi cuối kỳ
                    cell['ck'] = tenth(r.gauss(a - 0.1, 1.2))
                quizzes = [q for q in q_by_sub.get(sid, []) if q.get('status') != 'draft']
                fin_scores[sid] = final_of(pol, cell, n_cols=len(hw_by_sub.get(sid, [])) + len(quizzes),
                                           quiz_scores=[results[k]['score'] for q in quizzes if (k := f"{q['id']}_{uid}") in results])
            cells[str(sid)] = cell
        # Lịch sử học tập: mọi học phần đã kết thúc của khóa sinh viên
        hist = []
        if not has_old:
            for s in P['past_by_cohort'].get(u.get('cohort'), []):
                sid = s['id']
                r = stable_rng(seed, 'lichsu', uid, sid)
                a = clamp(ab + r.gauss(0, 0.6), 1.5, 10)
                guided = s.get('kieuHoc') == 'huong-dan'
                cell = past_cell(r, a, guided)
                cells[str(sid)] = cell
                hist.append((s['code'], int(s.get('credits') or 0), final_of(P['policies'][str(sid)], cell, guided)))
        if not has_old and cells:
            grades[uid] = cells
        finals[uid] = fin_scores
        cur_rows = [(P['by_id'][sid].get('code'), int(P['by_id'][sid].get('credits') or 0), v) for sid, v in fin_scores.items()]
        earned[uid] = transcript_summary(hist + cur_rows)

        # Học phí học kỳ
        total = 0
        for s in mine:
            cr = int(s.get('credits') or 0)
            pr = min(cr, int(s.get('practiceCredits') or 0))
            total += (cr - pr) * price + pr * pprice
        if price and total and due:
            tuition[uid] = tuition_doc(seed, uid, u, total, due, as_of, P['fin'].get('semester', ''))

        # GPA tích lũy (thang 4): tính từ bảng điểm (môn đã đạt); chưa có môn nào hoàn thành thì để trống
        if earned[uid][1] is not None:
            gpa[uid] = earned[uid][1]

    # Đề tài Đồ án chuyên ngành của khóa năm cuối (đang học)
    advisors = {}
    for uid, u in P['students']:
        if u.get('cohort') != P['final_cohort']:
            continue
        guided = next((P['by_id'][i] for i in (u.get('subjectIds') or []) if P['by_id'].get(i, {}).get('kieuHoc') == 'huong-dan'), None)
        if guided:
            topics[uid] = topics.get(uid) or topic_pool.pop()
            advisors[uid] = P['advisor_of'].get((u.get('classId'), guided['id'])) or (guided.get('teachers') or [''])[0]

    # Khóa đã học xong toàn bộ chương trình: bảng điểm đủ 8 học kỳ, đề tài khóa luận, phiếu xét tốt nghiệp
    al = P['alumni']
    alumni_topics = {}
    if al:
        pool = make_topics(seed + 1, len(al['students']))
        for uid, u in al['students']:
            ab = student_ability(seed, uid)
            cells, hist = {}, []
            for o in al['offerings']:
                r = stable_rng(seed, 'lichsu', uid, o['id'])
                a = clamp(ab + r.gauss(0, 0.6), 1.5, 10)
                guided = o.get('kieuHoc') == 'huong-dan'
                cell = past_cell(r, a, guided)
                cells[str(o['id'])] = cell
                hist.append((o['code'], int(o.get('credits') or 0), final_of(P['policies'][str(o['id'])], cell, guided)))
            grades[uid] = cells
            earned[uid] = transcript_summary(hist)
            if earned[uid][1] is not None:
                gpa[uid] = earned[uid][1]
            alumni_topics[uid] = pool.pop()
            # Công nợ: chỉ sinh viên nợ môn (học phí các học phần đang học lại) và sinh viên bị từ chối vì nợ học phí kỳ trước
            retake = retake_charges(al['offerings'], earned[uid][2], price, pprice)
            app, old = grad_doc(api, P, uid, u, earned[uid], retake, alumni_topics[uid])
            if app:
                grad[uid] = app
            if retake or old:
                tuition[uid] = alumni_tuition_doc(P, u, retake, old, due, app)
    return dict(alumni_topics=alumni_topics, grades=grades, results=results, subs=subs, events=events, tuition=tuition, grad=grad, gpa=gpa,
                topics=topics, advisors=advisors, finals=finals, earned=earned)


def clamp_date(d, lo, hi):
    return max(lo, min(hi, d))


def make_topics(seed, n):
    r = random.Random(seed * 7 + 1)
    pool = list(DA_SPECIAL)
    combos = [(a, p, d, t) for a in DA_ACTIONS for p in DA_PRODUCTS for d in DA_DOMAINS for t in DA_TECHS]
    r.shuffle(combos)
    seen_dom = {}
    for a, p, d, t in combos:
        if len(pool) >= n + 20:
            break
        if seen_dom.get(d, 0) >= max(2, n // len(DA_DOMAINS) + 1):
            continue           # mỗi lĩnh vực chỉ vài đề để danh sách đa dạng
        seen_dom[d] = seen_dom.get(d, 0) + 1
        pool.append(f'{a} {p} {d} sử dụng {t}')
    r.shuffle(pool)
    return pool


def quiz_result(api, quiz, key, uid, ability, r):
    """Câu trả lời giả lập: mỗi câu đúng với xác suất theo năng lực; chấm bằng đúng hàm của máy chủ."""
    ca = key.get('correctAnswers') or {}
    p_ok = clamp(0.18 + ability * 0.08, 0.15, 0.97)
    answers = {}
    for qq in quiz.get('questions') or []:
        qid = str(qq.get('id'))
        if qq.get('type') == 'fill':
            acc = ca.get(qid) or []
            answers[qid] = [(a[0] if r.random() < p_ok and a else 'không biết') for a in acc]
            continue
        opts = [str(a.get('id')) for a in qq.get('answers') or [] if isinstance(a, dict)]
        want = [str(x) for x in ca.get(qid, [])]
        if r.random() < p_ok and want:
            answers[qid] = want if qq.get('type') != 'single' else want[:1]
        else:
            wrong = [o for o in opts if [o] != want] or opts
            answers[qid] = [r.choice(wrong)] if wrong else []
    norm, correct, total, score = api.grade_quiz(quiz, key, answers)
    sub = pdate(quiz['dueDate']) - timedelta(days=r.randint(0, 6))
    return {'uid': uid, 'quizId': quiz['id'], 'subjectId': quiz.get('subjectId'), 'answers': norm, 'score': score,
            'correct': correct, 'total': total,
            'submittedAt': f'{iso(sub)}T{r.randint(1, 14):02d}:{r.randint(0, 59):02d}:{r.randint(0, 59):02d}Z'}


def tuition_doc(seed, uid, u, total, due, as_of, semester):
    r = stable_rng(seed, 'hocphi', uid)
    x = r.random()
    discount = 0
    note_disc = ''
    if r.random() < 0.06:
        pct = r.choice([25, 50, 50, 100])
        discount = total * pct // 100
        note_disc = {25: 'Miễn giảm 25% – sinh viên có hoàn cảnh khó khăn', 50: 'Miễn giảm 50% – con thương binh / hộ cận nghèo',
                     100: 'Miễn 100% – sinh viên thuộc hộ nghèo'}[pct]
    need = max(0, total - discount)
    win_start, win_end = date(due.year, 10, 15), min(due, as_of)
    span = max(1, (win_end - win_start).days)

    def pay(amount, d):
        method = 'Chuyển khoản' if r.random() < 0.82 else 'Tiền mặt'
        return {'amount': int(amount), 'date': iso(d), 'method': method, 'note': '' if method == 'Chuyển khoản' else 'Nộp tại Phòng Tài chính',
                'at': f'{iso(d)}T{r.randint(1, 9):02d}:{r.randint(0, 59):02d}:00.000Z'}

    payments, notices = [], []
    if need == 0:
        pass
    elif x < 0.74:                                           # nộp đủ (một hoặc hai lần)
        if r.random() < 0.25 and span > 20:
            d1 = win_start + timedelta(days=r.randint(0, span // 2))
            first = round(need * r.choice([0.4, 0.5, 0.6]) / 100000) * 100000
            payments = [pay(first, d1), pay(need - first, d1 + timedelta(days=r.randint(7, max(8, (win_end - d1).days))))]
            payments[-1]['date'] = iso(min(pdate(payments[-1]['date']), win_end))
        else:
            payments = [pay(need, win_start + timedelta(days=r.randint(0, span)))]
    elif x < 0.88:                                           # nộp một phần
        part = round(need * r.choice([0.3, 0.5, 0.6, 0.7]) / 100000) * 100000
        payments = [pay(part, win_start + timedelta(days=r.randint(0, span)))]
    # còn lại: chưa nộp
    paid = sum(p['amount'] for p in payments)
    if paid < need:
        for d, txt in ((due - timedelta(days=14), 'Nhắc nộp học phí'), (due + timedelta(days=1), 'Thông báo quá hạn học phí')):
            if d <= as_of:
                notices.append({'at': iso(d), 'message': f'{txt} {semester}: {u.get("name", "")} còn nợ {need - paid:,} đ. Hạn nộp: {due.strftime("%d/%m/%Y")}.'.replace(',', '.')})
    doc = {'payments': payments, 'discount': int(discount), 'studentName': u.get('name', ''), 'username': u.get('username', ''), 'seed': TAG}
    if note_disc:
        doc['discountNote'] = note_disc
    if notices:
        doc['notices'] = notices
    return doc


def vnd(n):
    return f'{int(n):,}'.replace(',', '.')


def retake_charges(offerings, failed, price, pprice):
    """Học phí học lại các học phần chưa đạt (đăng ký học lại ở học kỳ hiện tại), tính theo đơn giá hiện hành."""
    out, seen = [], set()
    for o in offerings:
        if not price or o.get('code') not in failed or o['code'] in seen:
            continue
        seen.add(o['code'])
        cr = int(o.get('credits') or 0)
        pr = min(cr, int(o.get('practiceCredits') or 0))
        out.append({'kind': 'hoc-lai', 'code': o['code'], 'name': o.get('name', ''), 'credits': cr, 'theory': cr - pr, 'practice': pr,
                    'amount': (cr - pr) * price + pr * pprice, 'note': 'Đăng ký học lại học phần chưa đạt'})
    return out


def alumni_tuition_doc(P, u, retake, old, due, app):
    """Học phí của sinh viên đã học xong: chưa nộp khoản nào, toàn bộ là công nợ."""
    sem = P['fin'].get('semester', '')
    notices = []
    if retake and due and due - timedelta(days=14) <= P['as_of']:
        notices.append({'at': iso(due - timedelta(days=14)),
                        'message': f"Nhắc nộp học phí học lại {sem}: {u.get('name', '')} đăng ký học lại "
                                   f"{', '.join(c['code'] for c in retake)}, còn nợ {vnd(sum(c['amount'] for c in retake))} đ. "
                                   f"Hạn nộp: {due.strftime('%d/%m/%Y')}."})
    if old:
        notices.append({'at': ((app or {}).get('reviewedAt') or iso(P['as_of']))[:10],
                        'message': f"Thông báo công nợ: {u.get('name', '')} còn nợ {old['name'][0].lower() + old['name'][1:]} "
                                   f"{vnd(old['amount'])} đ, nên phiếu xét tốt nghiệp đợt này bị từ chối. "
                                   'Nộp tại Phòng Tài chính hoặc chuyển khoản.'})
    doc = {'payments': [], 'discount': 0, 'charges': retake + ([old] if old else []), 'studentName': u.get('name', ''),
           'username': u.get('username', ''), 'seed': TAG}
    if notices:
        doc['notices'] = notices
    return doc


def grad_rank(g):
    return 'Xuất sắc' if g >= 3.6 else 'Giỏi' if g >= 3.2 else 'Khá' if g >= 2.5 else 'Trung bình'


def grad_doc(api, P, uid, u, earned, retake, topic):
    """Phiếu xét tốt nghiệp của sinh viên đã học xong chương trình: tín chỉ tích lũy và GPA lấy đúng từ bảng điểm
    (như trang Bảng điểm). Nợ môn, thiếu chứng chỉ, GPA < 2,00 thì chưa đủ điều kiện; một số sinh viên đủ mọi điều kiện khác
    nhưng còn nợ học phí học kỳ cuối nên bị từ chối. Trả về (phiếu, khoản nợ kỳ trước hoặc None)."""
    seed, as_of = P['seed'], P['as_of']
    r = stable_rng(seed, 'totnghiep', uid)
    if r.random() > 0.92:
        return None, None                                    # ~8% chưa nộp phiếu
    credits, gpa, failed = earned
    if gpa is None:
        return None, None
    g = float(gpa)
    certs = {'english': r.random() < 0.72, 'it': r.random() < 0.88, 'gdqp': r.random() < 0.98, 'gdtc': r.random() < 0.98}
    certs = {k: v for k, v in certs.items() if v}
    price = int(P['fin'].get('pricePerCredit') or 0)
    retake_amt = sum(c['amount'] for c in retake)
    old = None
    rd = stable_rng(seed, 'nocu', uid)                       # dãy ngẫu nhiên riêng: không làm đổi các phiếu đã có
    if price and rd.random() < 0.12:                         # ~12% còn nợ học phí học kỳ cuối (chỉ giữ khi đủ mọi điều kiện khác)
        offs = P['alumni']['offerings']
        last = max(((o.get('namHoc') or ''), int(o.get('ky') or 0)) for o in offs)
        cr = sum(int(o.get('credits') or 0) for o in offs if ((o.get('namHoc') or ''), int(o.get('ky') or 0)) == last)
        amt = round(cr * price * rd.choice([0.3, 0.5, 0.6, 1.0]) / 100000) * 100000
        if amt:
            old = {'kind': 'no-cu', 'name': f'Học phí học kỳ {last[1]} năm học {last[0]}', 'amount': amt,
                   'note': f'Chuyển từ học kỳ {last[1]} năm học {last[0]}'}
    req = P['required']
    self_check = [{'label': 'GPA tích lũy ≥ 2.00', 'ok': g >= 2.0},
                  {'label': f'Tích lũy đủ {req} tín chỉ theo CTĐT', 'ok': credits >= req if req else None},
                  {'label': 'Không còn nợ học phí', 'ok': None},
                  {'label': 'Chuẩn đầu ra ngoại ngữ', 'ok': 'english' in certs},
                  {'label': 'Chuẩn đầu ra tin học', 'ok': 'it' in certs},
                  {'label': 'Chứng chỉ Giáo dục quốc phòng – an ninh', 'ok': 'gdqp' in certs},
                  {'label': 'Chứng chỉ Giáo dục thể chất', 'ok': 'gdtc' in certs}]
    sub_day = min(as_of, date(as_of.year, 11, 2) + timedelta(days=r.randint(0, 20)))
    sub_at = f'{iso(sub_day)}T{r.randint(1, 10):02d}:{r.randint(0, 59):02d}:00.000Z'
    status, review = 'submitted', ''
    missing = [lbl for k, lbl in (('english', 'chuẩn đầu ra ngoại ngữ'), ('it', 'chuẩn đầu ra tin học'),
                                   ('gdqp', 'chứng chỉ GDQP–AN'), ('gdtc', 'chứng chỉ GDTC')) if k not in certs]
    reviewed = r.random() < 0.75
    sem = P['fin'].get('semester') or 'học kỳ này'
    relearn = (f"Đang học lại {', '.join(c['code'] for c in retake)} ở {sem} (học phí học lại {vnd(retake_amt)} đ)"
               if retake else 'Đăng ký học lại các học phần này')
    if not (reviewed and g >= 2.0 and not failed and not missing):
        old = None                                           # nợ học phí kỳ trước chỉ có ở phiếu bị từ chối vì học phí
    if reviewed:
        if g < 2.0:
            status, review = 'rejected', (f'GPA tích lũy {gpa} dưới 2.00 nên chưa đủ điều kiện tốt nghiệp. '
                                          + (f'{relearn}; đăng ký học cải thiện thêm ở học kỳ 2.' if failed else 'Đăng ký học cải thiện ở học kỳ 2.'))
        elif failed:
            status, review = 'needsFix', (f"Còn nợ học phần {', '.join(failed)} (điểm dưới 4,0), tích lũy {credits}/{req} tín chỉ. "
                                          f'{relearn}; nộp lại phiếu khi có điểm đạt.')
        elif missing:
            status, review = 'needsFix', 'Bổ sung ' + ', '.join(missing) + ' trước ngày 15/12/2026 để được xét trong đợt.'
        elif old:
            status, review = 'rejected', (f"Còn nợ {old['name'][0].lower() + old['name'][1:]}: {vnd(old['amount'])} đ nên chưa được xét "
                                          'tốt nghiệp đợt này. Hoàn thành học phí tại Phòng Tài chính rồi nộp phiếu ở đợt xét sau.')
        else:
            status, review = 'approved', (f'Đủ điều kiện công nhận tốt nghiệp: tích lũy {credits}/{req} tín chỉ, GPA {gpa}, '
                                          f'xếp loại {grad_rank(g)}. Dự kiến trao bằng cuối tháng 12/2026.')
    doc = {'name': u.get('name', ''), 'studentId': u.get('studentId', ''), 'className': u.get('className') or u.get('classId', ''),
           'major': 'Công nghệ thông tin', 'faculty': 'Công nghệ thông tin', 'email': '', 'phone': u.get('phone', ''),
           'gpa': gpa, 'credits': credits, 'round': f'Đợt 2 năm {as_of.year} (tháng 12/{as_of.year})', 'thesisTitle': topic,
           'certs': certs, 'evidence': '', 'note': '', 'pledge': True, 'status': status, 'selfCheck': self_check,
           'submittedAt': sub_at, 'uid': uid, 'seed': TAG}
    if reviewed:
        rv = min(as_of, sub_day + timedelta(days=r.randint(2, 9)))
        doc.update({'review': review, 'reviewedBy': 'Phòng Đào tạo', 'reviewedAt': f'{iso(rv)}T09:{r.randint(0, 59):02d}:00.000Z'})
    if price:
        next(x for x in self_check if x['label'] == 'Không còn nợ học phí')['ok'] = not (retake_amt or old)
    return doc, old


def topics_csv(P, S):
    """Danh sách đề tài đồ án (CSV, UTF-8 có BOM để Excel đọc đúng tiếng Việt)."""
    rows = []
    defense = next(iter(P.get('defense', {}).values()), None)
    for uid, u in sorted(P['students'], key=lambda x: (x[1].get('classId', ''), x[1].get('studentId', ''))):
        if uid not in S['topics'] or u.get('cohort') != P['final_cohort']:
            continue
        sc = next((v for sid, v in S['finals'].get(uid, {}).items() if P['by_id'][sid].get('kieuHoc') == 'huong-dan'), None)
        rows.append([u.get('studentId', ''), u.get('name', ''), u.get('classId', ''), S['topics'][uid], S['advisors'].get(uid, ''),
                     defense.strftime('%d/%m/%Y') if defense else '', '' if sc is None else f'{sc:.1f}'.replace('.', ',')])
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['STT', 'MSSV', 'Họ và tên', 'Lớp', 'Tên đề tài', 'Giáo viên hướng dẫn', 'Ngày bảo vệ', 'Điểm'])
    for i, row in enumerate(rows, 1):
        w.writerow([i] + row)
    return '﻿' + buf.getvalue(), len(rows)


# ── Ghi / gỡ ───────────────────────────────────────────────────────────────────────────────────
def write_all(api, P, S, data_dir):
    con = api.db()
    meta = {'at': time.time(), 'asOf': iso(P['as_of']), 'ckAsOf': iso(P['ck_as_of']), 'seed': P['seed'], 'grades': [], 'results': [], 'tuition': [], 'grad': [],
            'policies': [], 'subs': {}, 'events': {}, 'gpa': {}, 'files': []}
    shared = api.doc_get('sharedData', 'global') or {}
    # Tệp danh sách đề tài cho học phần đồ án
    csv_text, n_topics = topics_csv(P, S)
    guided = [s for s in P['cur'] if s.get('kieuHoc') == 'huong-dan']
    mats = []
    if guided and n_topics:
        os.makedirs(api.UPLOAD_DIR, exist_ok=True)
        cohort = P['final_cohort'] or ''
        name = f'{secrets.token_hex(8)}_Danh_sach_de_tai_Do_an_chuyen_nganh_K{cohort[2:4]}.csv'
        with open(os.path.join(api.UPLOAD_DIR, name), 'w', encoding='utf-8', newline='') as f:
            f.write(csv_text)
        meta['files'].append(name)
        for i, s in enumerate(guided):
            mats.append({'id': MAT_BASE + i, 'subjectId': s['id'], 'title': f'Danh sách đề tài Đồ án chuyên ngành – khóa {cohort}',
                         'type': 'khac', 'description': f'{n_topics} đề tài, giáo viên hướng dẫn, ngày bảo vệ và điểm (tệp CSV, mở bằng Excel)',
                         'url': f'/uploads/{name}', 'uploadedBy': 'Phòng Đào tạo', 'uploadedAt': iso(min(P['as_of'], P['t_start'] + timedelta(weeks=3))),
                         'fileName': name.split('_', 1)[1], 'size': len(csv_text.encode('utf-8')), 'seed': TAG})
    meta['sharedKeysNew'] = [k for k in ('homeworks', 'deadlines', 'materials', 'grades') if k not in shared]
    shared['homeworks'] = list(shared.get('homeworks') or []) + P['homeworks']
    shared['deadlines'] = list(shared.get('deadlines') or []) + P['deadlines']
    shared['materials'] = list(shared.get('materials') or []) + mats
    al = P['alumni']
    if al:
        shared['subjects'] = list(shared.get('subjects') or []) + al['offerings']
    grades = dict(shared.get('grades') or {})
    for uid, cells in S['grades'].items():
        grades[uid] = cells
        meta['grades'].append(uid)
    shared['grades'] = grades
    size = len(json.dumps(shared, ensure_ascii=False).encode())
    if size > SHARED_LIMIT:
        sys.exit(f'sharedData/global sẽ thành {size / 1e6:.2f} MB, vượt ngưỡng an toàn {SHARED_LIMIT / 1e6:.1f} MB. Không ghi gì.')

    acc_rows = []
    if al:                                               # tài khoản khóa đã học xong: mật khẩu mặc định như seed_curriculum (student123)
        import seed_curriculum as sc
        from concurrent.futures import ProcessPoolExecutor
        salts = [secrets.token_hex(16) for _ in al['students']]
        with ProcessPoolExecutor(min(os.cpu_count() or 2, 8)) as ex:
            hashes = list(ex.map(sc._pbkdf2, [('student123', x) for x in salts], chunksize=16))
        assert api.hash_pw('student123', salts[0]) == hashes[0], 'thuật toán băm của máy chủ đã đổi'
        acc_rows = [(uid, u['username'], salt, hsh, u['createdAt']) for (uid, u), salt, hsh in zip(al['students'], salts, hashes)]
        meta['alumni'] = {'khoa': al['khoa'], 'uids': [uid for uid, _ in al['students']],
                          'subjects': [o['id'] for o in al['offerings']], 'classes': [c['id'] for c in al['classes']]}

    con.execute('BEGIN')
    try:
        api.doc_put('sharedData', 'global', shared)
        if al:
            con.executemany('INSERT INTO accounts VALUES (?,?,?,?,?)', acc_rows)
            for uid, u in al['students']:
                api.doc_put('user', uid, u)
                prof = {'name': u['name'], 'email': '', 'phone': '', 'studentId': u['studentId'], 'faculty': 'Công nghệ thông tin',
                        'major': 'Công nghệ thông tin', 'className': u['className'], 'cohort': u['cohort'],
                        'semester': f"Đã học xong chương trình (khóa {u['cohort']})", 'gpa': S['gpa'].get(uid, '')}
                api.doc_put('userData', uid, {'profile': prof, 'seed': TAG})
            for c in al['classes']:
                api.doc_put('classes', c['id'], c)
        for sid, pol in P['policies'].items():
            if not api.doc_get('gradingPolicies', sid):
                api.doc_put('gradingPolicies', sid, pol)
                meta['policies'].append(sid)
        for rid, res in S['results'].items():
            cur = con.execute('INSERT OR IGNORE INTO docs VALUES (?,?,?)', ('quizResults', rid, json.dumps(res, ensure_ascii=False)))
            if cur.rowcount:
                meta['results'].append(rid)
        for uid, doc in S['tuition'].items():
            if not api.doc_get('tuition', uid):
                api.doc_put('tuition', uid, doc)
                meta['tuition'].append(uid)
        for uid, doc in S['grad'].items():
            if not api.doc_get('graduationApps', uid):
                api.doc_put('graduationApps', uid, doc)
                meta['grad'].append(uid)
        names = {uid: u for uid, u in P['students']}
        touched = set(S['subs']) | set(S['gpa'])
        for uid in touched:
            ud = api.doc_get('userData', uid) or {}
            changed = False
            hs = dict(ud.get('homeworkSubs') or {})
            added = [k for k, v in S['subs'].get(uid, {}).items() if k not in hs]
            for k in added:
                hs[k] = S['subs'][uid][k]
            if added:
                if 'homeworkSubs' not in ud:
                    meta.setdefault('subsKeyNew', []).append(uid)
                ud['homeworkSubs'] = hs
                meta['subs'][uid] = added
                changed = True
            prof = dict(ud.get('profile') or {})
            if uid in S['gpa'] and not str(prof.get('gpa') or '').strip():
                prof['gpa'] = S['gpa'][uid]
                ud['profile'] = prof
                meta['gpa'][uid] = S['gpa'][uid]
                changed = True
            if changed:
                api.doc_put('userData', uid, ud)
        for uid, evs in S['events'].items():
            act = api.doc_get('activities', uid) or {'uid': uid, 'name': names[uid].get('name', ''), 'username': names[uid].get('username', ''), 'events': []}
            merged = list(act.get('events') or []) + sorted(evs, key=lambda e: e.get('at', ''))
            if len(merged) > api.ACTIVITY_MAX_EVENTS:
                continue
            act['events'] = merged
            api.doc_put('activities', uid, act)
            meta['events'][uid] = [ev_hash(uid, e) for e in evs]
        meta['homeworks'] = [h['id'] for h in P['homeworks']]
        meta['deadlines'] = [d['id'] for d in P['deadlines']]
        meta['materials'] = [m['id'] for m in mats]
        api.doc_put('meta', META_ID, meta)
        con.execute('COMMIT')
    except BaseException:
        con.execute('ROLLBACK')
        for name in meta['files']:
            try:
                os.remove(os.path.join(api.UPLOAD_DIR, name))
            except OSError:
                pass
        raise
    return size, meta


def purge(api):
    con = api.db()
    meta = api.doc_get('meta', META_ID)
    if not meta:
        print('Không có dữ liệu do seed_semester tạo (thiếu meta).')
        return
    con.execute('BEGIN')
    shared = api.doc_get('sharedData', 'global') or {}
    for k in ('homeworks', 'deadlines', 'materials', 'subjects'):
        if isinstance(shared.get(k), list):
            shared[k] = [x for x in shared[k] if not (isinstance(x, dict) and x.get('seed') == TAG)]
            if not shared[k] and k in meta.get('sharedKeysNew', []):
                shared.pop(k)
    g = shared.get('grades')
    if isinstance(g, dict):
        for uid in meta.get('grades', []):
            g.pop(uid, None)
        if not g and 'grades' in meta.get('sharedKeysNew', []):
            shared.pop('grades', None)
    api.doc_put('sharedData', 'global', shared)
    for sid in meta.get('policies', []):
        d = api.doc_get('gradingPolicies', sid)
        if d and d.get('seed') == TAG:
            con.execute("DELETE FROM docs WHERE col='gradingPolicies' AND id=?", (sid,))
    con.executemany("DELETE FROM docs WHERE col='quizResults' AND id=?", [(r,) for r in meta.get('results', [])])
    for col, key in (('tuition', 'tuition'), ('graduationApps', 'grad')):
        for uid in meta.get(key, []):
            d = api.doc_get(col, uid)
            if d and d.get('seed') == TAG:
                con.execute('DELETE FROM docs WHERE col=? AND id=?', (col, uid))
    for uid in set(meta.get('subs', {})) | set(meta.get('gpa', {})):
        ud = api.doc_get('userData', uid)
        if not ud:
            continue
        hs = ud.get('homeworkSubs') or {}
        for k in meta.get('subs', {}).get(uid, []):
            hs.pop(k, None)
        if uid in meta.get('subsKeyNew', []) and not hs:
            ud.pop('homeworkSubs', None)
        prof = ud.get('profile') or {}
        if uid in meta.get('gpa', {}) and prof.get('gpa') == meta['gpa'][uid]:
            prof['gpa'] = ''
        api.doc_put('userData', uid, ud)
    for uid, hashes in meta.get('events', {}).items():
        act = api.doc_get('activities', uid)
        if not act:
            continue
        want = set(hashes)
        act['events'] = [e for e in act.get('events') or [] if ev_hash(uid, e) not in want]
        if act['events']:
            api.doc_put('activities', uid, act)
        else:
            con.execute("DELETE FROM docs WHERE col='activities' AND id=?", (uid,))
    al = meta.get('alumni') or {}
    uids = al.get('uids', [])
    if uids:                                             # khóa đã học xong: tài khoản và mọi thứ gắn với tài khoản
        q = [(u,) for u in uids]
        for table in ('accounts', 'sessions', 'contact_email', 'codes', 'submission_files'):
            con.executemany(f'DELETE FROM {table} WHERE uid=?', q)
        con.executemany('DELETE FROM docs WHERE id=?', q)
        con.executemany("DELETE FROM docs WHERE col='quizResults' AND id LIKE ?", [(f'%{u}',) for u in uids])
        con.executemany("DELETE FROM chat WHERE thread=?", q)
    for cid in al.get('classes', []):
        d = api.doc_get('classes', cid)
        if d and d.get('seed') == TAG:
            con.execute("DELETE FROM docs WHERE col='classes' AND id=?", (cid,))
    con.execute("DELETE FROM docs WHERE col='meta' AND id=?", (META_ID,))
    con.execute('COMMIT')
    for name in meta.get('files', []):
        try:
            os.remove(os.path.join(api.UPLOAD_DIR, name))
        except OSError:
            pass
    print(f"Đã gỡ: {len(meta.get('grades', []))} bảng điểm, {len(meta.get('results', []))} kết quả trắc nghiệm, "
          f"{len(meta.get('tuition', []))} học phí, {len(meta.get('grad', []))} phiếu tốt nghiệp, "
          f"{len(meta.get('homeworks', []))} bài tập, {len(meta.get('deadlines', []))} deadline.")


def summarize(P, S, size=None):
    from collections import Counter
    print(f"Học kỳ: {P['t_start']:%d/%m/%Y} – {P['t_end']:%d/%m/%Y}; số liệu tính đến {P['as_of']:%d/%m/%Y}; "
          f"điểm cuối kỳ có cho buổi thi đến {P['ck_as_of']:%d/%m/%Y}")
    print(f"Học phần đang học: {len(P['cur'])}; sinh viên: {len(P['students'])} (khóa năm cuối {P['final_cohort']})")
    print(f"Bài tập: {len(P['homeworks'])}; deadline: {len(P['deadlines'])}; quy chế điểm: {len(P['policies'])}")
    print(f"Bảng điểm mới: {len(S['grades'])} sinh viên, {sum(len(c) for c in S['grades'].values())} môn; "
          f"kết quả trắc nghiệm: {len(S['results'])} lượt / {len(P['quizzes'])} đề đã đến hạn")
    allf = [v for f in S['finals'].values() for v in f.values() if v is not None]
    if allf:
        bands = Counter('A (≥8,5)' if v >= 8.5 else 'B (7–8,4)' if v >= 7 else 'C (5,5–6,9)' if v >= 5.5 else 'D (4–5,4)' if v >= 4 else 'F (<4)' for v in allf)
        print(f"Điểm tổng kết môn: {len(allf)} kết quả, trung bình {sum(allf) / len(allf):.2f}; " + ', '.join(f'{k}: {bands[k]}' for k in sorted(bands)))
    past_n = sum(len(v) for v in P['past_by_cohort'].values())
    ea = [e for e in S['earned'].values() if e[1] is not None]
    if ea:
        print(f"Lịch sử học tập: {past_n} học phần đã kết thúc; {len(ea)} sinh viên có GPA tích lũy, "
              f"tín chỉ tích lũy {min(e[0] for e in ea)}–{max(e[0] for e in ea)}, {sum(1 for e in ea if e[2])} sinh viên còn nợ môn")
    st = Counter()
    for uid, d in S['tuition'].items():
        if d.get('charges'):
            st['học lại (chưa nộp)' if any(c['kind'] == 'hoc-lai' for c in d['charges']) else 'nợ kỳ trước'] += 1
            continue
        paid = sum(p['amount'] for p in d['payments'])
        st['nộp đủ' if not d.get('notices') else 'nộp một phần' if paid else 'chưa nộp'] += 1
    print('Học phí: ' + ', '.join(f'{k} {v}' for k, v in st.items() if v) + f"; miễn giảm {sum(1 for d in S['tuition'].values() if d['discount'])}")
    gs = Counter(d['status'] for d in S['grad'].values())
    if P['alumni']:
        al = P['alumni']
        ae = [S['earned'][u] for u, _ in al['students']]
        print(f"Khóa đã học xong {al['khoa']}: {len(al['students'])} sinh viên, {len(al['classes'])} lớp "
              f"({', '.join(str(c['size']) for c in al['classes'])}), {len(al['offerings'])} học phần; "
              f"đủ {P['required']} TC: {sum(1 for e in ae if e[0] >= P['required'])}, còn nợ môn: {sum(1 for e in ae if e[2])}")
    print(f"Phiếu xét tốt nghiệp: {len(S['grad'])} – " + ', '.join(f'{k} {v}' for k, v in gs.items()))
    print(f"Đề tài đồ án: {len(S['topics'])}")
    if size:
        print(f'sharedData/global sau khi nạp: {size / 1e6:.2f} MB')


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--data-dir', required=True, help='thư mục dữ liệu của máy chủ (STUDYTASK_DATA), chứa studytask.db')
    p.add_argument('--as-of', help='ngày chốt số liệu YYYY-MM-DD (mặc định 31/12 của năm học hiện tại)')
    p.add_argument('--ck-as-of', help='điểm thi cuối kỳ / bảo vệ đồ án chỉ có cho buổi thi đến ngày này '
                   '(mặc định hôm nay: chưa thi thì chưa có điểm, dù điểm quá trình tính đến --as-of)')
    p.add_argument('--alumni', type=int, default=ALUMNI_DEFAULT,
                   help=f'số sinh viên khóa đã học xong toàn bộ chương trình, nộp phiếu xét tốt nghiệp (mặc định {ALUMNI_DEFAULT}; 0 = không tạo)')
    p.add_argument('--seed', type=int, default=20261126, help='hạt giống ngẫu nhiên (cùng hạt giống → cùng số liệu)')
    p.add_argument('--dry-run', action='store_true', help='chỉ in thống kê, không ghi gì')
    p.add_argument('--purge', action='store_true', help='gỡ đúng dữ liệu script đã thêm rồi thoát')
    p.add_argument('--replace', action='store_true', help='gỡ bản cũ rồi nạp lại')
    a = p.parse_args(argv)
    data_dir = os.path.abspath(a.data_dir)
    if not os.path.isfile(os.path.join(data_dir, 'studytask.db')):
        sys.exit(f'Không thấy {os.path.join(data_dir, "studytask.db")}.')
    os.environ['STUDYTASK_DATA'] = data_dir
    sys.path.insert(0, SERVER_DIR)
    import studytask_api as api

    if a.purge or a.replace:
        purge(api)
        if a.purge:
            return 0
    if api.doc_get('meta', META_ID) and not a.dry_run:
        sys.exit('CSDL đã có dữ liệu do seed_semester tạo. Dùng --replace để nạp lại hoặc --purge để gỡ.')
    today = date.today()
    as_of = pdate(a.as_of) if a.as_of else date(today.year if today.month >= 8 else today.year - 1, 12, 31)
    ck_as_of = pdate(a.ck_as_of) if a.ck_as_of else min(as_of, today)
    P = build(api, a.seed, as_of, ck_as_of, a.alumni)
    S = simulate(api, P)
    if a.dry_run:
        summarize(P, S)
        print('\n(--dry-run: chưa ghi gì)')
        return 0
    size, _ = write_all(api, P, S, data_dir)
    summarize(P, S, size)
    print('\nXong. Gỡ bằng: --purge')
    return 0


if __name__ == '__main__':
    sys.exit(main())
