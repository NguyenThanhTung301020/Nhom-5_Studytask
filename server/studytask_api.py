#!/usr/bin/env python3
"""StudyTask API – thay thế Firebase Auth + Firestore bằng SQLite trên server.

Chạy:       python3 studytask_api.py serve
Tạo user:   python3 studytask_api.py create-user USERNAME PASSWORD ROLE "Tên"
Đặt mật khẩu: python3 studytask_api.py set-password USERNAME PASSWORD
Cấu hình mail: python3 studytask_api.py mail-config SMTP_HOST PORT USER "StudyTask <mail@domain>"
Thử gửi mail:  python3 studytask_api.py mail-test EMAIL_NHAN
Xóa user:   python3 studytask_api.py delete-user USERNAME

Biến môi trường: STUDYTASK_DATA (mặc định /var/lib/studytask), STUDYTASK_PORT (8787).
Phân quyền được chuyển từ firestore.rules (xem hàm can()).
"""
import hashlib, hmac, html, json, math, os, queue, re, secrets, smtplib, sqlite3, sys, threading, time, unicodedata
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, unquote, quote

DATA_DIR   = os.environ.get('STUDYTASK_DATA', '/var/lib/studytask')
UPLOAD_DIR = os.path.join(DATA_DIR, 'uploads')
LIBRARY_DIR = os.path.join(DATA_DIR, 'library')      # kho sách điện tử: books/<mã>.pdf (chỉ tải qua API sau khi đăng nhập); bìa ở uploads/library/<mã>.jpg
DB_PATH    = os.path.join(DATA_DIR, 'studytask.db')
PORT       = int(os.environ.get('STUDYTASK_PORT', '8787'))
SESSION_TTL = 30 * 24 * 3600
MAX_JSON    = 5 * 1024 * 1024
MAX_UPLOAD  = 25 * 1024 * 1024
UPLOAD_EXTS = {'jpg', 'jpeg', 'png', 'gif', 'webp', 'pdf', 'doc', 'docx', 'ppt', 'pptx',
               'xls', 'xlsx', 'txt', 'zip', 'rar', '7z', 'mp4', 'mp3'}
STAFF = ('admin', 'teacher', 'training')
MAX_SUBMIT = 15 * 1024 * 1024
SUBMIT_DEFAULT = ['pdf', 'doc', 'docx', 'txt', 'zip', 'jpg', 'jpeg', 'png']          # khi giáo viên chưa chọn định dạng
SUBMIT_EXTS = UPLOAD_EXTS - {'mp4', 'mp3'}
GRAD_EXTS = {'pdf', 'jpg', 'jpeg', 'png'}       # minh chứng xét tốt nghiệp sinh viên tải lên: file nhẹ, đúng định dạng
MAX_GRAD_FILE = 3 * 1024 * 1024
GRAD_FILES_MAX = 10                              # số file minh chứng tối đa mỗi sinh viên
NOTICE_EXTS = {'pdf', 'doc', 'docx', 'xls', 'xlsx', 'jpg', 'jpeg', 'png'}   # công văn, minh chứng đính kèm Tin tức/Biểu mẫu
MAX_NOTICE_FILE = 10 * 1024 * 1024
NOTICE_FILES_MAX = 5                               # số tệp đính kèm tối đa mỗi tin
THESIS_EXTS = {'pdf', 'jpg', 'jpeg', 'png'}     # tệp minh chứng khóa luận (biên bản bảo vệ, bản nộp) do Phòng Đào tạo/Admin tải lên
MAX_THESIS_FILE = 10 * 1024 * 1024
THESIS_FILES_MAX = 5                               # số tệp minh chứng tối đa mỗi khóa luận
THESIS_MEMBERS_MAX = 3                     # số sinh viên tối đa của một đề tài
NOTICE_SCOPES = ('school', 'training', 'finance')  # khớp SCOPES trong utils/notices.js
UNIT_NAMES = {'training': 'Phòng Đào tạo', 'finance': 'Phòng Tài chính'}
UNIT_BOXES = ('admin', 'training', 'finance')   # hộp thư dùng chung của đơn vị; hộp thư giáo viên mang uid của chính giáo viên đó
BOX_NAMES = {'admin': 'Quản trị viên', **UNIT_NAMES}
CHAT_DIR_NAME = 'chat-files'                     # tệp đính kèm tin nhắn: NẰM NGOÀI uploads/ để nginx không phục vụ trực tiếp
CHAT_EXTS = {'jpg', 'jpeg', 'png', 'gif', 'webp', 'pdf', 'doc', 'docx', 'xls', 'xlsx', 'txt', 'zip'}
MAX_CHAT_FILE = 10 * 1024 * 1024
CHAT_FILES_MAX = 5                                # số tệp tối đa mỗi tin nhắn
CHAT_UPLOADS_PER_DAY = 30
CHAT_NAME = re.compile(r'[0-9a-f]{32}\.[a-z0-9]{1,5}')
NOTICE_KEYS = (('news', 'author'), ('forms', 'uploadedBy'))     # (khóa trong sharedData/global, trường ghi đơn vị đăng)
MAGIC = {'pdf': (b'%PDF',), 'docx': (b'PK',), 'xlsx': (b'PK',), 'pptx': (b'PK',), 'zip': (b'PK',), 'rar': (b'Rar!',), '7z': (b'7z\xbc\xaf',),
         'png': (b'\x89PNG',), 'jpg': (b'\xff\xd8',), 'jpeg': (b'\xff\xd8',), 'gif': (b'GIF8',), 'webp': (b'RIFF',),
         'doc': (b'\xd0\xcf\x11\xe0',), 'xls': (b'\xd0\xcf\x11\xe0',), 'ppt': (b'\xd0\xcf\x11\xe0',)}

LIBRARY_ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')     # mã sách (ASCII, do scripts/prepare_library.py đặt)
LIBRARY_FILE = re.compile(r'[a-z0-9-]{1,80}\.pdf')
SUBMISSION_NAME = re.compile(r'[0-9a-f]{16}_[A-Za-z0-9._-]{1,70}\.[a-z0-9]{1,5}')
INLINE_TYPES = {'pdf': 'application/pdf', 'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg',
                'gif': 'image/gif', 'webp': 'image/webp'}

_lock = threading.RLock()
_db = None


def db():
    global _db
    if _db is None:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        _db = sqlite3.connect(DB_PATH, check_same_thread=False, isolation_level=None)
        _db.execute('PRAGMA journal_mode=WAL')
        _db.executescript('''
          CREATE TABLE IF NOT EXISTS accounts (
            uid TEXT PRIMARY KEY, username TEXT UNIQUE NOT NULL COLLATE NOCASE,
            salt TEXT NOT NULL, pwhash TEXT NOT NULL, created_at TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY, uid TEXT NOT NULL, expires REAL NOT NULL);
          CREATE TABLE IF NOT EXISTS docs (
            col TEXT NOT NULL, id TEXT NOT NULL, data TEXT NOT NULL,
            PRIMARY KEY (col, id));
          CREATE TABLE IF NOT EXISTS contact_email (
            uid TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL COLLATE NOCASE, verified_at REAL NOT NULL);
          CREATE TABLE IF NOT EXISTS codes (
            purpose TEXT NOT NULL, uid TEXT NOT NULL, email TEXT NOT NULL, code_hash TEXT NOT NULL,
            expires REAL NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, created REAL NOT NULL,
            PRIMARY KEY (purpose, uid));
          CREATE TABLE IF NOT EXISTS chat (
            id INTEGER PRIMARY KEY AUTOINCREMENT, thread TEXT NOT NULL, sender TEXT NOT NULL,
            from_staff INTEGER NOT NULL, text TEXT NOT NULL, ts REAL NOT NULL, read INTEGER NOT NULL DEFAULT 0);
          CREATE INDEX IF NOT EXISTS chat_thread ON chat(thread, id);
          CREATE TABLE IF NOT EXISTS submission_files (
            stored TEXT PRIMARY KEY, uid TEXT NOT NULL, hw TEXT NOT NULL, created REAL NOT NULL);
          CREATE TABLE IF NOT EXISTS push_subs (
            endpoint TEXT PRIMARY KEY, uid TEXT NOT NULL, p256dh TEXT NOT NULL, auth TEXT NOT NULL,
            session TEXT NOT NULL, ua TEXT NOT NULL DEFAULT '', created REAL NOT NULL);
          CREATE INDEX IF NOT EXISTS push_subs_uid ON push_subs(uid);
          CREATE TABLE IF NOT EXISTS chat_files (
            stored TEXT PRIMARY KEY, uid TEXT NOT NULL, name TEXT NOT NULL, size INTEGER NOT NULL, created REAL NOT NULL, msg INTEGER);
        ''')
        migrate_chat(_db)
        migrate_username(_db)
        try:
            migrate_quizzes(_db)
        except Exception:
            if _db.in_transaction:
                _db.execute('ROLLBACK')
            raise            # không phục vụ khi chưa tách được đáp án; CSDL đã có bản sao lưu .bak-pre-quiz-v3
    return _db


def migrate_chat(conn):
    """Bản cũ chỉ có hộp thư hỗ trợ của Admin → thêm cột `box` (nơi nhận); tin cũ giữ nguyên ở hộp thư 'admin'."""
    if 'box' not in [r[1] for r in conn.execute('PRAGMA table_info(chat)')]:
        conn.execute("ALTER TABLE chat ADD COLUMN box TEXT NOT NULL DEFAULT 'admin'")
    conn.execute('CREATE INDEX IF NOT EXISTS chat_box ON chat(box, thread, id)')


def migrate_username(conn):
    """Bản cũ dùng email làm tên đăng nhập → chuyển sang username (phần trước @), giữ nguyên mật khẩu đã mã hóa."""
    if 'username' in [r[1] for r in conn.execute('PRAGMA table_info(accounts)')]:
        return
    bak = DB_PATH + '.bak-pre-username'
    if not os.path.exists(bak):
        dst = sqlite3.connect(bak)
        conn.backup(dst)
        dst.close()
    used, rows = set(), []
    for uid, email, salt, pw, created in conn.execute('SELECT uid, email, salt, pwhash, created_at FROM accounts').fetchall():
        base = re.sub(r'[^a-z0-9._-]', '', email.split('@')[0].lower()).strip('._-') or 'user'
        if len(base) < 3:
            base = (base + 'user')[:8]
        name, n = base[:32], 1
        while name in used:
            n += 1
            name = f'{base[:28]}{n}'
        used.add(name)
        rows.append((uid, name, salt, pw, created))
    conn.execute('BEGIN')
    conn.execute('ALTER TABLE accounts RENAME TO accounts_old')
    conn.execute('CREATE TABLE accounts (uid TEXT PRIMARY KEY, username TEXT UNIQUE NOT NULL COLLATE NOCASE, '
                 'salt TEXT NOT NULL, pwhash TEXT NOT NULL, created_at TEXT NOT NULL)')
    for uid, name, salt, pw, created in rows:
        conn.execute('INSERT INTO accounts VALUES (?,?,?,?,?)', (uid, name, salt, pw, created))
        r = conn.execute("SELECT data FROM docs WHERE col='user' AND id=?", (uid,)).fetchone()
        if r:
            d = json.loads(r[0])
            d.pop('email', None)
            d['username'] = name
            conn.execute("UPDATE docs SET data=? WHERE col='user' AND id=?", (json.dumps(d, ensure_ascii=False), uid))
    conn.execute('DROP TABLE accounts_old')
    conn.execute('COMMIT')
    sys.stderr.write('MIGRATE tài khoản chuyển sang tên đăng nhập: %s\n' % ', '.join(r[1] for r in rows))


# ── Mật khẩu / phiên ─────────────────────────────────────────────
def hash_pw(password, salt):
    return hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 200_000).hex()


def new_uid():
    return secrets.token_hex(14)


USERNAME_RE = re.compile(r'^[a-z0-9][a-z0-9._-]{2,31}$')


def norm_user(s):
    s = str(s).strip().lower()
    return s[:-len('@studytask.vn')] if s.endswith('@studytask.vn') else s     # tương thích cách đăng nhập cũ


def create_account(username, password, profile):
    username = str(username).strip().lower()
    if not USERNAME_RE.match(username):
        raise ApiError(400, 'bad-username', 'Tên đăng nhập gồm 3–32 ký tự: chữ thường không dấu, số, dấu . _ - (bắt đầu bằng chữ hoặc số).')
    if len(password) < 6:
        raise ApiError(400, 'auth/weak-password', 'Mật khẩu tối thiểu 6 ký tự.')
    salt = secrets.token_hex(16)
    uid = new_uid()
    with _lock:
        try:
            db().execute('INSERT INTO accounts VALUES (?,?,?,?,?)',
                         (uid, username, salt, hash_pw(password, salt), time.strftime('%Y-%m-%d')))
        except sqlite3.IntegrityError:
            raise ApiError(409, 'auth/username-already-in-use', 'Tên đăng nhập đã tồn tại.')
        data = dict(profile)
        data.pop('email', None)
        data['username'] = username
        db().execute('INSERT OR REPLACE INTO docs VALUES (?,?,?)', ('user', uid, json.dumps(data, ensure_ascii=False)))
    return uid


def set_password(uid, password):
    if len(password) < 6:
        raise ApiError(400, 'auth/weak-password', 'Mật khẩu tối thiểu 6 ký tự.')
    salt = secrets.token_hex(16)
    with _lock:
        db().execute('UPDATE accounts SET salt=?, pwhash=? WHERE uid=?', (salt, hash_pw(password, salt), uid))
        db().execute('DELETE FROM sessions WHERE uid=?', (uid,))


def check_login(username, password):
    row = db().execute('SELECT uid, salt, pwhash FROM accounts WHERE username=?', (norm_user(username),)).fetchone()
    fake_salt = '00' * 16
    ok = hmac.compare_digest(hash_pw(password, row[1] if row else fake_salt), row[2] if row else 'x' * 64)
    return row[0] if (row and ok) else None


_attempts = {}   # ip -> [timestamps]


def too_many_attempts(ip):
    now = time.time()
    lst = [t for t in _attempts.get(ip, []) if now - t < 300]
    _attempts[ip] = lst
    return len(lst) >= 10


# ── Tài liệu (thay Firestore) ───────────────────────────────────
def doc_get(col, id_):
    r = db().execute('SELECT data FROM docs WHERE col=? AND id=?', (col, id_)).fetchone()
    return json.loads(r[0]) if r else None


def doc_put(col, id_, data):
    db().execute('INSERT OR REPLACE INTO docs VALUES (?,?,?)', (col, id_, json.dumps(data, ensure_ascii=False)))


def deep_merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def role_of(user):
    p = doc_get('user', user['uid']) if user else None
    return (p or {}).get('role')


LOCKED_ROLES = ('student', 'teacher')     # chỉ được tự sửa email và số điện thoại; còn lại do Admin cấp
PROFILE_SELF_KEYS = {'email', 'phone'}
PHONE_RE = re.compile(r'[0-9+ ().-]{0,20}')


USER_READERS = ('admin', 'teacher', 'training', 'finance')     # vai trò được đọc cả danh sách tài khoản (collection `user`)


def lock_profile(user, old, merged):
    """Sinh viên/giáo viên ghi userData/{uid}: giữ nguyên hồ sơ cũ, chỉ nhận email và số điện thoại mới.
    Họ tên (nếu hồ sơ chưa có) lấy từ tài khoản, không lấy từ client."""
    prof_new = merged.get('profile')
    if not isinstance(prof_new, dict):
        return merged
    fixed = dict((old or {}).get('profile') or {})
    for k in PROFILE_SELF_KEYS:
        if k in prof_new:
            fixed[k] = prof_new[k]
    if not fixed.get('name'):
        fixed['name'] = (doc_get('user', user['uid']) or {}).get('name', '')
    return {**merged, 'profile': fixed}


def profile_ok(user, old, new):
    op_, np_ = (old or {}).get('profile') or {}, (new or {}).get('profile') or {}
    if not isinstance(np_, dict):
        return False
    changed = {k for k in set(op_) | set(np_) if op_.get(k) != np_.get(k)}
    if 'name' in changed and np_.get('name') == (doc_get('user', user['uid']) or {}).get('name'):
        changed.discard('name')           # đồng bộ từ tài khoản, không phải do người dùng sửa
    if not changed <= PROFILE_SELF_KEYS:
        return False
    ph, em = np_.get('phone', ''), np_.get('email', '')
    return (isinstance(ph, str) and PHONE_RE.fullmatch(ph) is not None
            and isinstance(em, str) and (em == '' or EMAIL_RE.fullmatch(em) is not None))


# Nhật ký hoạt động activities/{uid} (V4): chỉ kiểm tra được hình thức, KHÔNG chứng minh được điểm là thật (V3).
ACTIVITY_DOC_KEYS = {'uid', 'name', 'username', 'email', 'events'}
ACTIVITY_EVENT_KEYS = {'type', 'at', 'subjectId', 'refId', 'refTitle', 'score', 'total', 'correct', 'url', 'fileName', 'note'}
ACTIVITY_SCORE_KEYS = {'score', 'total', 'correct'}     # chỉ có trong sự kiện `quiz` do máy chủ ghi khi chấm (V3)
ACTIVITY_TYPES = ('quiz', 'homework', 'material')
ACTIVITY_MAX_EVENTS = 2000
ACTIVITY_REF_MAX = 100          # refId dạng chuỗi tối đa 100 ký tự (mã bài tập, tài liệu, đề)
ACTIVITY_DATE_RE = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')


def is_number(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    return isinstance(v, int) or math.isfinite(v)     # json.loads của Python nhận cả NaN, Infinity


def short_str(d, key, max_len):
    v = d.get(key, '')
    return isinstance(v, str) and len(v) <= max_len


def is_count(d, key):
    v = d.get(key, 0)
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


MAX_TEACHERS_PER_SUBJECT = 3    # một học phần mở chỉ nên có từ 1 đến 3 giáo viên được cấp quyền


def teacher_limit_error(uid, old, new):
    """Admin gán thêm học phần cho giáo viên: mỗi học phần mở có tối đa MAX_TEACHERS_PER_SUBJECT giáo viên.
    Chỉ xét các học phần MỚI thêm vào hồ sơ này (dữ liệu cũ đã vượt trần không chặn việc sửa các trường khác).
    Trả về thông báo lỗi, hoặc None nếu hợp lệ."""
    if new.get('role') != 'teacher' or not isinstance(new.get('subjectIds'), list):
        return None
    added = set(new['subjectIds']) - set((old or {}).get('subjectIds') or [])
    if not added:
        return None
    count = {sid: 0 for sid in added}
    for other, data in db().execute("SELECT id, data FROM docs WHERE col='user'"):
        if other == uid:
            continue
        d = json.loads(data)
        if d.get('role') == 'teacher':
            for sid in set(d.get('subjectIds') or []) & added:
                count[sid] += 1
    full = sorted(sid for sid, n in count.items() if n >= MAX_TEACHERS_PER_SUBJECT)
    if not full:
        return None
    return (f'Học phần {", ".join(str(x) for x in full)} đã có đủ {MAX_TEACHERS_PER_SUBJECT} giáo viên được phân công. '
            f'Mỗi học phần chỉ nên có từ 1 đến {MAX_TEACHERS_PER_SUBJECT} giáo viên: hãy gỡ bớt một giáo viên trước khi gán thêm.')


def teacher_sections(profile):
    """Các lớp học phần (lớp, môn) giáo viên đang dạy: `sections` ∩ `subjectIds`; None nếu hồ sơ chưa phân theo lớp.
    Cùng một môn có thể mở ở nhiều lớp và do nhiều giáo viên đảm nhận, nên chỉ lọc theo môn sẽ lộ dữ liệu của lớp khác."""
    secs = (profile or {}).get('sections')
    if not isinstance(secs, list):
        return None
    ids = profile.get('subjectIds')
    return {(s.get('classId'), s.get('subjectId')) for s in secs
            if isinstance(s, dict) and (not isinstance(ids, list) or s.get('subjectId') in ids)}


def teaches_student(teacher_uid, student_uid):
    """Giáo viên dạy ít nhất một môn của sinh viên.
    Giáo viên đã phân theo lớp (`sections`) và sinh viên có `classId`: phải dạy môn đó đúng ở lớp của sinh viên.
    Hồ sơ cũ chưa có subjectIds được coi là học mọi môn, giống app.js và nhánh nộp bài ở /api/upload."""
    teacher = doc_get('user', teacher_uid) or {}
    mine = teacher.get('subjectIds') or []
    student = doc_get('user', student_uid)
    if not mine or student is None:
        return False
    theirs = student.get('subjectIds')
    secs = teacher_sections(teacher)
    if secs is not None and student.get('classId'):
        return any(c == student['classId'] and (theirs is None or s in theirs) for c, s in secs)
    return theirs is None or any(s in theirs for s in mine)


def valid_activity_event(e):
    if not isinstance(e, dict) or not set(e) <= ACTIVITY_EVENT_KEYS:
        return False
    at, ref, score = e.get('at'), e.get('refId', 0), e.get('score', 0)
    return (e.get('type') in ACTIVITY_TYPES
            and isinstance(at, str) and ACTIVITY_DATE_RE.fullmatch(at) is not None
            and is_number(e.get('subjectId', 0))
            and (is_number(ref) or (isinstance(ref, str) and len(ref) <= ACTIVITY_REF_MAX))
            and short_str(e, 'refTitle', 500) and short_str(e, 'url', 2048)
            and short_str(e, 'fileName', 255) and short_str(e, 'note', 2000)
            and is_number(score) and 0 <= score <= 10
            and is_count(e, 'total') and is_count(e, 'correct')
            and e.get('correct', 0) <= e.get('total', 0))


def activity_write_ok(uid, old, new):
    """Chủ tài khoản chỉ được thêm MỘT sự kiện hợp lệ (loại material hoặc homework, không phải quiz, không mang điểm,
    thuộc môn đang học) vào cuối; phần cũ giữ nguyên, kể cả sự kiện quiz đã có. Ngoại lệ duy nhất: nhật ký đầy thì phần cũ
    được bỏ đúng những sự kiện không phải quiz, cũ nhất, theo trim_activity_events."""
    if not set(new) <= ACTIVITY_DOC_KEYS or new.get('uid', uid) != uid:
        return False
    if not (short_str(new, 'name', 100) and short_str(new, 'username', 254) and short_str(new, 'email', 254)):
        return False
    cur, prev = new.get('events', []), old.get('events', [])
    if not isinstance(cur, list) or not isinstance(prev, list) or len(cur) > ACTIVITY_MAX_EVENTS:
        return False
    # Sự kiện `quiz` do máy chủ ghi khi chấm bài (doc_put, không qua hàm này) nên chủ tài khoản KHÔNG được tự thêm: chặn việc tự ghi điểm (V3, V4).
    # Lỗi 1 V4: sự kiện sinh viên tự ghi cũng không được mang score/total/correct (giao diện chỉ gửi material/homework không có điểm),
    # để không còn dữ liệu điểm nào trong nhật ký do sinh viên tự đặt.
    if cur == prev:
        return True
    last = cur[-1] if len(cur) == len(prev) + 1 and cur[:-1] == prev else None
    # P1 kiểm thử web thật 18/11: nhật ký đầy thì thêm sự kiện mới phải kèm việc bỏ sự kiện KHÔNG phải quiz, cũ nhất
    # (cùng quy tắc trim_activity_events khi máy chủ chấm bài). Trước đây bị từ chối nên hoạt động mới mất lặng lẽ.
    # Chỉ chấp nhận đúng bản cắt do máy chủ tính, nên chủ tài khoản không chọn được sự kiện nào bị bỏ, và quiz không bao giờ bị bỏ.
    if last is None and cur and len(prev) + 1 > ACTIVITY_MAX_EVENTS and cur == trim_activity_events(prev + [cur[-1]]):
        last = cur[-1]
    return (valid_activity_event(last) and last.get('type') != 'quiz'
            and not (set(last) & ACTIVITY_SCORE_KEYS) and studies_subject(uid, last.get('subjectId')))


def studies_subject(uid, subject_id):
    """Sự kiện sinh viên tự ghi phải thuộc môn sinh viên đang học (subjectIds hiện tại trong hồ sơ).
    Sự kiện không ghi môn bị từ chối: giao diện luôn gửi subjectId (xem tài liệu, nộp bài), và không gắn được vào lớp nào.
    Hồ sơ cũ chưa có subjectIds được coi là học mọi môn, giống teaches_student, app.js và /api/upload."""
    if not is_number(subject_id):
        return False
    prof = doc_get('user', uid)
    if prof is None:
        return False
    ids = prof.get('subjectIds')
    return ids is None or (isinstance(ids, list) and subject_id in ids)


def trim_activity_events(events):
    """Giữ nhật ký trong ACTIVITY_MAX_EVENTS khi máy chủ thêm sự kiện quiz lúc chấm bài.
    Trước đây cắt `events[-2000:]` nên nhật ký đầy thì mất luôn điểm quiz cũ mà Bảng điểm đọc.
    Nay chỉ bỏ sự kiện KHÔNG phải quiz, cũ nhất trước; sự kiện quiz luôn được giữ (nếu toàn quiz thì nhật ký có thể vượt giới hạn)."""
    over = len(events) - ACTIVITY_MAX_EVENTS
    if over <= 0:
        return events
    out = []
    for e in events:
        if over > 0 and not (isinstance(e, dict) and e.get('type') == 'quiz'):
            over -= 1
            continue
        out.append(e)
    return out


def project_activities(user, id_, doc):
    """Bản của activities/{id_} mà người này được đọc (lỗi 3 V4). can() chỉ quyết định đọc cả tài liệu hay không;
    giáo viên dạy chung một môn trước đây nhận cả sự kiện của các môn khác. Giáo viên chỉ còn nhận sự kiện có
    `subjectId` thuộc môn mình được phân công; sự kiện không ghi môn không xác định được lớp nên không trả về.
    Chủ tài khoản và Admin nhận đầy đủ. Dữ liệu lưu trong CSDL không bị lọc; chỉ bản trả về.
    Giáo viên không ghi được activities nên không có luồng tải bản đã lọc rồi ghi ngược làm mất sự kiện."""
    if not doc or not user or user['uid'] == id_ or role_of(user) != 'teacher':
        return doc
    mine = (doc_get('user', user['uid']) or {}).get('subjectIds') or []
    evs = doc.get('events')
    keep = [e for e in evs if isinstance(e, dict) and not isinstance(e.get('subjectId'), bool)
            and e.get('subjectId') is not None and e.get('subjectId') in mine] if isinstance(evs, list) else []
    return {**doc, 'events': keep}


def valid_evidence(value):
    """Link minh chứng để trống hoặc là http(s); giao diện đưa giá trị này vào href."""
    return not value or (isinstance(value, str) and re.fullmatch(r'https?://\S+', value.strip(), re.I) is not None)


GRAD_CERT_KEYS = ('english', 'it', 'gdqp', 'gdtc')      # khớp GRAD_CERTS trong utils/constants.js


GRAD_FILE_URL = re.compile(r'/uploads/graduation/([0-9a-f]{16}_[A-Za-z0-9._-]{1,70}\.[a-z0-9]{1,5})')


def _grad_file_ok(url, owner_uid):
    """Đường dẫn file minh chứng do chính sinh viên này tải lên qua /api/upload?purpose=graduation (không dùng file của người khác)."""
    m = GRAD_FILE_URL.fullmatch(url)
    if not m:
        return False
    r = db().execute("SELECT uid FROM submission_files WHERE stored=? AND hw='graduation'", (m.group(1),)).fetchone()
    return bool(r) and (owner_uid is None or r[0] == owner_uid)


# Họ tên, lớp, ngành của phiếu xét tốt nghiệp lấy theo hồ sơ sinh viên (Admin cấp). Phiếu chưa có kết quả thì luôn theo hồ sơ;
# phiếu đã duyệt hoặc từ chối giữ nguyên giá trị lúc xét. Đào tạo không đọc được hồ sơ cá nhân nên máy chủ điền thay.
GRAD_FINAL = ('approved', 'rejected')


def grad_profile(uid):
    """Các trường hồ sơ đang có giá trị: {name, className, major}. Trường hồ sơ để trống thì phiếu giữ giá trị đã khai."""
    prof = (doc_get('userData', uid) or {}).get('profile') or {}
    values = {'name': (doc_get('user', uid) or {}).get('name') or prof.get('name'),
              'className': prof.get('className'), 'major': prof.get('major')}
    return {k: v.strip() for k, v in values.items() if isinstance(v, str) and v.strip()}


def grad_view(uid, doc):
    """Bản trả về khi đọc phiếu; profileFields cho giao diện biết ô nào lấy từ hồ sơ (không lưu vào CSDL)."""
    if doc is None or doc.get('status') in GRAD_FINAL:
        return doc
    values = grad_profile(uid)
    return {**doc, **values, 'profileFields': sorted(values)}


def grad_write(uid, old, new, merged):
    """Chuẩn hóa phiếu trước khi lưu: bỏ profileFields, thay trọn certEvidence, điền lại họ tên, lớp, ngành từ hồ sơ."""
    merged = {k: v for k, v in merged.items() if k != 'profileFields'}
    if isinstance(new.get('certEvidence'), dict):
        merged['certEvidence'] = new['certEvidence']      # merge sâu không xóa được khóa: sinh viên bấm "Gỡ" rồi nộp lại vẫn còn tệp cũ
    if old.get('status') in GRAD_FINAL and merged.get('status') in GRAD_FINAL:
        return merged
    return {**merged, **grad_profile(uid)}


def grad_orphans(uid=None, min_age=0):
    """Tệp minh chứng đã tải lên mà phiếu của chính sinh viên đó không còn dẫn tới (đã gỡ, đã thay, không nộp)."""
    sql, args = "SELECT stored, uid FROM submission_files WHERE hw='graduation' AND created<=?", [time.time() - min_age]
    if uid:
        sql, args = sql + ' AND uid=?', args + [uid]
    apps, out = {}, []
    for stored, owner in db().execute(sql, args).fetchall():
        if owner not in apps:
            apps[owner] = json.dumps(doc_get('graduationApps', owner) or {}, ensure_ascii=False)
        if stored not in apps[owner]:
            out.append((stored, owner))
    return out


def remove_grad_files(stored_names):
    """Xóa dòng ghi nhận rồi xóa tệp trên đĩa. Tên lạ bị bỏ qua để không thoát thư mục."""
    for stored in stored_names:
        db().execute("DELETE FROM submission_files WHERE stored=? AND hw='graduation'", (stored,))
        if SUBMISSION_NAME.fullmatch(stored):
            try:
                os.remove(os.path.join(UPLOAD_DIR, 'graduation', stored))
            except OSError:
                pass


def drop_grad_files(uid):
    """Xóa tài khoản: bỏ phiếu và mọi tệp minh chứng của sinh viên đó."""
    db().execute("DELETE FROM docs WHERE col='graduationApps' AND id=?", (uid,))
    remove_grad_files([r[0] for r in db().execute("SELECT stored FROM submission_files WHERE uid=? AND hw='graduation'", (uid,)).fetchall()])


def valid_cert_evidence(value, owner_uid=None):
    """Minh chứng theo từng chuẩn đầu ra của phiếu xét tốt nghiệp: {khóa chuẩn: link http(s) | file đã tải lên của sinh viên}; giao diện đưa vào href."""
    if value in (None, {}):
        return True
    return (isinstance(value, dict) and set(value) <= set(GRAD_CERT_KEYS) and len(json.dumps(value)) <= 4000
            and all(isinstance(v, str) and len(v) <= 500 and (valid_evidence(v) or _grad_file_ok(v.strip(), owner_uid)) for v in value.values()))


def valid_grad_notices(value):
    """Nhắc sinh viên do Đào tạo/Admin gửi: tối đa 50 mục {at, by, message, link?}; link là http(s)."""
    if value is None:
        return True
    return (isinstance(value, list) and len(value) <= 50 and all(
        isinstance(x, dict) and set(x) <= {'at', 'by', 'message', 'link'} and isinstance(x.get('at'), str) and isinstance(x.get('by', ''), str)
        and isinstance(x.get('message'), str) and 0 < len(x['message'].strip()) <= 600
        and (not x.get('link') or (isinstance(x['link'], str) and len(x['link']) <= 500 and valid_evidence(x['link'])))
        for x in value))


def valid_grad_history(value):
    """Lịch sử thay đổi phiếu (chỉ Đào tạo/Admin ghi): tối đa 100 mục {at, by, changes[]}."""
    if value is None:
        return True
    return (isinstance(value, list) and len(value) <= 100 and all(
        isinstance(x, dict) and set(x) <= {'at', 'by', 'changes'} and isinstance(x.get('at'), str) and isinstance(x.get('by', ''), str)
        and isinstance(x.get('changes'), list) and len(x['changes']) <= 50 and all(isinstance(c, str) and len(c) <= 500 for c in x['changes'])
        for x in value))


def valid_grad_waived(value):
    """Môn Đào tạo công nhận / nhập điểm đối chiếu khi xét tốt nghiệp: tối đa 200 mục {code, name?, credits?, note?, score?}."""
    if value is None:
        return True
    return (isinstance(value, list) and len(value) <= 200 and all(
        isinstance(x, dict) and set(x) <= {'code', 'name', 'credits', 'note', 'score'} and isinstance(x.get('code'), str) and 0 < len(x['code']) <= 40
        and all(isinstance(x.get(k, ''), str) and len(x.get(k, '')) <= 200 for k in ('name', 'note'))
        and (x.get('credits') is None or (is_number(x['credits']) and 0 <= x['credits'] <= 50))
        and (x.get('score') is None or (is_number(x['score']) and 0 <= x['score'] <= 10))
        for x in value))


def _kept(old_items, new_items):
    """Mọi mục trong old_items còn nguyên trong new_items (so theo `id` nếu có, nếu không thì so cả mục)."""
    by_id = {json.dumps(x['id']): x for x in new_items if isinstance(x, dict) and 'id' in x}
    for o in old_items:
        n = by_id.get(json.dumps(o['id'])) if isinstance(o, dict) and 'id' in o else None
        if n is None and not (isinstance(o, dict) and 'id' in o):
            if not any(same_json(o, x) for x in new_items):
                return False
        elif n is None or not same_json(o, n):
            return False
    return True

def foreign_grade_cells(grades, ids, secs):
    """Các ô điểm nhập tay giáo viên KHÔNG được đụng: {uid sinh viên: {mã môn: ô điểm}}.
    Ô của giáo viên: môn trong subjectIds; nếu giáo viên đã phân theo lớp và sinh viên có lớp thì phải đúng lớp học phần."""
    out = {}
    if not isinstance(grades, dict):
        return out
    for uid, per in grades.items():
        if not isinstance(per, dict):
            out[uid] = per                  # dữ liệu lạ: coi là của người khác, phải giữ nguyên
            continue
        cls = (doc_get('user', uid) or {}).get('classId') if secs is not None else None
        for sid, cell in per.items():
            subj = next((i for i in ids if str(i) == str(sid)), None)    # mã môn trong grades là chuỗi, trong subjectIds là số
            if subj is None or (secs is not None and cls and (cls, subj) not in secs):
                out.setdefault(uid, {})[str(sid)] = cell
    return out

def teacher_shared_ok(user, old, new):
    """Giáo viên ghi sharedData/global: chỉ được đổi phần thuộc môn mình được phân công.
    Giao diện tải cả danh sách rồi ghi ngược lại; trang Môn học/Deadline từng ghi bằng danh sách đã lọc theo môn
    nên một lần sửa xóa sạch môn, deadline của người khác (R1, review PR9 lần 2). Máy chủ chặn thêm ở đây:
    - `subjects`: môn ngoài subjectIds phải giữ nguyên; thêm môn mới vẫn được (giao diện cho giáo viên thêm môn);
    - SUBJECT_SCOPED: mục có `subjectId` ngoài subjectIds phải giữ nguyên, không được thêm mục mới cho môn đó;
    - CLASS_SCOPED (lịch học, lịch thi): giáo viên đã phân theo lớp chỉ sửa được mục của lớp học phần mình dạy; mục lớp khác (kể cả cùng môn) giữ nguyên;
    - `quizzes` đã có guard_quizzes kiểm tra riêng;
    - `grades` (điểm nhập tay): ô điểm môn ngoài subjectIds, hoặc lớp học phần mình không dạy, phải giữ nguyên (việc 1 tuần 12).
    Hồ sơ cũ chưa có subjectIds được giao diện coi là dạy mọi môn (app.js mySubjects) nên không giới hạn."""
    prof = doc_get('user', user['uid']) or {}
    ids = prof.get('subjectIds')
    if ids is None:
        return True
    mine = {json.dumps(i) for i in ids}

    def lst(d, k):
        v = d.get(k)
        return v if isinstance(v, list) else []

    def foreign_subject(s):
        return not (isinstance(s, dict) and json.dumps(s.get('id')) in mine)

    secs = teacher_sections(prof)

    def foreign_item(x, k):
        if not (isinstance(x, dict) and 'subjectId' in x):
            return False
        if json.dumps(x['subjectId']) not in mine:
            return True
        return bool(secs is not None and k in CLASS_SCOPED and x.get('classId') and (x['classId'], x['subjectId']) not in secs)

    if not _kept([s for s in lst(old, 'subjects') if foreign_subject(s)], lst(new, 'subjects')):
        return False
    for k in SUBJECT_SCOPED:
        old_f = [x for x in lst(old, k) if foreign_item(x, k)]
        new_f = [x for x in lst(new, k) if foreign_item(x, k)]
        if not _kept(old_f, new_f) or not _kept(new_f, old_f):
            return False
    # Điểm nhập tay (grades): ô điểm ngoài môn/lớp học phần mình dạy phải giữ nguyên, không thêm, sửa hay xóa
    if not same_json(foreign_grade_cells(old.get('grades'), ids, secs), foreign_grade_cells(new.get('grades'), ids, secs)):
        return False
    return True


USAGE_LABELS = (('schedule', 'lịch học'), ('exams', 'lịch thi'), ('deadlines', 'deadline'),
                ('homeworks', 'bài tập'), ('materials', 'tài liệu'), ('quizzes', 'đề trắc nghiệm'))


def subject_usage(shared, sid):
    """Dữ liệu còn gắn với môn `sid`: [(nhãn, số lượng)] chỉ gồm mục có số lượng > 0. Cùng các mục với
    subjectUsageDetail ở utils/curriculum.js: lịch học, lịch thi, deadline, bài tập, tài liệu, đề, tài khoản được phân môn."""
    key = json.dumps(sid)
    out = []
    for k, label in USAGE_LABELS:
        v = shared.get(k)
        n = sum(1 for x in v if isinstance(x, dict) and 'subjectId' in x and json.dumps(x['subjectId']) == key) if isinstance(v, list) else 0
        if n:
            out.append((label, n))
    n = 0
    for (data,) in db().execute("SELECT data FROM docs WHERE col='user'"):
        ids = json.loads(data).get('subjectIds')
        if isinstance(ids, list) and any(json.dumps(i) == key for i in ids):
            n += 1
    if n:
        out.append(('tài khoản được phân môn', n))
    return out


# ── Quy chế điểm: kiểm tra tỉ lệ khi ghi gradingPolicies (việc 2 tuần 11) ──
# Cùng quy tắc với validatePolicy trong utils/grading.js, trừ các quy tắc cần biết cột bài tập giáo viên chọn
# (tỉ lệ mỗi bài, có bài tập mà chưa chọn cột, phần trực tuyến): cột được chọn sau khi lưu quy chế.
POLICY_COMPONENTS = ('cc', 'bt', 'gk', 'ck')
POLICY_PRESET_CAT = {'L1': 'lt', 'L2': 'qt', 'L3': 'lt', 'H1': 'th', 'Q50': 'lt', 'Q70': 'qt'}
POLICY_LIMITS = {
    'lt': {'cc': (0, 10), 'bt': (10, 35), 'gk': (10, 30), 'ck': (50, 70)},
    'th': {'cc': (5, 15), 'bt': (40, 60), 'gk': (0, 20), 'ck': (30, 50)},
    'qt': {'cc': (0, 15), 'bt': (10, 60), 'gk': (0, 30), 'ck': (30, 70)},
}
POLICY_CC_MAX = 20
ITEM_MIN_SHARE = 2     # mỗi bài tập đơn lẻ ≥ 2% điểm môn (utils/grading.js)
ITEM_MAX_SHARE = 10    # mỗi bài tập đơn lẻ ≤ 10% điểm môn
ONLINE_MAX = 50        # đánh giá trực tuyến ≤ 50% điểm học phần
POLICY_PRESETS = {     # tỉ lệ gợi ý của từng loại môn, như PRESETS (utils/grading.js)
    'L1': {'cc': 10, 'bt': 15, 'gk': 20, 'ck': 55}, 'L2': {'cc': 10, 'bt': 30, 'gk': 15, 'ck': 45},
    'L3': {'cc': 5, 'bt': 10, 'gk': 25, 'ck': 60}, 'H1': {'cc': 10, 'bt': 50, 'gk': 0, 'ck': 40},
    'Q50': {'cc': 10, 'bt': 25, 'gk': 15, 'ck': 50}, 'Q70': {'cc': 10, 'bt': 35, 'gk': 25, 'ck': 30},
}

def _num(x):
    """Số hợp lệ của tỉ lệ; '' hoặc thiếu coi là 0 như giao diện (Number('') || 0). Không phải số thì None."""
    if x is None or x == '':
        return 0
    if isinstance(x, bool) or not isinstance(x, (int, float)) or x != x:
        return None
    return x

def suggest_drop_lowest(n):
    """Số bài điểm thấp nhất được bỏ, như suggestDropLowest (utils/grading.js)."""
    return 0 if n < 5 else 1 if n < 12 else 2


def suggest_bt_weight(n, cat):
    """Tỉ lệ bài tập gợi ý theo số cột tính điểm, như suggestBtWeight (utils/grading.js)."""
    if n <= 0:
        return 0
    if cat == 'th':
        return 40 if n < 4 else 50 if n < 8 else 60
    if n <= 4:
        return (10, 15, 20, 25)[n - 1]
    if n <= 7:
        return 30 if n == 5 else 35
    return 40 if n <= 10 else 45


def auto_weights(preset, n):
    """Tỉ lệ tự động theo số cột tính điểm, như autoWeights (utils/grading.js). Trả (tỉ lệ, số bài bỏ)."""
    p = POLICY_PRESETS.get(preset, POLICY_PRESETS['L1'])
    lim = POLICY_LIMITS[POLICY_PRESET_CAT.get(preset, 'lt')]

    def clamp(v, lo, hi):
        return max(lo, min(hi, v))

    drop = suggest_drop_lowest(n)
    eff = max(0, n - drop)
    bt = 0 if n == 0 else clamp(suggest_bt_weight(n, POLICY_PRESET_CAT.get(preset, 'lt')), *lim['bt'])
    if eff > 0 and bt / eff > ITEM_MAX_SHARE and eff * ITEM_MAX_SHARE >= lim['bt'][0]:
        bt = eff * ITEM_MAX_SHARE
    others = ('cc', 'gk', 'ck')
    base = sum(p[k] for k in others) or 1
    w = {'bt': bt}
    for k in others:
        w[k] = math.floor((100 - bt) * p[k] / base + 0.5)          # Math.round của JS
        w[k] = clamp(w[k], lim[k][0], min(lim[k][1], POLICY_CC_MAX if k == 'cc' else 100))
    diff = 100 - sum(w.values())
    for k in ('ck', 'gk', 'cc'):
        if diff == 0:
            break
        lo, hi = lim[k]
        nv = clamp(w[k] + diff, lo, min(hi, POLICY_CC_MAX) if k == 'cc' else hi)
        diff -= nv - w[k]
        w[k] = nv
    return w, drop


def subject_columns(sid):
    """Cột điểm quá trình của môn, như subjectColumns (utils/grading.js): {mã cột: có phải trực tuyến}.
    Đề trắc nghiệm (trừ đề nháp) là cột trực tuyến; bài tập là trực tuyến khi type = 'quiz'."""
    shared = doc_get('sharedData', 'global') or {}
    cols = {}
    for q in shared.get('quizzes') or []:
        if isinstance(q, dict) and str(q.get('subjectId')) == str(sid) and q.get('status') != 'draft':
            cols[f"q:{q.get('id')}"] = True
    for hw in shared.get('homeworks') or []:
        if isinstance(hw, dict) and str(hw.get('subjectId')) == str(sid):
            cols[f"hw:{hw.get('id')}"] = hw.get('type') == 'quiz'
    return cols


def column_rule_errors(sid, pol, columns_doc):
    """Hai quy tắc phụ thuộc cột tính điểm của giáo viên (validatePolicy, utils/grading.js):
    mỗi bài tập chiếm 2–10% điểm môn; đánh giá trực tuyến không quá 50%. Trả danh sách lỗi (rỗng = đúng)."""
    if pol.get('guided'):
        return []
    cols = subject_columns(sid)
    counted = columns_doc.get('counted') if isinstance(columns_doc, dict) else None
    # Chưa chọn cột (chưa có gradingColumns) thì mọi cột đều tính, như countedColumns
    keys = list(cols) if not isinstance(counted, dict) else [k for k in cols if counted.get(k) is not None]
    n, n_online = len(keys), sum(1 for k in keys if cols[k])
    dl = pol.get('dropLowest')
    if pol.get('auto'):
        w, drop = auto_weights(pol.get('preset', 'L1'), n)
        if dl != 'auto':
            drop = _num(dl) or 0
    else:
        w = {k: _num((pol.get('weights') or {}).get(k)) or 0 for k in POLICY_COMPONENTS}
        drop = suggest_drop_lowest(n) if dl == 'auto' else (_num(dl) or 0)
    errs = []
    eff = max(0, n - drop)
    if eff > 0:
        share = w['bt'] / eff
        if share > ITEM_MAX_SHARE:
            errs.append(f'mỗi bài tập chiếm {share:.1f}% điểm môn (tối đa {ITEM_MAX_SHARE}%)')
        if share < ITEM_MIN_SHARE:
            errs.append(f'mỗi bài tập chỉ chiếm {share:.1f}% điểm môn (tối thiểu {ITEM_MIN_SHARE}%)')
    online = (w['bt'] * n_online / n if n else 0) + (w['ck'] if pol.get('ckOnline') else 0)
    if online > ONLINE_MAX:
        errs.append(f'đánh giá trực tuyến chiếm {online:.1f}% (tối đa {ONLINE_MAX}%)')
    return errs


def check_grading_columns(id_, doc):
    """Ghi gradingColumns (giáo viên chọn cột tính điểm): quy chế của môn phải vẫn đúng hai quy tắc theo cột. Sai thì 400 bad-columns."""
    if not isinstance(doc.get('counted'), dict):
        raise ApiError(400, 'bad-columns', 'Cột tính điểm phải có dạng {mã cột: hệ số}.')
    pol = doc_get('gradingPolicies', id_)
    if pol is None:                    # Phòng Đào tạo chưa đặt quy chế: giao diện dùng mặc định
        subj = next((s for s in (doc_get('sharedData', 'global') or {}).get('subjects') or []
                     if isinstance(s, dict) and str(s.get('id')) == str(id_)), {})
        name = unicodedata.normalize('NFC', str(subj.get('name') or ''))
        if subj.get('kieuHoc') == 'huong-dan' or (subj.get('kieuHoc') is None and re.search('thực tập|khóa luận|đồ án', name, re.I)):
            return                     # môn hướng dẫn: không có tỉ lệ bài tập
        pol = {'preset': 'L1', 'auto': True, 'dropLowest': 'auto', 'ckOnline': False}
    errs = column_rule_errors(id_, pol, doc)
    if errs:
        raise ApiError(400, 'bad-columns', 'Cột tính điểm làm quy chế điểm của môn không hợp lệ: ' + '; '.join(errs) + '.')


def check_grading_policy(id_, pol):
    """Gọi thẳng API cũng phải theo quy chế: tổng 100%, từng tỉ lệ trong giới hạn của nhóm môn. Sai thì 400 bad-policy."""
    if pol.get('guided'):
        return                                   # môn hướng dẫn: không có tỉ lệ
    preset = pol.get('preset', 'L1')
    if preset not in POLICY_PRESET_CAT:
        raise ApiError(400, 'bad-policy', f'Loại môn không hợp lệ: {preset}.')
    w = pol.get('weights')
    if w is None:
        return                                   # chưa đặt tỉ lệ: giao diện dùng bộ gợi ý của loại môn
    if not isinstance(w, dict):
        raise ApiError(400, 'bad-policy', 'Tỉ lệ điểm phải gồm cc, bt, gk, ck.')
    v = {k: _num(w.get(k)) for k in POLICY_COMPONENTS}
    bad = [k for k, x in v.items() if x is None]
    if bad:
        raise ApiError(400, 'bad-policy', 'Tỉ lệ phải là số: ' + ', '.join(bad) + '.')
    lim = POLICY_LIMITS[POLICY_PRESET_CAT[preset]]
    errs = []
    total = sum(v.values())
    if total != 100:
        errs.append(f'tổng tỉ lệ phải bằng 100% (hiện {total:g}%)')
    for k in POLICY_COMPONENTS:
        lo, hi = lim[k]
        if not lo <= v[k] <= hi:
            errs.append(f'{k} {v[k]:g}% ngoài giới hạn {lo}–{hi}%')
    if v['cc'] > POLICY_CC_MAX:
        errs.append(f'chuyên cần không quá {POLICY_CC_MAX}%')
    if not v['ck'] > 0:
        errs.append('bắt buộc có điểm cuối kỳ')
    subj = next((s for s in (doc_get('sharedData', 'global') or {}).get('subjects') or []
                 if isinstance(s, dict) and str(s.get('id')) == str(id_)), {})
    credits = _num(subj.get('credits'))
    credits = 3 if not credits else credits     # như giao diện: không có số tín chỉ thì coi là 3
    if sum(1 for x in v.values() if x > 0) < 2 and credits >= 2:
        errs.append('học phần từ 2 tín chỉ phải có ít nhất 2 điểm thành phần')
    pr = pol.get('practice')
    if isinstance(pr, dict) and pr.get('enabled'):
        t, p = _num(pr.get('theoryCredits')), _num(pr.get('practiceCredits'))
        if not (t and t > 0 and p and p > 0):
            errs.append('môn có thực hành cần số tín chỉ lý thuyết và thực hành lớn hơn 0')
    errs += column_rule_errors(id_, pol, doc_get('gradingColumns', id_))
    if errs:
        raise ApiError(400, 'bad-policy', 'Quy chế điểm không hợp lệ: ' + '; '.join(errs) + '.')


def check_subject_removal(old, merged):
    """Bớt/xóa môn khi môn còn dữ liệu thì chặn hẳn (R2, R4 review PR9 lần 2; nhóm chọn chặn hẳn thay vì xóa mềm).
    Giao diện đã chặn (Chương trình ĐT, Môn học), nhưng gọi thẳng API vẫn bớt được và để lại dữ liệu mồ côi.
    Chỉ xét các môn bị bỏ ở CHÍNH lần ghi này, so theo `id`; dữ liệu đi kèm cũng xét trên bản sau khi ghi (`merged`),
    nên một lần ghi bỏ cả môn lẫn mọi dữ liệu của môn vẫn được."""
    def ids(d):
        v = d.get('subjects')
        return {json.dumps(s['id']): s for s in v if isinstance(s, dict) and 'id' in s} if isinstance(v, list) else {}
    before, after = ids(old or {}), ids(merged)
    for key, subj in before.items():
        if key in after:
            continue
        used = subject_usage(merged, subj['id'])
        if used:
            name = subj.get('name') or subj.get('code') or key
            raise ApiError(409, 'subject-in-use', f'Chưa bớt được môn {name}: còn ' + ', '.join(f'{n} {label}' for label, n in used)
                           + '. Hãy xử lý các mục đó trước.')


# ── Dữ liệu cũ: chỉ hiển thị N năm học gần nhất, Admin xóa phần cũ hơn (kèm bản trích lục) ──────────────────────────
# Giao diện mặc định chỉ hiện dữ liệu của N năm học gần nhất (settings/retention.displayYears, mặc định 3, trong 2–5);
# dữ liệu cũ hơn vẫn xem và trích lục được bằng bộ lọc. Admin xóa hẳn được học phần ĐÃ KẾT THÚC thuộc năm học cũ hơn khoảng
# hiển thị cùng mọi dữ liệu gắn với chúng. Trước khi xóa máy chủ ghi bản trích lục JSON vào DATA_DIR/exports/.
# Mã học phần đã xóa được ghi vào meta/purgedSubjects để một trang đang mở (giữ bản cũ) có ghi ngược lại cũng không làm sống lại.
RETENTION_DEFAULT, RETENTION_MIN, RETENTION_MAX = 3, 2, 5
EXPORT_DIR = os.path.join(DATA_DIR, 'exports')
NAM_HOC_RE = re.compile(r'(\d{4})-(\d{4})')


def display_years():
    v = (doc_get('settings', 'retention') or {}).get('displayYears', RETENTION_DEFAULT)
    return max(RETENTION_MIN, min(RETENTION_MAX, int(v))) if is_number(v) else RETENTION_DEFAULT


def current_start_year(today=None):
    """Năm bắt đầu của năm học hiện tại: học kỳ 1 từ tháng 8 (giống utils/scope.js currentTerm)."""
    d = today or datetime.now()
    return d.year if d.month >= 8 else d.year - 1


def start_of(nam_hoc):
    m = NAM_HOC_RE.fullmatch(str(nam_hoc or ''))
    return int(m.group(1)) if m else None


def _sid_key(s):
    """Khóa so sánh mã học phần: mã trong grades là chuỗi ("1001"), ở nơi khác là số (1001)."""
    return json.dumps(int(s)) if isinstance(s, str) and s.lstrip('-').isdigit() else json.dumps(s)


def purged_subject_ids():
    return {json.dumps(i) for i in (doc_get('meta', 'purgedSubjects') or {}).get('ids', [])}


def strip_purged(doc):
    """Bỏ học phần đã xóa (và mục gắn với chúng) khỏi bản sharedData sắp ghi."""
    gone = purged_subject_ids()
    if not gone or not isinstance(doc, dict):
        return doc
    out = dict(doc)
    if isinstance(out.get('subjects'), list):
        out['subjects'] = [s for s in out['subjects'] if not (isinstance(s, dict) and json.dumps(s.get('id')) in gone)]
    for k in SUBJECT_SCOPED + ('quizzes',):
        if isinstance(out.get(k), list):
            out[k] = [x for x in out[k] if not (isinstance(x, dict) and 'subjectId' in x and json.dumps(x['subjectId']) in gone)]
    if isinstance(out.get('grades'), dict):
        out['grades'] = {u: ({s: c for s, c in v.items() if _sid_key(s) not in gone} if isinstance(v, dict) else v)
                         for u, v in out['grades'].items()}
    return out


def old_data_plan(before):
    """Mọi thứ sẽ bị xóa nếu xóa học phần đã kết thúc của các năm học bắt đầu trước năm `before`."""
    shared = doc_get('sharedData', 'global') or {}
    subs = [s for s in shared.get('subjects') or [] if isinstance(s, dict) and s.get('trangThai') == 'da-ket-thuc'
            and start_of(s.get('namHoc')) is not None and start_of(s.get('namHoc')) < before]
    keys = {json.dumps(s.get('id')) for s in subs}
    mine = lambda x: isinstance(x, dict) and 'subjectId' in x and json.dumps(x['subjectId']) in keys
    items = {k: [x for x in shared.get(k) or [] if mine(x)] for k in SUBJECT_SCOPED + ('quizzes',)}
    quiz_ids = {str(q.get('id')) for q in items['quizzes']}
    exam_ids = {str(e.get('id')) for e in items['exams']}
    hw_ids = {str(x.get('id')) for x in items['homeworks']}
    grades = {}
    for uid, cells in (shared.get('grades') or {}).items():
        if isinstance(cells, dict):
            hit = {s: c for s, c in cells.items() if _sid_key(s) in keys}
            if hit:
                grades[uid] = hit
    docs = {}
    for col, ids, prefix in (('quizKeys', quiz_ids, False), ('quizArchive', quiz_ids, False), ('quizResults', quiz_ids, True),
                             ('examKeys', exam_ids, False), ('examSessions', exam_ids, True)):
        rows = db().execute('SELECT id, data FROM docs WHERE col=?', (col,)).fetchall()
        docs[col] = {i: json.loads(d) for i, d in rows if (i.split('_', 1)[0] if prefix else i) in ids}
    for col in ('gradingPolicies', 'gradingColumns'):
        docs[col] = {i: json.loads(d) for i, d in db().execute('SELECT id, data FROM docs WHERE col=?', (col,)).fetchall()
                     if _sid_key(i) in keys}
    refs = []      # tài khoản (giáo viên) còn được phân các học phần này
    for uid, data in db().execute("SELECT id, data FROM docs WHERE col='user'").fetchall():
        d = json.loads(data)
        if any(json.dumps(i) in keys for i in d.get('subjectIds') or []) or \
                any(isinstance(x, dict) and json.dumps(x.get('subjectId')) in keys for x in d.get('sections') or []):
            refs.append(uid)
    events = subs_n = 0
    for _, data in db().execute("SELECT id, data FROM docs WHERE col='activities'").fetchall():
        events += sum(1 for e in json.loads(data).get('events') or [] if mine(e))
    for _, data in db().execute("SELECT id, data FROM docs WHERE col='userData'").fetchall():
        subs_n += sum(1 for k in (json.loads(data).get('homeworkSubs') or {}) if k in hw_ids)
    counts = {'subjects': len(subs), **{k: len(v) for k, v in items.items()}, 'grades': sum(len(v) for v in grades.values()),
              **{k: len(v) for k, v in docs.items()}, 'activityEvents': events, 'homeworkSubs': subs_n, 'accounts': len(refs)}
    return {'before': before, 'subjects': subs, 'keys': keys, 'items': items, 'grades': grades, 'docs': docs, 'refs': refs,
            'hwIds': hw_ids, 'counts': counts, 'total': sum(counts.values()) - counts['accounts']}


def old_data_summary(plan):
    return {'before': f"{plan['before']}-{plan['before'] + 1}", 'counts': plan['counts'], 'total': plan['total'],
            'subjects': [{k: s.get(k) for k in ('id', 'code', 'name', 'khoa', 'namHoc', 'ky')} for s in plan['subjects']]}


def old_data_export(plan):
    return {'exportedAt': iso_utc(time.time()), 'before': f"{plan['before']}-{plan['before'] + 1}", 'counts': plan['counts'],
            'subjects': plan['subjects'], **plan['items'], 'grades': plan['grades'], **plan['docs']}


def check_purge_before(before_s):
    """`before` là năm học đầu tiên được GIỮ lại; chỉ cho xóa phần nằm ngoài khoảng hiển thị."""
    before = start_of(before_s)
    if before is None:
        raise ApiError(400, 'bad-request', 'Năm học không hợp lệ (dạng 2024-2025).')
    limit = current_start_year() - display_years() + 1
    if before > limit:
        raise ApiError(400, 'too-recent', f'Chỉ xóa được dữ liệu cũ hơn {display_years()} năm học gần nhất '
                                          f'(trước năm học {limit}-{limit + 1}).')
    return before


def purge_old_data(plan, uid):
    """Xóa trong MỘT giao dịch; ghi bản trích lục trước. Trả (tên tệp trích lục, tệp tài liệu đã xóa)."""
    os.makedirs(EXPORT_DIR, exist_ok=True)
    name = f"du-lieu-cu-truoc-{plan['before']}-{time.strftime('%Y%m%d-%H%M%S')}.json"
    with open(os.path.join(EXPORT_DIR, name), 'w', encoding='utf-8') as f:
        json.dump(old_data_export(plan), f, ensure_ascii=False)
    keys, hw_ids = plan['keys'], plan['hwIds']
    mine = lambda x: isinstance(x, dict) and 'subjectId' in x and json.dumps(x['subjectId']) in keys
    con = db()
    con.execute('BEGIN')
    try:
        shared = doc_get('sharedData', 'global') or {}
        shared['subjects'] = [s for s in shared.get('subjects') or [] if not (isinstance(s, dict) and json.dumps(s.get('id')) in keys)]
        for k in SUBJECT_SCOPED + ('quizzes',):
            if isinstance(shared.get(k), list):
                shared[k] = [x for x in shared[k] if not mine(x)]
        g = shared.get('grades')
        if isinstance(g, dict):
            for u2, hit in plan['grades'].items():
                cells = g.get(u2)
                if isinstance(cells, dict):
                    g[u2] = {s: c for s, c in cells.items() if s not in hit}
                    if not g[u2]:
                        g.pop(u2)
        doc_put('sharedData', 'global', shared)
        for col, rows in plan['docs'].items():
            con.executemany('DELETE FROM docs WHERE col=? AND id=?', [(col, i) for i in rows])
        for u2 in plan['refs']:
            d = doc_get('user', u2) or {}
            if isinstance(d.get('subjectIds'), list):
                d['subjectIds'] = [i for i in d['subjectIds'] if json.dumps(i) not in keys]
            if isinstance(d.get('sections'), list):
                d['sections'] = [x for x in d['sections'] if not (isinstance(x, dict) and json.dumps(x.get('subjectId')) in keys)]
            doc_put('user', u2, d)
        for cid, data in con.execute("SELECT id, data FROM docs WHERE col='classes'").fetchall():
            d = json.loads(data)
            secs = d.get('sections')
            if isinstance(secs, list) and any(isinstance(x, dict) and json.dumps(x.get('subjectId')) in keys for x in secs):
                d['sections'] = [x for x in secs if not (isinstance(x, dict) and json.dumps(x.get('subjectId')) in keys)]
                doc_put('classes', cid, d)
        for aid, data in con.execute("SELECT id, data FROM docs WHERE col='activities'").fetchall():
            d = json.loads(data)
            evs = d.get('events') or []
            keep = [e for e in evs if not mine(e)]
            if len(keep) != len(evs):
                d['events'] = keep
                doc_put('activities', aid, d)
        for did, data in con.execute("SELECT id, data FROM docs WHERE col='userData'").fetchall():
            d = json.loads(data)
            hs = d.get('homeworkSubs')
            if isinstance(hs, dict) and any(k in hw_ids for k in hs):
                d['homeworkSubs'] = {k: v for k, v in hs.items() if k not in hw_ids}
                doc_put('userData', did, d)
        gone = (doc_get('meta', 'purgedSubjects') or {}).get('ids', [])
        doc_put('meta', 'purgedSubjects', {'ids': gone + [s.get('id') for s in plan['subjects']]})
        log = (doc_get('meta', 'purgeLog') or {}).get('items', [])
        doc_put('meta', 'purgeLog', {'items': (log + [{'at': iso_utc(time.time()), 'by': uid, 'before': f"{plan['before']}-{plan['before'] + 1}",
                                                       'counts': plan['counts'], 'export': name}])[-50:]})
        con.execute('COMMIT')
    except Exception:
        con.execute('ROLLBACK')
        raise
    # Tệp tài liệu: chỉ xóa tệp không còn mục nào (tài liệu, bài tập còn lại) trỏ tới; tài liệu dùng chung giữa các năm được giữ
    shared = doc_get('sharedData', 'global') or {}
    still = {str(x.get(f)) for k in ('materials', 'homeworks') for x in shared.get(k) or [] if isinstance(x, dict) for f in ('url', 'fileUrl')}
    removed = []
    for x in plan['items']['materials'] + plan['items']['homeworks']:
        for f in ('url', 'fileUrl'):
            url = str(x.get(f) or '')
            rel = url[len('/uploads/'):]
            if url.startswith('/uploads/') and url not in still and rel and '/' not in rel and '..' not in rel:
                try:
                    os.remove(os.path.join(UPLOAD_DIR, rel))
                    removed.append(url)
                except OSError:
                    pass
                still.add(url)
    return name, removed


# ── Tin tức, thông báo, biểu mẫu: ai được đăng/sửa/xóa mục nào ──
NOTICE_URL = re.compile(r'/uploads/notices/([0-9a-f]{16}_[A-Za-z0-9._-]{1,70}\.[a-z0-9]{1,5})')


def post_scopes(user, role):
    """Lĩnh vực người này được đăng. Giáo viên chỉ có khi Admin ghi postScopes vào hồ sơ (người dùng không tự sửa được trường này)."""
    if role == 'admin':
        return set(NOTICE_SCOPES)
    if role in ('training', 'finance'):
        return {role}
    if role == 'teacher':
        given = (doc_get('user', user['uid']) or {}).get('postScopes')
        return {s for s in NOTICE_SCOPES if s in given} if isinstance(given, list) else set()
    return set()


def notice_scope(item):
    return item.get('scope') if item.get('scope') in NOTICE_SCOPES else 'school'     # mục cũ chưa gắn lĩnh vực


def _notice_file_ok(url):
    m = NOTICE_URL.fullmatch(url) if isinstance(url, str) else None
    return bool(m and db().execute("SELECT 1 FROM submission_files WHERE stored=? AND hw='notice'", (m.group(1),)).fetchone())


def _notice_content_ok(item, before):
    """Kiểm tra đường dẫn của mục vừa thêm/sửa; phần không đổi so với bản cũ giữ nguyên."""
    att = item.get('attachments')
    if att != before.get('attachments') and att is not None:
        if not isinstance(att, list) or len(att) > NOTICE_FILES_MAX:
            return False
        if not all(isinstance(a, dict) and _notice_file_ok(a.get('url')) and isinstance(a.get('name'), str) and len(a['name']) <= 200 for a in att):
            return False
    url = item.get('url')
    if url != before.get('url') and url:
        return isinstance(url, str) and (url.startswith(('http://', 'https://')) or _notice_file_ok(url))
    return True


def notice_list_ok(user, role, old_list, new_list, author_key):
    """So bản cũ và bản mới của `news`/`forms`. Giao diện ghi cả danh sách nên chỉ các mục khác đi mới bị kiểm tra:
    mục bị bỏ hoặc bản cũ của mục bị sửa, và mục thêm mới hoặc bản mới của mục bị sửa, đều phải thuộc quyền của người ghi."""
    if old_list == new_list:
        return True
    scopes = post_scopes(user, role)
    if not scopes or not isinstance(new_list, list) or not all(isinstance(x, dict) for x in new_list):
        return False
    old_list = old_list if isinstance(old_list, list) else []
    dump = lambda x: json.dumps(x, sort_keys=True, ensure_ascii=False)
    remaining = {}
    for x in old_list:
        remaining.setdefault(dump(x), []).append(x)
    changed = []
    for x in new_list:
        same = remaining.get(dump(x))
        if same:
            same.pop()
        else:
            changed.append(x)
    removed = [x for group in remaining.values() for x in group if isinstance(x, dict)]
    ids = [dump(x.get('id')) for x in new_list]
    before_by_id = {dump(x.get('id')): x for x in removed}
    for x in changed:
        if ids.count(dump(x.get('id'))) > 1 or not _notice_content_ok(x, before_by_id.get(dump(x.get('id')), {})):
            return False
    if role == 'admin':
        return True

    def mine(x):
        return notice_scope(x) in scopes and (role != 'teacher' or x.get('authorUid') == user['uid'])

    if not all(mine(x) for x in removed + changed):
        return False
    label = UNIT_NAMES.get(role) or (doc_get('user', user['uid']) or {}).get('name')
    for x in changed:
        before = before_by_id.get(dump(x.get('id')))
        if x.get('scope') not in scopes:
            return False
        if x.get('authorUid') != (before.get('authorUid') if before else user['uid']):
            return False
        if x.get(author_key) != label and not (before and x.get(author_key) == before.get(author_key)):
            return False
    return True


def shared_write_ok(user, role, old, new):
    """Ghi sharedData/global."""
    if not all(notice_list_ok(user, role, old.get(k, []), new.get(k, []), who) for k, who in NOTICE_KEYS):
        return False
    if role == 'teacher':
        return teacher_shared_ok(user, old, new)
    if role == 'finance':      # Phòng Tài chính chỉ ghi được tin và biểu mẫu
        keys = (set(old) | set(new)) - {k for k, _ in NOTICE_KEYS}
        return all(old.get(k) == new.get(k) for k in keys)
    return role in STAFF


THESIS_URL = re.compile(r'/uploads/theses/([0-9a-f]{16}_[A-Za-z0-9._-]{1,70}\.[a-z0-9]{1,5})')


def _thesis_file_ok(f):
    if not (isinstance(f, dict) and set(f) == {'url', 'name', 'size'} and isinstance(f['url'], str)
            and isinstance(f['name'], str) and 0 < len(f['name']) <= 200 and type(f['size']) is int and f['size'] >= 0):
        return False
    m = THESIS_URL.fullmatch(f['url'])
    return bool(m) and db().execute("SELECT 1 FROM submission_files WHERE stored=? AND hw='thesis'", (m.group(1),)).fetchone() is not None


def thesis_uids(t):
    """Tài khoản sinh viên của khóa luận: `studentUid` và mọi thành viên trong `members`."""
    members = t.get('members')
    return {t.get('studentUid')} | {m.get('uid') for m in members if isinstance(m, dict)} if isinstance(members, list) else {t.get('studentUid')}


def _thesis_members_ok(members, student_uid):
    """1–3 sinh viên khác nhau, người đầu tiên trùng `studentUid`."""
    if not (isinstance(members, list) and 0 < len(members) <= THESIS_MEMBERS_MAX):
        return False
    if not all(isinstance(m, dict) and set(m) == {'uid', 'studentId', 'name'} and all(isinstance(v, str) and len(v) <= 200 for v in m.values()) for m in members):
        return False
    uids = [m['uid'] for m in members]
    return len(set(uids)) == len(uids) and uids[0] == student_uid and all(role_of({'uid': u}) == 'student' for u in uids)


def thesis_ok(old, new):
    """Khóa luận gắn với tài khoản: `studentUid` phải là sinh viên, `advisorUid` phải là giáo viên, tệp minh chứng phải là tệp
    đã tải lên bằng purpose=thesis. Chỉ kiểm tra trường được thay đổi, để khóa luận cũ chưa gắn tài khoản vẫn sửa được."""
    for key, role in (('studentUid', 'student'), ('advisorUid', 'teacher')):
        v = new.get(key)
        if v != old.get(key) and v not in (None, '') and not (isinstance(v, str) and role_of({'uid': v}) == role):
            return False
    members = new.get('members')
    if members is not None and (members != old.get('members') or new.get('studentUid') != old.get('studentUid')):
        if not _thesis_members_ok(members, new.get('studentUid')):
            return False
    ev = new.get('evidence')
    if ev != old.get('evidence') and ev is not None:
        if not (isinstance(ev, list) and len(ev) <= THESIS_FILES_MAX and all(_thesis_file_ok(f) for f in ev)):
            return False
    return True


def thesis_completed(t):
    """Đã bảo vệ: ngày bảo vệ không sau hôm nay; không ghi ngày thì tính theo năm đã qua."""
    day = t.get('defenseDate')
    if day:
        return str(day) <= time.strftime('%Y-%m-%d')
    year = t.get('year')
    return isinstance(year, int) and 0 < year < int(time.strftime('%Y'))


THESIS_PUBLIC_KEYS = ('title', 'advisor', 'major', 'year', 'defenseDate', 'abstract', 'keywords', 'fileUrl', 'seed')


def thesis_view(user, role, t):
    """Sinh viên chỉ thấy đầy đủ khóa luận của mình; khóa luận đã hoàn thành của người khác chỉ có phần dùng để tham khảo
    (không MSSV, uid, điểm, hội đồng, tệp minh chứng); đề tài đang làm của người khác thì không thấy. Vai trò khác giữ nguyên."""
    if role != 'student' or user['uid'] in thesis_uids(t):
        return t
    if not thesis_completed(t):
        return None
    members = t.get('members') if isinstance(t.get('members'), list) else [{'name': t.get('studentName', '')}]
    out = {k: t[k] for k in THESIS_PUBLIC_KEYS if k in t}
    out['members'] = [{'uid': '', 'studentId': '', 'name': m.get('name', '')} for m in members if isinstance(m, dict)]
    out['studentName'] = out['members'][0]['name'] if out['members'] else ''
    return out


def thesis_file_readable(user, role, url):
    """Tệp minh chứng: Phòng Đào tạo, Admin, và đúng sinh viên / giáo viên hướng dẫn của khóa luận đang dẫn tới tệp đó."""
    if role in ('admin', 'training'):
        return True
    for (data,) in db().execute("SELECT data FROM docs WHERE col='theses'").fetchall():
        t = json.loads(data)
        if (user['uid'] == t.get('advisorUid') or user['uid'] in thesis_uids(t)) and any(
                isinstance(f, dict) and f.get('url') == url for f in (t.get('evidence') or [])):
            return True
    return False


def can(op, col, id_, user, old=None, new=None):
    """Chuyển từ firestore.rules. op: read | create | update | delete."""
    signed = user is not None
    role = role_of(user) if signed else None
    admin = role == 'admin'
    owner = signed and user['uid'] == id_
    write = op in ('create', 'update', 'delete')

    if col == 'user':
        if op == 'read': return owner or role in USER_READERS     # sinh viên chỉ đọc hồ sơ của mình; danh sách: user_list()
        if op == 'create':
            return admin or (owner and set(new) <= {'name', 'username', 'role'} and new.get('role') == 'student'
                             and new.get('username') == user['username'])
        if op == 'update':
            if admin: return True
            changed = {k for k in set(old) | set(new) if old.get(k) != new.get(k)}
            nm = new.get('name')
            ph = new.get('phone', '')
            allowed = {'phone'} if role in LOCKED_ROLES else {'name', 'phone'}   # họ tên của SV/GV do Admin cấp
            return (owner and changed <= allowed and isinstance(nm, str) and 0 < len(nm) <= 100
                    and isinstance(ph, str) and re.fullmatch(r'[0-9+ ().-]{0,20}', ph) is not None)
        return admin
    if col == 'userData':
        if admin: return True
        if not owner: return False
        if role in LOCKED_ROLES and op in ('create', 'update'):
            return profile_ok(user, old, new)
        return True
    if col == 'activities':
        if op == 'read': return owner or admin or (role == 'teacher' and teaches_student(user['uid'], id_))
        # Lỗi 2 V4: chỉ Admin xóa. Sinh viên xóa được nhật ký của mình thì xóa luôn sự kiện quiz máy chủ đã ghi
        # (bản Bảng điểm và Quản lý lớp học đọc), tức là xóa được điểm kém của chính mình. Giao diện không có chỗ nào cho chủ tài khoản xóa.
        if op == 'delete': return admin
        return admin or (owner and activity_write_ok(id_, old, new))
    if col == 'sharedData':
        if op == 'read': return signed
        if id_ == 'global' and op in ('create', 'update'):
            return signed and shared_write_ok(user, role, old or {}, new or {})
        return role in STAFF
    if col in ('gradingPolicies', 'curriculum'):
        return signed if op == 'read' else role in ('admin', 'training')
    if col == 'theses':
        if op == 'read': return signed
        return role in ('admin', 'training') and (op == 'delete' or thesis_ok(old or {}, new or {}))
    if col == 'financeConfig': return signed if op == 'read' else role in ('admin', 'finance')
    if col == 'settings':      return signed if op == 'read' else admin     # cấu hình hệ thống (vd. retention: số năm học hiển thị)
    if col == 'tuition':       return (owner or role in ('admin', 'finance')) if op == 'read' else role in ('admin', 'finance')
    if col == 'gradingColumns':
        if op == 'read': return signed
        if admin: return True
        if role != 'teacher': return False
        ids = (doc_get('user', user['uid']) or {}).get('subjectIds') or []
        try: return int(id_) in ids
        except ValueError: return False
    if col == 'graduationApps':
        if op == 'read': return owner or role in ('admin', 'training')
        mgr = role in ('admin', 'training')
        rev = {'review', 'reviewedBy', 'reviewedAt', 'history', 'waived', 'notices'}     # chỉ Đào tạo/Admin được ghi
        if op == 'create':
            return (role == 'student' and owner and new.get('status') == 'submitted' and not (set(new) & rev)
                    and valid_evidence(new.get('evidence')) and valid_cert_evidence(new.get('certEvidence'), id_))
        if op == 'update':
            # R5 review PR9 lần 2: Đào tạo/Admin trước đây ghi được evidence = 'javascript:…' vì nhánh này trả True trước
            # khi kiểm tra link. Chỉ kiểm tra khi link đổi, để phiếu cũ có link sai vẫn duyệt được (duyệt không đụng tới link).
            if mgr:
                return ((old.get('evidence') == new.get('evidence') or valid_evidence(new.get('evidence')))
                        and (old.get('certEvidence') == new.get('certEvidence') or valid_cert_evidence(new.get('certEvidence'), id_))
                        and (old.get('notices') == new.get('notices') or valid_grad_notices(new.get('notices')))
                        and (old.get('history') == new.get('history') or valid_grad_history(new.get('history')))
                        and (old.get('waived') == new.get('waived') or valid_grad_waived(new.get('waived'))))
            changed = {k for k in set(old) | set(new) if old.get(k) != new.get(k)}
            return (owner and old.get('status') in ('submitted', 'needsFix') and new.get('status') == 'submitted' and not (changed & rev)
                    and valid_evidence(new.get('evidence')) and valid_cert_evidence(new.get('certEvidence'), id_))
        return mgr or (owner and old and old.get('status') == 'submitted')
    if col in ('quizKeys', 'quizResults', 'quizArchive', 'quizBank', 'examKeys', 'examSessions'):
        return False   # V3: khóa đáp án và kết quả chỉ đi qua /api/quiz/*, không đọc/ghi trực tiếp qua /api/doc
    if col == 'libraryBooks':
        return signed if op == 'read' else False     # danh mục sách điện tử: ai đăng nhập cũng đọc; chỉ scripts/import_library.py nạp, không ghi qua /api/doc
    return False   # collection lạ → từ chối (userSecrets không còn dùng)


# ── Trắc nghiệm (V3) ─────────────────────────────────────────────
# Đề nằm trong sharedData/global.quizzes nhưng KHÔNG có đáp án đúng (answers[].correct).
# Khóa đáp án nằm riêng ở quizKeys/{quizId}; kết quả chính thức ở quizResults/{quizId}_{uid}, chỉ máy chủ ghi.
# Máy chủ lọc khi đọc (sinh viên không thấy khóa) và kiểm tra khi ghi (vòng đời draft → active → closed).
QUIZ_STATUSES = ('draft', 'active', 'closed')
VN_TZ = timezone(timedelta(hours=7))
DATE_RE = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')


def quiz_status(q):
    return q.get('status') or 'active'          # đề cũ chưa có trạng thái được coi là đang mở


def blanks_of(qq):
    """Số chỗ trống của câu điền khuyết (1..10)."""
    b = qq.get('blanks')
    return b if isinstance(b, int) and not isinstance(b, bool) and 1 <= b <= 10 else 1


def accepted_of(qq):
    """Đáp án chấp nhận của câu điền khuyết: danh sách theo từng chỗ trống, mỗi chỗ là danh sách chuỗi (nhiều cách viết)."""
    acc = qq.get('accepted') if isinstance(qq.get('accepted'), list) else []
    out = []
    for i in range(blanks_of(qq)):
        v = acc[i] if i < len(acc) and isinstance(acc[i], list) else []
        out.append([x.strip()[:200] for x in v if isinstance(x, str) and x.strip()])
    return out


def norm_fill(s):
    """So khớp câu điền khuyết: bỏ khoảng trắng thừa, không phân biệt hoa thường, chuẩn hóa Unicode (dấu tiếng Việt vẫn phải đúng)."""
    return ' '.join(unicodedata.normalize('NFC', s).strip().casefold().split())


def quiz_strip(q):
    """Bản công khai của đề: bỏ mọi `correct` và `accepted` (đáp án chấp nhận của câu điền khuyết)."""
    out = {k: v for k, v in q.items() if k != 'questions'}
    out['questions'] = [
        {**{k: v for k, v in qq.items() if k not in ('answers', 'accepted')},
         'answers': [{k: v for k, v in a.items() if k != 'correct'} for a in qq.get('answers', []) if isinstance(a, dict)]}
        for qq in q.get('questions', []) if isinstance(qq, dict)]
    return out


def quiz_key_of(q):
    ca = {}
    for qq in q.get('questions', []):
        if isinstance(qq, dict):
            ca[str(qq.get('id'))] = accepted_of(qq) if qq.get('type') == 'fill' else                 sorted(str(a.get('id')) for a in qq.get('answers', []) if isinstance(a, dict) and a.get('correct') is True)
    return {'quizId': q.get('id'), 'subjectId': q.get('subjectId'), 'correctAnswers': ca}


def quiz_merge(q, key):
    """Bản đầy đủ cho người có quyền sửa đề: ghép `correct` từ khóa đáp án."""
    ca = (key or {}).get('correctAnswers') or {}
    out = quiz_strip(q)
    for qq in out['questions']:
        want = ca.get(str(qq.get('id')), [])
        if qq.get('type') == 'fill':
            qq['accepted'] = accepted_of({'blanks': qq.get('blanks'), 'accepted': want})
            continue
        for a in qq['answers']:
            a['correct'] = str(a.get('id')) in want
    return out


def quiz_authorized(user, role, subject_id):
    """Admin, hoặc giáo viên được phân công môn của đề."""
    if role == 'admin':
        return True
    if role == 'teacher':
        return subject_id in ((doc_get('user', user['uid']) or {}).get('subjectIds') or [])
    return False


def exam_quiz_ids(shared):
    """Mã các đề trắc nghiệm đang dùng làm đề thi trực tuyến (lịch thi có `quizId`)."""
    return {str(e.get('quizId')) for e in (shared or {}).get('exams') or [] if isinstance(e, dict) and e.get('quizId') is not None}


def quizzes_for(user, role, stored, exam_ids=frozenset()):
    """Danh sách đề mà người này được thấy: có quyền → đầy đủ khóa; còn lại → bản công khai, không có đề nháp,
    sinh viên chỉ thấy đề môn mình học. Đề thi trực tuyến (`exam_ids`): người không có quyền chỉ thấy thông tin chung, KHÔNG có câu hỏi;
    sinh viên chỉ nhận câu hỏi khi vào phòng thi bằng mã truy cập (POST /api/exam/{id}/start)."""
    ids = (doc_get('user', user['uid']) or {}).get('subjectIds') if role == 'student' else None
    out = []
    for q in stored or []:
        if not isinstance(q, dict):
            continue
        if quiz_authorized(user, role, q.get('subjectId')):
            out.append(quiz_merge(q, doc_get('quizKeys', str(q.get('id')))))
        elif quiz_status(q) != 'draft' and (ids is None or q.get('subjectId') in ids):
            pub = quiz_strip(q)
            if str(q.get('id')) in exam_ids:
                pub = {**pub, 'questionCount': len(pub['questions']), 'questions': [], 'examLocked': True}
            out.append(pub)
    return out


SUBJECT_SCOPED = ('deadlines', 'homeworks', 'materials', 'schedule', 'exams')   # các danh sách có `subjectId`
CLASS_SCOPED = ('schedule', 'exams')                                            # trong đó, các danh sách còn có `classId` (lớp học phần)


def project_shared(user, doc):
    """Bản của sharedData/global mà người này được đọc (việc 14: phân quyền đọc theo môn).
    - đề trắc nghiệm: không lộ đáp án, không có đề nháp (quizzes_for);
    - sinh viên: chỉ nhận bài tập, tài liệu, lịch học, lịch thi, deadline của môn mình học; mục không có `subjectId` (chung) giữ lại;
      `subjects`, `news`, `forms` là danh mục chung nên giữ nguyên; `grades` (điểm nhập tay) chỉ còn phần của chính mình;
    - sinh viên hồ sơ cũ chưa có subjectIds được coi là học mọi môn (giống giao diện và /api/upload);
    - admin, giáo viên, đào tạo, tài chính nhận đầy đủ vì giao diện tải rồi ghi ngược cả danh sách (không lọc để khỏi mất dữ liệu).
    Dữ liệu lưu trong CSDL không bị lọc; chỉ bản trả về."""
    if not doc or not user:
        return doc
    out, role = dict(doc), role_of(user)
    if 'quizzes' in out:
        out['quizzes'] = quizzes_for(user, role, out.get('quizzes'), exam_quiz_ids(doc))
    if role == 'student':
        prof = doc_get('user', user['uid']) or {}
        ids, cid = prof.get('subjectIds'), prof.get('classId')
        if ids is not None:
            for k in SUBJECT_SCOPED:
                if isinstance(out.get(k), list):
                    out[k] = [x for x in out[k] if not isinstance(x, dict) or 'subjectId' not in x or x['subjectId'] in ids]
        if cid:      # cùng một môn mở ở nhiều lớp: sinh viên chỉ thấy lịch học/lịch thi của lớp mình (mục không gắn lớp là mục chung)
            for k in CLASS_SCOPED:
                if isinstance(out.get(k), list):
                    out[k] = [x for x in out[k] if not isinstance(x, dict) or not x.get('classId') or x['classId'] == cid]
        if isinstance(out.get('grades'), dict):
            out['grades'] = {k: v for k, v in out['grades'].items() if k == user['uid']}
    return out


def quiz_shape_ok(q):
    if not isinstance(q, dict) or not is_number(q.get('id')) or not is_number(q.get('subjectId')):
        return False
    if not isinstance(q.get('title'), str) or not 0 < len(q['title'].strip()) <= 200 or q.get('status') not in QUIZ_STATUSES:
        return False
    if not isinstance(q.get('dueDate'), str) or not DATE_RE.fullmatch(q['dueDate']):
        return False
    qs = q.get('questions')
    if not isinstance(qs, list) or not 0 < len(qs) <= 200:
        return False
    seen = set()
    for qq in qs:
        if not isinstance(qq, dict) or not is_number(qq.get('id')) or qq['id'] in seen:
            return False
        seen.add(qq['id'])
        if not question_shape_ok(qq):
            return False
    return True


def question_shape_ok(qq):
    """Hình thức một câu hỏi: chọn một, chọn nhiều hoặc điền khuyết (không cần chọn A/B/C/D)."""
    if not isinstance(qq, dict) or not isinstance(qq.get('text'), str) or len(qq['text']) > 5000:
        return False
    if qq.get('type') == 'fill':
        b = qq.get('blanks')
        return isinstance(b, int) and not isinstance(b, bool) and 1 <= b <= 10 and qq.get('answers') in (None, [])
    ans = qq.get('answers')
    if qq.get('type') not in ('single', 'multiple') or not isinstance(ans, list) or not 2 <= len(ans) <= 10:
        return False
    ids = [a.get('id') for a in ans if isinstance(a, dict)]
    if len(ids) != len(ans) or len(set(ids)) != len(ids) or not all(isinstance(i, str) and i for i in ids):
        return False
    return all(isinstance(a.get('text'), str) for a in ans)


def quiz_key_complete(q):
    for qq in q['questions']:
        if qq['type'] == 'fill':
            if not all(accepted_of(qq)):          # mỗi chỗ trống cần ít nhất một đáp án chấp nhận
                return False
            continue
        n = sum(1 for a in qq['answers'] if a.get('correct') is True)
        if n < 1 or (qq['type'] == 'single' and n != 1):
            return False
    return True


def same_json(a, b):
    return json.dumps(a, sort_keys=True, ensure_ascii=False) == json.dumps(b, sort_keys=True, ensure_ascii=False)


def quiz_update(oq, okey, nq, ops):
    """Một đề đã có, người ghi có quyền với môn: áp quy tắc vòng đời. Trả bản lưu (không có `correct`)."""
    ost, nst = quiz_status(oq), quiz_status(nq)
    if nq.get('subjectId') != oq.get('subjectId'):
        raise ApiError(403, 'quiz-locked', 'Không được đổi môn của đề.')
    if ost == 'draft':
        if not quiz_shape_ok({**nq, 'status': nst}):
            raise ApiError(400, 'bad-quiz', 'Đề không hợp lệ (thiếu tiêu đề, hạn làm bài, câu hỏi hoặc đáp án).')
        if nst not in ('draft', 'active'):
            raise ApiError(403, 'quiz-locked', 'Đề nháp chỉ chuyển được sang "đang mở".')
        if nst == 'active' and not quiz_key_complete(nq):
            raise ApiError(400, 'quiz-no-key', 'Mỗi câu cần có đáp án đúng (câu một lựa chọn: đúng một đáp án) trước khi mở đề.')
        ops.append(('put', str(oq['id']), quiz_key_of(nq)))
        if nst == 'active':     # bản lưu bất biến của đề đúng như đã giao cho sinh viên (dùng khi có khiếu nại)
            ops.append(('archive', str(oq['id']), quiz_merge(quiz_strip({**nq, 'status': 'active'}), quiz_key_of(nq))))
        return quiz_strip({**nq, 'status': nst})
    view = quiz_merge(oq, okey)
    if not same_json({k: v for k, v in view.items() if k != 'status'}, {k: v for k, v in nq.items() if k != 'status'}):
        raise ApiError(403, 'quiz-locked', 'Đề đã mở không được sửa nội dung; hãy tạo đề mới.')
    if not (nst == ost or (ost == 'active' and nst == 'closed')):
        raise ApiError(403, 'quiz-locked', 'Trạng thái đề chỉ chuyển một chiều: nháp → đang mở → đã đóng.')
    return {**quiz_strip(oq), 'status': nst}


def guard_quizzes(user, role, old_doc, merged):
    """Kiểm tra thay đổi `quizzes` trong sharedData/global. Trả (merged đã lọc đáp án, danh sách thao tác khóa).
    Người không có quyền với một đề chỉ được gửi lại đúng bản họ đã được thấy."""
    new_list = merged.get('quizzes')
    old_list = (old_doc or {}).get('quizzes') or []
    if new_list is None and old_list:      # ghi đè không merge mà bỏ mất danh sách đề: coi như xóa hết
        new_list = []
    if new_list is None or new_list == old_list:
        return merged, []
    if not isinstance(new_list, list):
        raise ApiError(400, 'bad-quizzes', 'Danh sách đề không hợp lệ.')
    deny = ApiError(403, 'permission-denied', 'Bạn không có quyền thực hiện thao tác này.')
    new_by_id = {}
    for q in new_list:
        if not isinstance(q, dict) or 'id' not in q or str(q['id']) in new_by_id:
            raise ApiError(400, 'bad-quizzes', 'Danh sách đề không hợp lệ (thiếu hoặc trùng id).')
        new_by_id[str(q['id'])] = q
    out, ops, seen = [], [], set()
    for oq in old_list:
        if not isinstance(oq, dict):
            out.append(oq)
            continue
        k = str(oq.get('id'))
        seen.add(k)
        nq = new_by_id.get(k)
        if quiz_authorized(user, role, oq.get('subjectId')):
            if nq is None:
                if quiz_status(oq) != 'draft':
                    raise ApiError(403, 'quiz-locked', 'Chỉ được xóa đề ở trạng thái bản nháp.')
                ops.append(('del', k))
                continue
            out.append(quiz_update(oq, doc_get('quizKeys', k), nq, ops))
        else:
            proj = quizzes_for(user, role, [oq], exam_quiz_ids(old_doc))
            if (proj and (nq is None or not same_json(nq, proj[0]))) or (not proj and nq is not None):
                raise deny
            out.append(oq)
    for k, nq in new_by_id.items():
        if k in seen:
            continue
        if not quiz_authorized(user, role, nq.get('subjectId')):
            raise deny
        if quiz_status(nq) != 'draft':
            raise ApiError(403, 'quiz-locked', 'Đề mới phải tạo ở trạng thái bản nháp; mở đề sau khi đã lưu khóa đáp án.')
        if not quiz_shape_ok({**nq, 'status': 'draft'}):
            raise ApiError(400, 'bad-quiz', 'Đề không hợp lệ (thiếu tiêu đề, hạn làm bài, câu hỏi hoặc đáp án).')
        ops.append(('put', k, quiz_key_of(nq)))
        out.append(quiz_strip({**nq, 'status': 'draft'}))
    return {**merged, 'quizzes': out}, ops


def guard_exams(old_doc, merged):
    """Lịch thi có `quizId` (thi trực tuyến ngay trên trang): đề phải tồn tại và cùng môn với lịch thi.
    Chỉ kiểm tra mục mới hoặc mục đổi `quizId`, để dữ liệu cũ không bị chặn."""
    exams = merged.get('exams')
    if not isinstance(exams, list):
        return
    old = {str(e.get('id')): e for e in (old_doc or {}).get('exams') or [] if isinstance(e, dict)}
    quizzes = {str(q.get('id')): q for q in merged.get('quizzes') or [] if isinstance(q, dict)}
    for e in exams:
        if not isinstance(e, dict) or e.get('quizId') is None:
            continue
        o = old.get(str(e.get('id')))
        if o is not None and o.get('quizId') == e.get('quizId'):
            continue
        q = quizzes.get(str(e.get('quizId')))
        if q is None or q.get('subjectId') != e.get('subjectId'):
            raise ApiError(400, 'bad-exam-quiz', 'Đề thi trực tuyến phải là đề trắc nghiệm có sẵn của cùng môn với lịch thi.')


# ── Kiểm tra cấu trúc, kiểu dữ liệu khi ghi sharedData/global (việc 1 tuần 11; [Bảng 2] mục 8, [D3] mục 5) ─────────────
# Trước đây can() chỉ kiểm tra QUYỀN ghi deadline, bài tập, tài liệu, lịch học, điểm nhập tay; nội dung từng mục chỉ do form ở giao
# diện kiểm tra, nên gọi thẳng API vẫn lưu được mục thiếu tên, ngày sai, điểm 99, link `javascript:`… Quy tắc dưới đây lấy từ form
# nhập ở giao diện (pages/Deadlines.js, pages/Subjects.js, pages/Schedule.js, components/GradeBook.js, utils/gradeGrid.js),
# hằng số ở utils/constants.js, utils/periods.js và script nạp dữ liệu (scripts/seed_curriculum.py, scripts/seed_semester.py).
# Chỉ kiểm tra mục MỚI hoặc mục ĐÃ ĐỔI so với bản đang lưu (so theo `id`; điểm so theo sinh viên và môn), giống guard_exams:
# giao diện ghi ngược cả danh sách, nên mục cũ không đụng tới được ghi lại nguyên vẹn, không bị chặn.
SHARED_TITLE_MAX = 200          # tên deadline, bài tập, tài liệu: như tiêu đề đề trắc nghiệm (quiz_shape_ok)
SHARED_TEXT_MAX = 5000          # mô tả, ghi chú: như nội dung câu hỏi (question_shape_ok)
SHARED_NAME_MAX = 100           # tên giáo viên, người đăng, phòng, lớp: như họ tên tài khoản (can, collection `user`)
SHARED_LINK_MAX = 500
SHARED_FILE_NAME_MAX = 255
SHARED_TAG_MAX = 40             # nhãn `seed` do script nạp dữ liệu đặt (vd. curriculum-v1, semester-v1)
DEADLINE_PRIORITIES = ('low', 'medium', 'high')                          # pages/Deadlines.js
TASK_STATUSES = ('pending', 'in_progress', 'completed')                  # trạng thái deadline (pages/Deadlines.js) và bài tập (SAMPLE_HOMEWORKS)
HOMEWORK_TYPES = ('assign', 'submit', 'quiz')                            # pages/Subjects.js, SAMPLE_HOMEWORKS, scripts/seed_semester.py
MATERIAL_KINDS = ('giaoTrinh', 'slide', 'baiTap', 'thamKhao', 'khac')    # MATERIAL_TYPES ở utils/constants.js
CLASS_FORMATS = ('offline', 'online', 'hybrid')                          # CLASS_FORMATS ở utils/constants.js
SCHEDULE_DAY_MIN, SCHEDULE_DAY_MAX = 2, 8                                # 2 = Thứ Hai … 8 = Chủ nhật (DAY_ORDER)
TERM_KY = (1, 2)                                                         # học kỳ 1 | 2 (utils/scope.js)
TIET_TIMES = {1: ('07:30', '08:15'), 2: ('08:15', '09:00'), 3: ('09:00', '09:45'), 4: ('10:00', '10:45'), 5: ('10:45', '11:30'),
              6: ('11:30', '12:15'), 7: ('12:45', '13:30'), 8: ('13:30', '14:15'), 9: ('14:15', '15:00'), 10: ('15:15', '16:00'),
              11: ('16:00', '16:45'), 12: ('16:45', '17:30'), 13: ('18:00', '18:45'), 14: ('18:45', '19:30'), 15: ('19:30', '20:15'),
              16: ('20:15', '21:00')}                                    # TIET ở utils/periods.js
YEARS_RE = re.compile(r'[0-9]{4}-[0-9]{4}')                              # khoa "2024-2028", năm học "2025-2026"
UPLOAD_URL_RE = re.compile(r'/uploads/[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)*')    # đường dẫn /api/upload trả về
GRADE_SCORE_KEYS = ('att', 'gk', 'ck', 'th')                             # chuyên cần, giữa kỳ, cuối kỳ, thực hành: điểm 0–10
GRADE_MAP_KEYS = ('quiz', 'hw')                                          # {mã đề | mã bài tập: điểm 0–10}
GRADE_ATT_COUNTS = ('present', 'unexcused', 'excused', 'late')           # số buổi có mặt, vắng có/không phép, đi muộn (số nguyên ≥ 0)


def session_of_tiet(n):
    return 'sang' if n <= 6 else 'chieu' if n <= 12 else 'toi'


def _text(max_len, required=False):
    return lambda v: isinstance(v, str) and len(v) <= max_len and (not required or v.strip() != '')


def _one_of(values):
    return lambda v: isinstance(v, str) and v in values


def _int_between(lo, hi):
    return lambda v: isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi


def valid_date(v):
    """Ngày dạng YYYY-MM-DD và là ngày có thật (2026-02-30 bị từ chối)."""
    if not isinstance(v, str) or not DATE_RE.fullmatch(v):
        return False
    try:
        datetime.strptime(v, '%Y-%m-%d')
    except ValueError:
        return False
    return True


def _date_or_empty(v):
    return v == '' or valid_date(v)


def _years_or_empty(v):
    return isinstance(v, str) and (v == '' or YEARS_RE.fullmatch(v) is not None)


def valid_link(v):
    """Link để trống, http(s) hoặc tệp đã tải lên máy chủ (/uploads/…). Giao diện đưa giá trị này vào href."""
    if not isinstance(v, str) or len(v) > SHARED_LINK_MAX:
        return False
    v = v.strip()
    if v == '' or re.fullmatch(r'https?://\S+', v, re.I):
        return True
    return UPLOAD_URL_RE.fullmatch(v) is not None and not any(s in ('.', '..') for s in v.split('/'))


def valid_item_id(v):
    """Mã mục: số nguyên (giao diện dùng Date.now()) hoặc chuỗi 1–100 ký tự (như refId của nhật ký)."""
    if isinstance(v, bool):
        return False
    return isinstance(v, int) or (isinstance(v, str) and 0 < len(v) <= ACTIVITY_REF_MAX)


def valid_score(v):
    return is_number(v) and 0 <= v <= 10


def _score_or_none(v):
    return v is None or valid_score(v)


def _submit_exts(v):
    return (isinstance(v, list) and len(v) <= len(SUBMIT_EXTS) and len(set(map(str, v))) == len(v)
            and all(isinstance(x, str) and x in SUBMIT_EXTS for x in v))


# (bắt buộc, hàm kiểm tra, tên trường hiện trong thông báo lỗi). `id`, `subjectId` kiểm tra riêng ở check_shared_item.
DEADLINE_FIELDS = {
    'title': (True, _text(SHARED_TITLE_MAX, True), 'tên deadline'),
    'dueDate': (True, valid_date, 'ngày hết hạn (YYYY-MM-DD)'),
    'priority': (False, _one_of(DEADLINE_PRIORITIES), 'mức ưu tiên'),
    'status': (False, _one_of(TASK_STATUSES), 'trạng thái'),
    'description': (False, _text(SHARED_TEXT_MAX), 'ghi chú'),
    'seed': (False, _text(SHARED_TAG_MAX), 'nhãn dữ liệu'),
}
HOMEWORK_FIELDS = {
    'title': (True, _text(SHARED_TITLE_MAX, True), 'tiêu đề'),
    'dueDate': (True, valid_date, 'hạn nộp (YYYY-MM-DD)'),
    'type': (False, _one_of(HOMEWORK_TYPES), 'loại bài tập'),
    'status': (False, _one_of(TASK_STATUSES), 'trạng thái'),
    'description': (False, _text(SHARED_TEXT_MAX), 'nội dung'),
    'fileUrl': (False, valid_link, 'file đề bài'),
    'fileName': (False, _text(SHARED_FILE_NAME_MAX), 'tên file đề bài'),
    'allowSubmit': (False, lambda v: isinstance(v, bool), 'cho phép nộp bài'),
    'allowedExts': (False, _submit_exts, 'định dạng file được nhận'),
    'score': (False, _score_or_none, 'điểm'),
    'seed': (False, _text(SHARED_TAG_MAX), 'nhãn dữ liệu'),
}
MATERIAL_FIELDS = {
    'title': (True, _text(SHARED_TITLE_MAX, True), 'tên tài liệu'),
    'type': (False, _one_of(MATERIAL_KINDS), 'loại tài liệu'),
    'description': (False, _text(SHARED_TEXT_MAX), 'mô tả'),
    'url': (False, valid_link, 'đường dẫn'),
    'fileName': (False, _text(SHARED_FILE_NAME_MAX), 'tên file'),
    'stored': (False, _text(SHARED_FILE_NAME_MAX), 'tên file lưu'),
    'size': (False, _int_between(0, MAX_UPLOAD), 'dung lượng'),
    'uploadedBy': (False, _text(SHARED_NAME_MAX), 'người đăng'),
    'uploadedAt': (False, valid_date, 'ngày đăng (YYYY-MM-DD)'),
    'seed': (False, _text(SHARED_TAG_MAX), 'nhãn dữ liệu'),
}
SCHEDULE_FIELDS = {
    'day': (True, _int_between(SCHEDULE_DAY_MIN, SCHEDULE_DAY_MAX), 'thứ (2–8)'),
    'start': (True, lambda v: isinstance(v, str) and TIME_RE.fullmatch(v) is not None, 'giờ bắt đầu (HH:MM)'),
    'end': (True, lambda v: isinstance(v, str) and TIME_RE.fullmatch(v) is not None, 'giờ kết thúc (HH:MM)'),
    'tietStart': (False, _int_between(1, 16), 'tiết bắt đầu'),
    'tietEnd': (False, _int_between(1, 16), 'tiết kết thúc'),
    'startDate': (False, _date_or_empty, 'học từ ngày'),
    'endDate': (False, _date_or_empty, 'đến ngày'),
    'room': (False, _text(SHARED_NAME_MAX), 'phòng'),
    'teacher': (False, _text(SHARED_NAME_MAX), 'giáo viên'),
    'format': (False, _one_of(CLASS_FORMATS), 'hình thức'),
    'link': (False, valid_link, 'link học trực tuyến'),
    'description': (False, _text(SHARED_TEXT_MAX), 'ghi chú'),
    'classId': (False, _text(SHARED_NAME_MAX), 'lớp'),
    'className': (False, _text(SHARED_NAME_MAX), 'tên lớp'),
    'khoa': (False, _years_or_empty, 'khóa'),
    'namHoc': (False, _years_or_empty, 'năm học'),
    'ky': (False, lambda v: isinstance(v, int) and not isinstance(v, bool) and v in TERM_KY, 'học kỳ'),
    'seed': (False, _text(SHARED_TAG_MAX), 'nhãn dữ liệu'),
}
# khóa trong sharedData/global → (bảng trường, mã lỗi, tên hiện trong thông báo)
SHARED_ITEM_RULES = {
    'deadlines': (DEADLINE_FIELDS, 'bad-deadline', 'Deadline'),
    'homeworks': (HOMEWORK_FIELDS, 'bad-homework', 'Bài tập'),
    'materials': (MATERIAL_FIELDS, 'bad-material', 'Tài liệu'),
    'schedule': (SCHEDULE_FIELDS, 'bad-schedule', 'Lịch học'),
}


def _homework_rules(x):
    if x.get('allowSubmit') is not False and 'allowedExts' in x and not x['allowedExts']:
        return 'cho phép nộp bài nhưng chưa chọn định dạng file nào'
    return None


def _schedule_rules(x):
    if x['start'] >= x['end']:
        return 'giờ kết thúc phải sau giờ bắt đầu'
    if ('tietStart' in x) != ('tietEnd' in x):
        return 'cần cả tiết bắt đầu và tiết kết thúc'
    if 'tietStart' in x:
        ts, te = x['tietStart'], x['tietEnd']
        if ts > te or session_of_tiet(ts) != session_of_tiet(te):
            return 'khối tiết phải nằm trong một buổi: sáng tiết 1–6, chiều tiết 7–12, tối tiết 13–16'
        if (x['start'], x['end']) != (TIET_TIMES[ts][0], TIET_TIMES[te][1]):
            return f'giờ học không khớp tiết {ts}–{te} ({TIET_TIMES[ts][0]}–{TIET_TIMES[te][1]})'
    if x.get('startDate') and x.get('endDate') and x['endDate'] < x['startDate']:
        return 'ngày kết thúc phải sau ngày bắt đầu'
    return None


CROSS_RULES = {'homeworks': _homework_rules, 'schedule': _schedule_rules}


def check_shared_item(key, x, subject_keys):
    """Lỗi đầu tiên của một mục (chuỗi) hoặc None nếu hợp lệ."""
    fields = SHARED_ITEM_RULES[key][0]
    if not isinstance(x, dict):
        return 'mỗi mục phải là một đối tượng'
    if 'id' not in x or not valid_item_id(x['id']):
        return 'thiếu mã (id) hoặc mã không hợp lệ'
    # Không có `subjectId` là mục chung của mọi môn (project_shared, teacher_shared_ok đã có quy tắc này); có thì phải là môn đang có
    if 'subjectId' in x and (isinstance(x['subjectId'], bool) or json.dumps(x['subjectId']) not in subject_keys):
        return 'môn học không tồn tại'
    extra = sorted(set(x) - set(fields) - {'id', 'subjectId'})
    if extra:
        return 'có trường không được phép: ' + ', '.join(extra)
    for f, (required, ok, label) in fields.items():
        if f not in x:
            if required:
                return 'thiếu ' + label
        elif not ok(x[f]):
            return f'{label} không hợp lệ'
    cross = CROSS_RULES.get(key)
    return cross(x) if cross else None


def guard_shared_items(old_doc, merged):
    """Kiểm tra deadline, bài tập, tài liệu, lịch học mới hoặc đã đổi trong sharedData/global. Sai thì ApiError 400, không ghi gì."""
    old_doc = old_doc or {}
    subjects = merged.get('subjects')
    subject_keys = {json.dumps(s['id']) for s in subjects if isinstance(s, dict) and 'id' in s} if isinstance(subjects, list) else set()
    for key, (_, code, label) in SHARED_ITEM_RULES.items():
        if key not in merged:
            continue
        items = merged[key]
        if not isinstance(items, list):
            raise ApiError(400, code, f'Danh sách {label.lower()} không hợp lệ (phải là một danh sách).')
        old_items = old_doc.get(key) if isinstance(old_doc.get(key), list) else []
        old_by_id = {json.dumps(o['id']): o for o in old_items if isinstance(o, dict) and 'id' in o}
        id_count = {}
        for x in items:
            if isinstance(x, dict) and 'id' in x:
                k = json.dumps(x['id'])
                id_count[k] = id_count.get(k, 0) + 1
        for x in items:
            if isinstance(x, dict) and 'id' in x:
                o = old_by_id.get(json.dumps(x['id']))
                if o is not None and same_json(o, x):
                    continue                     # mục cũ ghi lại nguyên vẹn
            elif any(same_json(o, x) for o in old_items):
                continue
            ref = f' (id {x["id"]})' if isinstance(x, dict) and 'id' in x and valid_item_id(x['id']) else ''
            err = check_shared_item(key, x, subject_keys)
            if err is None and id_count[json.dumps(x['id'])] > 1:
                err = 'trùng mã (id) với mục khác'
            if err:
                raise ApiError(400, code, f'{label} không hợp lệ{ref}: {err}.')


def check_grade_cell(cell):
    """Một ô điểm nhập tay của một sinh viên ở một môn: { quiz:{mã:điểm}, hw:{mã:điểm}, att, gk, ck, th, attData:{…} }."""
    if not isinstance(cell, dict):
        return 'ô điểm phải là một đối tượng'
    extra = sorted(set(cell) - set(GRADE_SCORE_KEYS) - set(GRADE_MAP_KEYS) - {'attData'})
    if extra:
        return 'có trường không được phép: ' + ', '.join(extra)
    for k in GRADE_SCORE_KEYS:
        if k in cell and not valid_score(cell[k]):
            return f'điểm {k} phải là số từ 0 đến 10'
    for k in GRADE_MAP_KEYS:
        if k not in cell:
            continue
        m = cell[k]
        if not isinstance(m, dict):
            return f'điểm {k} phải là bảng {{mã: điểm}}'
        for ref, v in m.items():
            if not 0 < len(ref) <= ACTIVITY_REF_MAX:
                return f'mã trong điểm {k} không hợp lệ'
            if not valid_score(v):
                return f'điểm {k} {ref} phải là số từ 0 đến 10'
    if 'attData' in cell:
        ad = cell['attData']
        if not isinstance(ad, dict):
            return 'dữ liệu điểm danh phải là một đối tượng'
        extra = sorted(set(ad) - {'score'} - set(GRADE_ATT_COUNTS))
        if extra:
            return 'dữ liệu điểm danh có trường không được phép: ' + ', '.join(extra)
        if 'score' in ad and not valid_score(ad['score']):
            return 'điểm danh phải là số từ 0 đến 10'
        for k in GRADE_ATT_COUNTS:
            if k in ad and not (isinstance(ad[k], int) and not isinstance(ad[k], bool) and ad[k] >= 0):
                return f'số buổi {k} phải là số nguyên không âm'
    return None


def guard_grades(old_doc, merged):
    """Điểm nhập tay sharedData/global.grades = { uid sinh viên: { mã môn: ô điểm } }. Chỉ kiểm tra phần mới hoặc đã đổi."""
    if 'grades' not in merged:
        return
    grades = merged['grades']
    old_grades = (old_doc or {}).get('grades')
    old_grades = old_grades if isinstance(old_grades, dict) else {}
    if same_json(grades, old_grades):
        return
    bad = lambda msg: ApiError(400, 'bad-grades', f'Điểm nhập tay không hợp lệ: {msg}.')
    if not isinstance(grades, dict):
        raise bad('phải là bảng theo sinh viên')
    subjects = merged.get('subjects')
    subject_keys = {str(s['id']) for s in subjects if isinstance(s, dict) and 'id' in s} if isinstance(subjects, list) else set()
    for uid, per_subject in grades.items():
        old_ps = old_grades.get(uid)
        if same_json(per_subject, old_ps):
            continue
        if (doc_get('user', uid) or {}).get('role') != 'student':
            raise bad(f'{uid} không phải tài khoản sinh viên')
        if not isinstance(per_subject, dict):
            raise bad(f'điểm của sinh viên {uid} phải là bảng theo môn')
        old_ps = old_ps if isinstance(old_ps, dict) else {}
        for sid, cell in per_subject.items():
            if sid in old_ps and same_json(cell, old_ps[sid]):
                continue
            if sid not in subject_keys:
                raise bad(f'môn {sid} không tồn tại (sinh viên {uid})')
            err = check_grade_cell(cell)
            if err:
                raise bad(f'sinh viên {uid}, môn {sid}: {err}')


def guard_shared_data(old_doc, merged):
    guard_shared_items(old_doc, merged)
    guard_grades(old_doc, merged)


# ── Thi trực tuyến ngay trên trang ──────────────────────────────────
# Lịch thi có `quizId` = bài thi trắc nghiệm làm trên web, giống làm trắc nghiệm nhưng phải: (1) vào đúng khung giờ của lịch thi,
# (2) nhập MÃ TRUY CẬP do giám thị phát tại phòng thi (mã chỉ giáo viên/Admin xem được, lưu ở examKeys, không nằm trong dữ liệu dùng chung).
# Câu hỏi chỉ được trả sau khi nhập đúng mã (examSessions ghi giờ vào thi); nộp bài phải có phiên này và còn trong giờ thi.
EXAM_GRACE_SECONDS = 120        # cho nộp trễ tối đa 2 phút sau giờ kết thúc (độ trễ mạng)
EXAM_DEFAULT_MINUTES = 90
EXAM_MAX_TRIES = 5              # nhập sai mã quá 5 lần thì khóa 5 phút
EXAM_LOCK_SECONDS = 300
EXAM_CODE_RE = re.compile(r'[A-Za-z0-9]{4,12}')
TIME_RE = re.compile(r'([01][0-9]|2[0-3]):[0-5][0-9]')


def iso_utc(ts):
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(ts))


def exam_window(exam):
    """(bắt đầu, kết thúc) theo giây UTC của lịch thi: ngày `date` + `start`/`end` giờ Việt Nam; thiếu hoặc sai `end` thì 90 phút. None nếu không đọc được."""
    d, st, en = exam.get('date'), exam.get('start'), exam.get('end')
    if not (isinstance(d, str) and DATE_RE.fullmatch(d) and isinstance(st, str) and TIME_RE.fullmatch(st)):
        return None
    try:
        start = datetime.strptime(d + ' ' + st, '%Y-%m-%d %H:%M').replace(tzinfo=VN_TZ)
    except ValueError:
        return None
    end = None
    if isinstance(en, str) and TIME_RE.fullmatch(en):
        end = datetime.strptime(d + ' ' + en, '%Y-%m-%d %H:%M').replace(tzinfo=VN_TZ)
    if end is None or end <= start:
        end = start + timedelta(minutes=EXAM_DEFAULT_MINUTES)
    return start.timestamp(), end.timestamp()


def find_exam(shared, eid):
    return next((e for e in (shared or {}).get('exams') or [] if isinstance(e, dict) and str(e.get('id')) == str(eid)), None)


def exam_staff_ok(user, role, exam):
    """Admin, hoặc giáo viên dạy đúng lớp học phần của lịch thi (giám thị phát mã, theo dõi phòng thi)."""
    if role == 'admin':
        return True
    if role != 'teacher' or not quiz_authorized(user, role, exam.get('subjectId')):
        return False
    secs = teacher_sections(doc_get('user', user['uid']))
    return secs is None or not exam.get('classId') or (exam.get('classId'), exam.get('subjectId')) in secs


def exam_session_of(eid, uid):
    return doc_get('examSessions', f'{eid}_{uid}')


def apply_quiz_ops(ops, who=None):
    for op in ops:
        if op[0] == 'put':
            doc_put('quizKeys', op[1], op[2])
        elif op[0] == 'archive':
            now = time.time()
            doc_put('quizArchive', op[1], {
                'quizId': op[2].get('id'), 'subjectId': op[2].get('subjectId'),
                'activatedAt': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now)),
                'activatedBy': (who or {}).get('uid'), 'activatedByName': ((doc_get('user', who['uid']) or {}).get('name') if who else None),
                'quiz': op[2]})
        else:
            db().execute("DELETE FROM docs WHERE col='quizKeys' AND id=?", (op[1],))


def quiz_due_passed(q):
    """Hạn làm bài là hết ngày `dueDate` theo giờ Việt Nam (UTC+7). Đề không có hạn hợp lệ thì không giới hạn."""
    d = q.get('dueDate')
    if not isinstance(d, str) or not DATE_RE.fullmatch(d):
        return False
    try:
        end = datetime.strptime(d, '%Y-%m-%d').replace(tzinfo=VN_TZ) + timedelta(days=1)
    except ValueError:
        return False
    return datetime.now(VN_TZ) >= end


def grade_quiz(quiz, key, answers):
    """Chấm bài: trả (đã chuẩn hóa câu trả lời, số câu đúng, tổng, điểm thang 10).
    Câu bỏ trống tính sai; mã câu hỏi hoặc mã lựa chọn không tồn tại → 400."""
    if not isinstance(answers, dict):
        raise ApiError(400, 'bad-answers', 'Thiếu câu trả lời.')
    ca = (key or {}).get('correctAnswers') or {}
    questions = [qq for qq in quiz.get('questions', []) if isinstance(qq, dict)]
    qids = {str(qq.get('id')) for qq in questions}
    if any(str(k) not in qids for k in answers):
        raise ApiError(400, 'bad-answers', 'Có câu trả lời cho câu hỏi không tồn tại.')
    norm, correct = {}, 0
    for qq in questions:
        qid = str(qq.get('id'))
        given = answers.get(qid)
        if qq.get('type') == 'fill':        # điền khuyết: mỗi chỗ trống phải khớp một trong các đáp án chấp nhận
            n = blanks_of(qq)
            given = [] if given is None else [given] if isinstance(given, str) else given
            if not isinstance(given, list) or len(given) > n or any(not isinstance(g, str) or len(g) > 200 for g in given):
                raise ApiError(400, 'bad-answers', 'Câu điền khuyết có câu trả lời không hợp lệ.')
            vals = [g.strip() for g in given] + [''] * (n - len(given))
            acc = ca.get(qid) or []
            norm[qid] = vals
            if all(vals[i] and any(norm_fill(vals[i]) == norm_fill(a) for a in (acc[i] if i < len(acc) and isinstance(acc[i], list) else []))
                   for i in range(n)):
                correct += 1
            continue
        given = [] if given is None else [given] if isinstance(given, str) else given
        valid = {str(a.get('id')) for a in qq.get('answers', []) if isinstance(a, dict)}
        if not isinstance(given, list) or any(not isinstance(g, str) or g not in valid for g in given):
            raise ApiError(400, 'bad-answers', 'Có đáp án không hợp lệ.')
        given = sorted(set(given))
        if qq.get('type') == 'single' and len(given) > 1:
            raise ApiError(400, 'bad-answers', 'Câu một lựa chọn chỉ được chọn một đáp án.')
        norm[qid] = given
        want = sorted(ca.get(qid, []))
        if given and given == want:
            correct += 1
    total = len(questions)
    score = math.floor((correct / total) * 10 * 10 + 0.5) / 10 if total else 0
    return norm, correct, total, score


def migrate_quizzes(conn):
    """Chạy một lần: tách đáp án đúng khỏi sharedData/global.quizzes sang quizKeys; chuyển bài cũ sang quizResults
    (đánh dấu migrated, không chấm lại). Có sao lưu CSDL trước khi sửa."""
    if conn.execute("SELECT 1 FROM docs WHERE col='meta' AND id='quiz_v3'").fetchone():
        return
    r = conn.execute("SELECT data FROM docs WHERE col='sharedData' AND id='global'").fetchone()
    doc = json.loads(r[0]) if r else {}
    qs = doc.get('quizzes') if isinstance(doc.get('quizzes'), list) else []
    has_old = bool(qs) or conn.execute("SELECT 1 FROM docs WHERE col IN ('activities','userData') LIMIT 1").fetchone()
    if has_old:
        bak = DB_PATH + '.bak-pre-quiz-v3'
        if not os.path.exists(bak):
            dst = sqlite3.connect(bak)
            conn.backup(dst)
            dst.close()
    conn.execute('BEGIN')
    info = {}
    for q in qs:
        if isinstance(q, dict) and 'id' in q:
            info[str(q['id'])] = q
            conn.execute('INSERT OR IGNORE INTO docs VALUES (?,?,?)',
                         ('quizKeys', str(q['id']), json.dumps(quiz_key_of(q), ensure_ascii=False)))
    if qs:
        doc['quizzes'] = [quiz_strip(q) if isinstance(q, dict) else q for q in qs]
        conn.execute("UPDATE docs SET data=? WHERE col='sharedData' AND id='global'", (json.dumps(doc, ensure_ascii=False),))
    moved = 0

    def add(uid, qid, subject_id, score, correct, total, answers, at):
        nonlocal moved
        cur = conn.execute('INSERT OR IGNORE INTO docs VALUES (?,?,?)', ('quizResults', f'{qid}_{uid}', json.dumps(
            {'uid': uid, 'quizId': qid, 'subjectId': subject_id, 'answers': answers, 'score': score, 'correct': correct,
             'total': total, 'submittedAt': at, 'migrated': True}, ensure_ascii=False)))
        moved += cur.rowcount
    for uid, data in conn.execute("SELECT id, data FROM docs WHERE col='userData'").fetchall():
        for s in (json.loads(data).get('submissions') or []):
            if isinstance(s, dict) and is_number(s.get('quizId')) and is_number(s.get('score')):
                q = info.get(str(s['quizId']), {})
                add(uid, s['quizId'], q.get('subjectId'), s['score'], s.get('correct', 0), s.get('total', 0),
                    s.get('answers') if isinstance(s.get('answers'), dict) else {}, str(s.get('submittedAt', '')))
    for uid, data in conn.execute("SELECT id, data FROM docs WHERE col='activities'").fetchall():
        latest = {}
        for e in (json.loads(data).get('events') or []):
            if isinstance(e, dict) and e.get('type') == 'quiz' and is_number(e.get('refId')) and is_number(e.get('score')):
                latest[e['refId']] = e
        for qid, e in latest.items():
            add(uid, qid, e.get('subjectId'), e['score'], e.get('correct', 0), e.get('total', 0), {}, str(e.get('at', '')))
    conn.execute("INSERT INTO docs VALUES ('meta','quiz_v3',?)", (json.dumps({'at': time.time(), 'keys': len(info), 'results': moved}),))
    conn.execute('COMMIT')
    if info or moved:
        sys.stderr.write('MIGRATE quiz V3: %d khóa đáp án, %d kết quả cũ\n' % (len(info), moved))


# ── HTTP ────────────────────────────────────────────────────────
class ApiError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


# ── Email khôi phục + mã xác nhận ────────────────────────────────
MAIL_CFG = os.path.join(DATA_DIR, 'mail.json')
EMAIL_RE = re.compile(r'^[^@\s]{1,64}@[^@\s]{1,200}\.[^@\s.]{2,}$')
CODE_TTL = 15 * 60
_sendlog = {}   # ip -> [timestamps] giới hạn số lần yêu cầu gửi mail


def mail_ready():
    return os.environ.get('STUDYTASK_MAIL_DEBUG') == '1' or os.path.exists(MAIL_CFG)


def mail_send(to, subject, body):
    """Gửi email nền (không chặn API). Chưa cấu hình SMTP → báo lỗi rõ ràng cho người dùng."""
    if os.environ.get('STUDYTASK_MAIL_DEBUG') == '1':
        sys.stderr.write('[MAIL-DEBUG] to=%s subject=%s\n%s\n' % (to, subject, body))
        return
    try:
        cfg = json.load(open(MAIL_CFG, encoding='utf-8'))
    except (OSError, ValueError):
        raise ApiError(503, 'mail-not-configured', 'Máy chủ chưa cấu hình gửi email. Hãy liên hệ quản trị viên.')

    def run():
        try:
            msg = EmailMessage()
            msg['Subject'], msg['From'], msg['To'] = subject, cfg['from'], to
            msg.set_content(body)
            port = int(cfg.get('port', 587))
            srv = smtplib.SMTP_SSL(cfg['host'], port, timeout=20) if port == 465 else smtplib.SMTP(cfg['host'], port, timeout=20)
            if port != 465:
                srv.starttls()
            if cfg.get('user'):
                srv.login(cfg['user'], cfg.get('password', ''))
            srv.send_message(msg)
            srv.quit()
        except Exception as e:
            sys.stderr.write('MAIL-ERROR %r\n' % (e,))
    threading.Thread(target=run, daemon=True).start()


def throttle_mail(ip, limit=6):
    now = time.time()
    lst = [t for t in _sendlog.get(ip, []) if now - t < 3600]
    if len(lst) >= limit:
        raise ApiError(429, 'too-many-requests', 'Bạn yêu cầu quá nhiều lần. Thử lại sau ít phút.')
    lst.append(now)
    _sendlog[ip] = lst


def make_code(purpose, uid, email):
    now = time.time()
    row = db().execute('SELECT created FROM codes WHERE purpose=? AND uid=?', (purpose, uid)).fetchone()
    if row and now - row[0] < 60:
        raise ApiError(429, 'too-soon', 'Vui lòng đợi 1 phút trước khi gửi lại mã.')
    code = '%06d' % secrets.randbelow(10 ** 6)
    db().execute('INSERT OR REPLACE INTO codes VALUES (?,?,?,?,?,0,?)',
                 (purpose, uid, email.lower(), hashlib.sha256((code + uid).encode()).hexdigest(), now + CODE_TTL, now))
    return code


def check_code(purpose, uid, code):
    row = db().execute('SELECT email, code_hash, expires, attempts FROM codes WHERE purpose=? AND uid=?', (purpose, uid)).fetchone()
    bad = ApiError(400, 'bad-code', 'Mã không đúng hoặc đã hết hạn.')
    if not row or row[2] < time.time() or row[3] >= 5:
        raise bad
    if not hmac.compare_digest(row[1], hashlib.sha256((str(code).strip() + uid).encode()).hexdigest()):
        db().execute('UPDATE codes SET attempts=attempts+1 WHERE purpose=? AND uid=?', (purpose, uid))
        raise bad
    db().execute('DELETE FROM codes WHERE purpose=? AND uid=?', (purpose, uid))
    return row[0]


def link_email(uid, email):
    """Gắn email đã xác minh cho tài khoản uid.

    Không dùng INSERT OR REPLACE: bảng contact_email có HAI ràng buộc duy nhất (uid và email). Khi email đã thuộc
    tài khoản khác, REPLACE giải quyết xung đột bằng cách XÓA dòng của tài khoản đó, nên ai xác minh sau sẽ lặng lẽ
    lấy mất email của người xác minh trước. Ở đây: chỉ cập nhật dòng của chính uid (hoặc chèn mới), email trùng → 409.
    Đổi sang email khác thì mã đặt lại mật khẩu đã gửi tới email cũ không còn giá trị.
    """
    conn = db()
    in_use = ApiError(409, 'email-in-use', 'Email này đã được dùng cho tài khoản khác.')
    with _lock:
        if conn.execute('SELECT 1 FROM contact_email WHERE email=? AND uid<>?', (email, uid)).fetchone():
            raise in_use
        conn.execute('BEGIN IMMEDIATE')
        try:
            if not conn.execute('UPDATE contact_email SET email=?, verified_at=? WHERE uid=?', (email, time.time(), uid)).rowcount:
                conn.execute('INSERT INTO contact_email (uid, email, verified_at) VALUES (?,?,?)', (uid, email, time.time()))
            conn.execute("DELETE FROM codes WHERE purpose='reset' AND uid=?", (uid,))
            conn.execute('COMMIT')
        except sqlite3.IntegrityError:
            conn.execute('ROLLBACK')
            raise in_use
        except Exception:
            conn.execute('ROLLBACK')
            raise


def drop_db_connection(tag):
    """Bỏ kết nối dùng chung khi không ROLLBACK được: đóng kết nối thì SQLite tự hoàn tác giao dịch đang mở, lần gọi db()
    sau mở kết nối mới. Giữ lại kết nối cũ sẽ làm mọi lệnh BEGIN về sau báo "cannot start a transaction within a transaction"."""
    global _db
    conn, _db = _db, None
    sys.stderr.write('%s-DONG-KET-NOI bỏ kết nối CSDL dùng chung, lần gọi sau mở kết nối mới\n' % tag)
    if conn is not None:
        try:
            conn.close()
        except Exception as e:
            sys.stderr.write('%s-DONG-KET-NOI lỗi khi đóng: %s\n' % (tag, type(e).__name__))


def unlink_email(uid):
    """Gỡ email cá nhân và hủy luôn mã đặt lại mật khẩu đang chờ (mã đó chỉ có giá trị khi email còn liên kết), trong MỘT giao dịch.

    - Thành công: xóa dòng contact_email của uid và mã purpose='reset' của uid, rồi COMMIT một lần.
    - Chưa liên kết (hoặc đã gỡ trước đó): không thay đổi gì, ApiError 409 email-not-linked.
    - Lỗi ở bất kỳ bước nào (BEGIN, xóa email, xóa mã, COMMIT): ROLLBACK toàn bộ; nếu ROLLBACK cũng lỗi thì bỏ kết nối dùng chung
      (đóng kết nối = SQLite tự hoàn tác) để không treo giao dịch. Ghi log bước lỗi, KHÔNG ghi email hay uid đầy đủ,
      rồi trả ApiError email-unlink-failed (503 nếu lỗi tạm thời như CSDL đang bị khóa, còn lại 500) không kèm chi tiết SQL.
    """
    conn = db()
    with _lock:
        step = 'bat-dau'
        try:
            conn.execute('BEGIN IMMEDIATE')
            step = 'xoa-email'
            if not conn.execute('DELETE FROM contact_email WHERE uid=?', (uid,)).rowcount:
                step = 'huy-giao-dich-rong'
                conn.execute('ROLLBACK')
                raise ApiError(409, 'email-not-linked', 'Tài khoản chưa liên kết email cá nhân (có thể đã được gỡ trước đó).')
            step = 'xoa-ma-dat-lai'
            conn.execute("DELETE FROM codes WHERE purpose='reset' AND uid=?", (uid,))
            step = 'commit'
            conn.execute('COMMIT')
        except ApiError:
            raise
        except Exception as e:
            # Lỗi giữa chừng phải hoàn tác: nếu không, email đã bị xóa nhưng mã đặt lại còn đó, và giao dịch treo trên kết nối dùng chung
            # làm mọi lệnh BEGIN sau đó báo "cannot start a transaction within a transaction".
            rolled = 'khong-can'
            try:
                if conn.in_transaction:
                    conn.execute('ROLLBACK')
                    rolled = 'ok'
            except Exception as e2:
                rolled = 'loi(%s)' % type(e2).__name__
            sys.stderr.write('UNLINK-EMAIL-ROLLBACK uid=%s buoc=%s loi=%s hoan-tac=%s\n'
                             % (str(uid)[:8], step, type(e).__name__, rolled))
            if rolled.startswith('loi'):
                drop_db_connection('UNLINK-EMAIL')
            status = 503 if isinstance(e, sqlite3.OperationalError) and not rolled.startswith('loi') else 500
            raise ApiError(status, 'email-unlink-failed',
                           'Không gỡ được email cá nhân do lỗi máy chủ. Email cá nhân của bạn vẫn được giữ nguyên, hãy thử lại sau.') from e


def find_uid(identifier):
    """Tìm tài khoản theo tên đăng nhập HOẶC email cá nhân đã xác minh."""
    raw = str(identifier).strip().lower()
    r = db().execute('SELECT uid FROM accounts WHERE username=?', (norm_user(raw),)).fetchone() or \
        db().execute('SELECT uid FROM contact_email WHERE email=?', (raw,)).fetchone()
    return r[0] if r else None


# ── Sự kiện thời gian thực (SSE) + hiện diện online ──────────────
_subs, _sub_roles = {}, {}      # uid -> [Queue]; uid -> role
_sub_lock = threading.Lock()


def publish(uids, ev):
    """uids=None → gửi cho mọi người đang online."""
    with _sub_lock:
        targets = [q for uid, lst in _subs.items() if uids is None or uid in uids for q in lst]
    for q in targets:
        try:
            q.put_nowait(ev)
        except queue.Full:
            pass


def online_admins():
    with _sub_lock:
        return {u for u, r in _sub_roles.items() if r == 'admin' and u in _subs}


def support_online():
    return bool(online_admins())


def sub_add(uid, role, q):
    with _sub_lock:
        first = uid not in _subs
        _subs.setdefault(uid, []).append(q)
        _sub_roles[uid] = role
    if first:
        presence(uid, role, True)


def sub_remove(uid, role, q):
    with _sub_lock:
        lst = _subs.get(uid, [])
        if q in lst:
            lst.remove(q)
        gone = not lst
        if gone:
            _subs.pop(uid, None)
    if gone:
        presence(uid, role, False)


def presence(uid, role, online):
    if role == 'admin':
        publish(None, {'type': 'support', 'online': support_online()})
    else:
        publish(online_admins(), {'type': 'presence', 'uid': uid, 'online': online})


def sse(ev):
    return ('data: %s\n\n' % json.dumps(ev, ensure_ascii=False)).encode()


# Mỗi hội thoại là cặp (thread = uid người hỏi, box = nơi nhận). Người hỏi chỉ thấy hội thoại của chính mình;
# bên nhận chỉ thấy hộp thư của mình (Admin KHÔNG đọc được tin gửi phòng ban hay giáo viên).
CHAT_COLS = 'id,thread,sender,from_staff,text,ts,read,box'


def chat_msg(r):
    files = db().execute('SELECT stored,name,size FROM chat_files WHERE msg=? ORDER BY rowid', (r[0],)).fetchall()
    return {'id': r[0], 'thread': r[1], 'sender': r[2], 'fromStaff': bool(r[3]), 'text': r[4], 'ts': r[5], 'read': bool(r[6]),
            'box': r[7], 'files': [{'url': f'/api/files/chat/{s}', 'name': n, 'size': z} for s, n, z in files]}


def own_box(uid, role):
    """Hộp thư người này được đọc và trả lời với tư cách bên nhận. Sinh viên không có."""
    if role in UNIT_BOXES:
        return role
    return uid if role == 'teacher' else None


def can_contact(uid, role, box):
    """Người này (với tư cách người hỏi) được gửi tin vào hộp thư `box` không."""
    if role == 'admin' or not box:
        return False
    if box == 'admin':
        return True
    if box in UNIT_NAMES:
        return role in ('student', 'teacher')
    return role == 'student' and (doc_get('user', box) or {}).get('role') == 'teacher' and teaches_student(box, uid)


def can_start(uid, role, student):
    """Bên nhận được nhắn trước: Admin với mọi người; giáo viên với sinh viên mình đang dạy. Phòng ban chỉ trả lời."""
    if role == 'admin':
        return True
    return role == 'teacher' and (doc_get('user', student) or {}).get('role') == 'student' and teaches_student(uid, student)


def box_name(box):
    return BOX_NAMES.get(box) or (doc_get('user', box) or {}).get('name') or '(đã xóa)'


def box_members(box):
    """uid đang online của bên nhận."""
    if box not in UNIT_BOXES:
        return {box}
    with _sub_lock:
        return {u for u, r in _sub_roles.items() if r == box and u in _subs}


def box_online(box):
    with _sub_lock:
        return any((r == box if box in UNIT_BOXES else u == box) and u in _subs for u, r in _sub_roles.items())


def taught_subjects(teacher, student):
    """Môn giáo viên dạy sinh viên này (cùng quy tắc với teaches_student), để giao diện chọn đúng giáo viên theo môn."""
    theirs, secs = student.get('subjectIds'), teacher_sections(teacher)
    if secs is not None and student.get('classId'):
        ids = {s for c, s in secs if c == student['classId']}
    else:
        ids = set(teacher.get('subjectIds') or [])
    return sorted((s for s in ids if theirs is None or s in theirs), key=str)


def teacher_card(uid, teacher, student):
    """Phần hồ sơ giáo viên mà sinh viên được thấy: họ tên và các môn dạy sinh viên đó (thẻ môn học hiện "Giảng viên").
    Không trả tên đăng nhập, số điện thoại, lớp dạy hay trường nào khác. None nếu không dạy môn nào của sinh viên.
    Cùng quy tắc với visibleTeachers ở utils/scope.js: môn đã phân theo lớp thì phải đúng lớp của sinh viên; môn chưa phân lớp thì
    vẫn hiện. Vì vậy rộng hơn taught_subjects một chút, nhưng chỉ để hiện tên, không cấp quyền gì."""
    mine, theirs, cid = teacher.get('subjectIds'), student.get('subjectIds'), student.get('classId')
    if not isinstance(mine, list):
        return None
    secs = teacher.get('sections')
    classes = {}
    for s in secs if isinstance(secs, list) else []:
        if isinstance(s, dict):
            classes.setdefault(s.get('subjectId'), set()).add(s.get('classId'))
    ids = [s for s in mine if (theirs is None or s in theirs) and (not cid or s not in classes or cid in classes[s])]
    if not ids:
        return None
    return {'id': uid, 'name': teacher.get('name') or 'Giảng viên', 'role': 'teacher', 'subjectIds': ids}


def user_list(user):
    """GET /api/doc/user. Nhân viên (USER_READERS) nhận mọi tài khoản; người khác chỉ nhận hồ sơ của chính mình,
    riêng sinh viên có thêm tên giáo viên dạy môn mình học (teacher_card). Đọc lẻ /api/doc/user/{uid} thì theo can()."""
    if not user:
        return []
    uid, role = user['uid'], role_of(user)
    if role not in USER_READERS and role != 'student':
        me = doc_get('user', uid)
        return [{'id': uid, **me}] if me else []
    rows = [(i, json.loads(d)) for i, d in db().execute("SELECT id, data FROM docs WHERE col='user'").fetchall()]
    if role in USER_READERS:
        return [{'id': i, **d} for i, d in rows]
    me = next((d for i, d in rows if i == uid), {})
    cards = [teacher_card(i, d, me) for i, d in rows if d.get('role') == 'teacher']
    return [{'id': uid, **me}] + [c for c in cards if c]


def chat_last(thread, box):
    r = db().execute(f'SELECT {CHAT_COLS} FROM chat WHERE thread=? AND box=? ORDER BY id DESC LIMIT 1', (thread, box)).fetchone()
    return chat_msg(r) if r else None


def chat_boxes(uid, role):
    """Danh sách nơi nhận của người hỏi: nơi được gửi, cộng nơi đã từng trao đổi (chỉ còn đọc)."""
    me = doc_get('user', uid) or {}
    ids = [b for b in UNIT_BOXES if can_contact(uid, role, b)]
    subjects = {}
    if role == 'student':
        for tid, raw in db().execute("SELECT id, data FROM docs WHERE col='user'").fetchall():
            t = json.loads(raw)
            if t.get('role') == 'teacher' and teaches_student(tid, uid):
                ids.append(tid)
                subjects[tid] = taught_subjects(t, me)
    allowed = set(ids)
    ids += [r[0] for r in db().execute('SELECT DISTINCT box FROM chat WHERE thread=?', (uid,)).fetchall() if r[0] not in allowed]
    out = []
    for b in ids:
        unread = db().execute('SELECT COUNT(*) FROM chat WHERE thread=? AND box=? AND from_staff=1 AND read=0', (uid, b)).fetchone()[0]
        out.append({'box': b, 'kind': 'unit' if b in UNIT_BOXES else 'teacher', 'name': box_name(b),
                    'avatar': '' if b in UNIT_BOXES else (doc_get('user', b) or {}).get('avatar', ''),
                    'subjectIds': subjects.get(b, []), 'online': box_online(b), 'unread': unread,
                    'last': chat_last(uid, b), 'canSend': b in allowed})
    return out


# ── Web Push: thông báo tin nhắn Liên hệ kể cả khi ứng dụng đã đóng (server/webpush.py, chỉ thư viện chuẩn) ──
PUSH_MAX_PER_USER = 10                      # số thiết bị tối đa mỗi tài khoản (đăng ký cũ nhất bị thay)
PUSH_SUB = os.environ.get('STUDYTASK_VAPID_SUB', 'mailto:studytask@example.com')   # liên hệ của máy chủ trong VAPID (dịch vụ đẩy có thể yêu cầu)
PUSH_TEST_HOSTS = tuple(h for h in os.environ.get('STUDYTASK_PUSH_TEST_HOSTS', '').split(',') if h)   # chỉ để kiểm thử
_vapid = None


def webpush_mod():
    """Nạp webpush.py nằm cạnh tệp này (kể cả khi Python chạy với -P/-I nên không tự thêm thư mục tệp vào sys.path). None nếu thiếu."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.append(here)
    try:
        import webpush
        return webpush
    except ImportError:
        return None


def vapid_keys():
    """(private, public) của máy chủ, tạo lần đầu ở DATA_DIR/vapid.json. None nếu thiếu server/webpush.py."""
    global _vapid
    if _vapid is None:
        webpush = webpush_mod()
        if not webpush:
            return None
        os.makedirs(DATA_DIR, exist_ok=True)
        _vapid = webpush.load_or_create_vapid(os.path.join(DATA_DIR, 'vapid.json'))
    return _vapid


def push_notify_chat(sender, thread, box, from_staff, text, n_files):
    """Gửi push cho người nhận tin vừa lưu. Chạy ở luồng nền, mọi lỗi chỉ ghi nhật ký, không ảnh hưởng việc gửi tin."""
    try:
        webpush = webpush_mod()
        keys = vapid_keys()
        if not keys:
            return
        roles = {i: json.loads(d).get('role') for i, d in db().execute("SELECT id, data FROM docs WHERE col='user'").fetchall()}
        who = webpush.push_recipients(sender, thread, box, from_staff, UNIT_BOXES, roles)
        from_name = (doc_get('user', sender) or {}).get('name', '')
        bname = box_name(box)
        for uid in who:
            rows = db().execute('SELECT p.endpoint, p.p256dh, p.auth FROM push_subs p JOIN sessions s ON s.token=p.session '
                                'WHERE p.uid=? AND s.expires>?', (uid, time.time())).fetchall()
            if not rows:
                continue
            payload = webpush.push_payload(uid, thread, box, from_name, bname, text, n_files)
            for ep, k, a in rows:
                code = webpush.send(ep, k, a, payload, keys[0], keys[1], PUSH_SUB)
                if code in (404, 410):          # đăng ký đã chết (gỡ ứng dụng, thu hồi quyền): dọn
                    db().execute('DELETE FROM push_subs WHERE endpoint=?', (ep,))
                elif code not in (200, 201, 202):
                    print(f'[push] {ep[:60]}... mã {code}', file=sys.stderr, flush=True)
    except Exception as e:          # noqa: BLE001
        print('[push] lỗi:', repr(e), file=sys.stderr, flush=True)


def remove_chat_files(stored_names):
    for s in stored_names:
        if CHAT_NAME.fullmatch(s):
            try:
                os.remove(os.path.join(DATA_DIR, CHAT_DIR_NAME, s))
            except OSError:
                pass


def drop_chat_of(uid):
    """Xóa tài khoản: xóa hội thoại người đó đã hỏi, tin và tệp đính kèm. Tin người khác đã gửi cho họ vẫn còn trong lịch sử của người gửi."""
    gone = [r[0] for r in db().execute('SELECT stored FROM chat_files WHERE msg IN (SELECT id FROM chat WHERE thread=?) OR (uid=? AND msg IS NULL)',
                                       (uid, uid)).fetchall()]
    for s in gone:
        db().execute('DELETE FROM chat_files WHERE stored=?', (s,))
    db().execute('DELETE FROM chat WHERE thread=?', (uid,))
    remove_chat_files(gone)


_chat_rate = {}   # uid -> [timestamps]


def avatar_dir():
    d = os.path.join(UPLOAD_DIR, 'avatars')
    os.makedirs(d, mode=0o755, exist_ok=True)
    return d


def drop_avatar_file(url):
    if url and url.startswith('/uploads/avatars/'):
        try:
            os.remove(os.path.join(avatar_dir(), os.path.basename(url)))
        except OSError:
            pass


# ── Bài nộp của sinh viên: hủy nộp và dọn tệp cũ (lỗi thử tay T1–T7 ngày 01/12) ──
# Trước đây "Hủy nộp" chỉ ghi lại userData bằng merge, mà deep_merge không xóa khóa con, nên tải lại trang bài nộp quay lại;
# tệp, dòng submission_files và sự kiện `homework` trong activities (trình duyệt không xóa được) cũng nằm lại.
def submission_rows(uid, hw_id):
    return [r[0] for r in db().execute('SELECT stored FROM submission_files WHERE uid=? AND hw=?', (uid, hw_id)).fetchall()]


def remove_submission_files(stored_names):
    """Xóa tệp bài nộp trên đĩa (gọi SAU khi đã xóa dòng submission_files). Tên lạ bị bỏ qua để không thoát thư mục."""
    for stored in stored_names:
        if SUBMISSION_NAME.fullmatch(stored):
            try:
                os.remove(os.path.join(UPLOAD_DIR, 'submissions', stored))
            except OSError:
                pass


def homework_for_student(u, hw_id):
    """Kiểm tra quyền trước khi hủy / dọn bài nộp hw_id (chuỗi). Chỉ sinh viên, và chỉ trên dữ liệu của chính mình.
    Bài còn trong sharedData mà sinh viên không học môn đó → 403, giống /api/upload. Bài đã bị xóa thì vẫn cho dọn dữ liệu của mình."""
    if role_of(u) != 'student':
        raise ApiError(403, 'permission-denied', 'Chỉ sinh viên hủy hoặc cập nhật bài nộp của chính mình.')
    if not hw_id or len(hw_id) > ACTIVITY_REF_MAX:
        raise ApiError(404, 'not-found', 'Không tìm thấy bài tập.')
    hw = next((h for h in (doc_get('sharedData', 'global') or {}).get('homeworks') or []
               if isinstance(h, dict) and str(h.get('id')) == hw_id), None)
    prof = doc_get('user', u['uid']) or {}
    if hw and prof.get('subjectIds') is not None and hw.get('subjectId') not in prof['subjectIds']:
        raise ApiError(403, 'permission-denied', 'Bạn không học môn này.')
    return hw


def cancel_submission(uid, hw_id):
    """Hủy nộp / bỏ đánh dấu hoàn thành bài hw_id của sinh viên uid: bỏ homeworkSubs[hw_id], bỏ các sự kiện `homework`
    cùng refId trong activities (Bảng điểm, Báo cáo lớp và nút "Tải bài" của giáo viên đọc ở đây), xóa dòng submission_files
    và tệp bài nộp. Xóa khóa trực tiếp ở máy chủ thay vì đổi deep_merge cho mọi tài liệu. Gọi lại khi không còn gì vẫn trả 200."""
    db().execute('BEGIN')
    try:
        ud = doc_get('userData', uid)
        subs = ud.get('homeworkSubs') if isinstance(ud, dict) else None
        had = isinstance(subs, dict) and hw_id in subs
        if had:
            doc_put('userData', uid, {**ud, 'homeworkSubs': {k: v for k, v in subs.items() if k != hw_id}})
        act = doc_get('activities', uid)
        evs = act.get('events') if isinstance(act, dict) else None
        events = 0
        if isinstance(evs, list):
            keep = [e for e in evs if not (isinstance(e, dict) and e.get('type') == 'homework' and str(e.get('refId')) == hw_id)]
            events = len(evs) - len(keep)
            if events:
                doc_put('activities', uid, {**act, 'events': keep})
        files = submission_rows(uid, hw_id)
        db().execute('DELETE FROM submission_files WHERE uid=? AND hw=?', (uid, hw_id))
        db().execute('COMMIT')
    except Exception:
        db().execute('ROLLBACK')
        raise
    remove_submission_files(files)
    return {'homeworkSubs': had, 'events': events, 'files': len(files)}


# ── Kho đề (quizBank): nơi lưu riêng các bộ câu hỏi kèm đáp án để dùng lại cho đề mới ──
# Chỉ Admin và giáo viên; giáo viên thấy mục của chính mình và của các môn mình dạy. Sinh viên không có quyền.
BANK_MAX_QUESTIONS, BANK_MAX_ITEMS_PER_USER = 500, 200


def bank_clean_questions(qs):
    """Làm sạch danh sách câu hỏi của kho: chỉ giữ trường hợp lệ; lỗi → 400 kèm số thứ tự câu."""
    if not isinstance(qs, list) or not 0 < len(qs) <= BANK_MAX_QUESTIONS:
        raise ApiError(400, 'bad-bank', 'Kho đề cần từ 1 đến %d câu hỏi.' % BANK_MAX_QUESTIONS)
    out = []
    for i, qq in enumerate(qs, 1):
        if not isinstance(qq, dict):
            raise ApiError(400, 'bad-bank', 'Câu %d không hợp lệ.' % i)
        base = {'id': i, 'text': qq.get('text'), 'type': qq.get('type')}
        src_answers = [a for a in (qq.get('answers') or []) if isinstance(a, dict)]
        if qq.get('type') == 'fill':
            base.update(blanks=qq.get('blanks'), answers=[])
        else:
            base['answers'] = [{'id': a.get('id'), 'text': a.get('text')} for a in src_answers]
        if not question_shape_ok(base):
            raise ApiError(400, 'bad-bank', 'Câu %d không hợp lệ (nội dung, loại câu hoặc đáp án).' % i)
        if qq.get('type') == 'fill':
            base['accepted'] = accepted_of(qq)
        else:
            for a, src in zip(base['answers'], src_answers):
                a['correct'] = src.get('correct') is True
        out.append(base)
    return out


def bank_visible(user, role, item):
    if role == 'admin':
        return True
    return role == 'teacher' and (item.get('ownerUid') == user['uid']
                                  or item.get('subjectId') in ((doc_get('user', user['uid']) or {}).get('subjectIds') or []))


def drop_quiz_results(uid):
    """Xóa kết quả trắc nghiệm (quizResults/{quizId}_{uid}) của một tài khoản bị xóa; khóa đáp án và đề không bị đụng."""
    pat = '%\\_' + uid.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
    for col in ('quizResults', 'examSessions'):         # kết quả trắc nghiệm và phiên vào phòng thi của tài khoản
        db().execute("DELETE FROM docs WHERE col=? AND id LIKE ? ESCAPE '\\'", (col, pat))


class ClientGone(ConnectionError):
    """Phía gọi (trình duyệt, qua nginx) đã đóng kết nối khi API đang đọc yêu cầu hoặc gửi phản hồi: không phải lỗi máy chủ."""


@contextmanager
def client_io():
    """Chỉ bọc lệnh đọc/ghi socket của phía gọi. Lỗi kết nối ở nơi khác (vd. dịch vụ ngoài) vẫn là lỗi máy chủ, trả 500."""
    try:
        yield
    except ConnectionError as e:
        raise ClientGone() from e


class Handler(BaseHTTPRequestHandler):
    server_version = 'StudyTaskAPI'
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *a):
        sys.stderr.write('%s %s\n' % (self.address_string(), fmt % a))

    def handle_one_request(self):
        try:
            super().handle_one_request()
        except ConnectionError:      # ngắt khi đang gửi dòng yêu cầu, tiêu đề, hoặc khi nhận trang lỗi của http.server
            self.client_gone()

    def client_gone(self):
        self.close_connection = True
        # Không ghi dạng "... HTTP/1.1" <mã> để health-check.sh không đếm dòng này là một yêu cầu hay một lỗi
        self.log_message('CLIENT-GONE %s %s: phía gọi đã đóng kết nối', getattr(self, 'command', None) or '-', getattr(self, 'path', '-'))

    def end_headers(self):
        with client_io():
            super().end_headers()

    def write(self, data):
        with client_io():
            self.wfile.write(data)

    # tiện ích
    def ip(self):
        return self.headers.get('CF-Connecting-IP') or self.headers.get('X-Real-IP') or self.client_address[0]

    def body(self, limit):
        n = int(self.headers.get('Content-Length') or 0)
        if n > limit:
            raise ApiError(413, 'too-large', 'Dữ liệu quá lớn.')
        with client_io():
            return self.rfile.read(n)

    def json_body(self):
        try:
            v = json.loads(self.body(MAX_JSON) or b'{}')
        except ValueError:
            raise ApiError(400, 'bad-json', 'JSON không hợp lệ.')
        if not isinstance(v, dict):
            raise ApiError(400, 'bad-json', 'Cần một đối tượng JSON.')
        return v

    def send(self, status, obj, headers=None):
        raw = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.write(raw)

    def send_private_file(self, path, stored):
        """Trả tệp chỉ dành cho người có quyền (đã kiểm tra trước khi gọi): không cho lưu đệm."""
        if not os.path.isfile(path):
            raise ApiError(404, 'not-found', 'Không tìm thấy.')
        with open(path, 'rb') as f:
            data = f.read()
        ext = stored.rsplit('.', 1)[-1].lower()
        inline = ext in ('pdf', 'png', 'jpg', 'jpeg', 'gif', 'webp')
        self.send_response(200)
        self.send_header('Content-Type', INLINE_TYPES.get(ext, 'application/octet-stream'))
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Content-Disposition', ('inline' if inline else 'attachment') + f'; filename="{stored}"')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'private, no-store')
        self.end_headers()
        self.write(data)

    def current_user(self):
        c = cookies.SimpleCookie(self.headers.get('Cookie') or '')
        if 'st_session' not in c:
            return None
        r = db().execute('SELECT s.uid, a.username, s.expires FROM sessions s JOIN accounts a ON a.uid=s.uid WHERE s.token=?',
                         (c['st_session'].value,)).fetchone()
        if not r or r[2] < time.time():
            return None
        return {'uid': r[0], 'username': r[1]}

    def cookie(self, token, max_age):
        secure = '; Secure' if self.headers.get('X-Forwarded-Proto') == 'https' or self.headers.get('CF-Visitor') else ''
        return {'Set-Cookie': f'st_session={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age={max_age}{secure}'}

    def same_origin_ok(self):
        o = self.headers.get('Origin')
        return not o or urlparse(o).netloc == self.headers.get('Host')

    def need_user(self):
        u = self.current_user()
        if not u:
            raise ApiError(401, 'unauthenticated', 'Chưa đăng nhập.')
        return u

    def send_library_error_page(self, e):
        """Trang HTML báo lỗi khi mở sách của Thư viện bằng trình duyệt (chưa đăng nhập / không có sách). Mã trạng thái giữ nguyên."""
        if e.status == 401:
            title, text = 'Cần đăng nhập để đọc sách', 'Sách trong Thư viện chỉ dành cho tài khoản StudyTask. Hãy đăng nhập, rồi mở lại sách từ trang Thư viện.'
            btn = 'Đăng nhập'
        else:
            title, text = 'Không tìm thấy sách', 'Sách này không có trong Thư viện hoặc đã được gỡ. Hãy chọn sách khác ở trang Thư viện.'
            btn = 'Về trang Thư viện'
        page = ('<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<title>{html.escape(title)} – StudyTask</title><style>'
                'body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#f4f6fb;'
                'font-family:"Segoe UI",Roboto,Arial,sans-serif;color:#2d3748;padding:16px;box-sizing:border-box}'
                '.box{background:#fff;max-width:420px;width:100%;border-radius:12px;box-shadow:0 4px 20px rgba(0,0,0,.08);padding:32px;text-align:center}'
                '.icon{font-size:44px;line-height:1;margin-bottom:12px}h1{font-size:20px;margin:0 0 10px}p{margin:0 0 22px;color:#5a6474;line-height:1.5}'
                'a{display:inline-block;background:#4e73df;color:#fff;text-decoration:none;padding:10px 22px;border-radius:8px;font-weight:600}'
                f'</style></head><body><div class="box"><div class="icon">{"&#128274;" if e.status == 401 else "&#128214;"}</div>'
                f'<h1>{html.escape(title)}</h1><p>{html.escape(text)}</p><a href="/">{html.escape(btn)}</a></div></body></html>').encode('utf-8')
        self.send_response(e.status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(page)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.write(page)

    def dispatch(self, method):
        try:
            try:
                if method != 'GET' and not self.same_origin_ok():
                    raise ApiError(403, 'bad-origin', 'Origin không hợp lệ.')
                path = urlparse(self.path)
                parts = [unquote(p) for p in path.path.strip('/').split('/')]
                if parts[:1] != ['api']:
                    raise ApiError(404, 'not-found', 'Không tìm thấy.')
                parts = parts[1:]
                if method == 'GET' and parts == ['events']:
                    return self.stream_events()
                with _lock:
                    return self.route(method, parts, parse_qs(path.query))
            except ApiError as e:
                self.send(e.status, {'error': {'code': e.code, 'message': e.message}})
            except ClientGone:
                raise
            except Exception as e:   # lỗi không lường trước
                sys.stderr.write('ERROR %r\n' % (e,))
                self.send(500, {'error': {'code': 'internal', 'message': 'Lỗi máy chủ.'}})
        except ClientGone:   # kể cả khi đang gửi phản hồi báo lỗi; dữ liệu đã ghi trước đó vẫn giữ nguyên
            self.client_gone()

    do_GET = lambda self: self.dispatch('GET')
    do_POST = lambda self: self.dispatch('POST')
    do_PUT = lambda self: self.dispatch('PUT')
    do_DELETE = lambda self: self.dispatch('DELETE')

    def stream_events(self):
        with _lock:
            u = self.need_user()
            role = role_of(u)
        q = queue.Queue(maxsize=200)
        sub_add(u['uid'], role, q)
        try:
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream; charset=utf-8')
            self.send_header('Cache-Control', 'no-cache, no-transform')
            self.send_header('X-Accel-Buffering', 'no')
            self.send_header('Connection', 'close')
            self.end_headers()
            self.close_connection = True
            self.wfile.write(sse({'type': 'hello', 'supportOnline': support_online()}))
            self.wfile.flush()
            while True:
                try:
                    chunk = sse(q.get(timeout=20))
                except queue.Empty:
                    chunk = b': ping\n\n'
                self.wfile.write(chunk)
                self.wfile.flush()
        except OSError:
            pass
        finally:
            sub_remove(u['uid'], role, q)

    def route(self, method, p, q):
        # ── xác thực ──
        if p == ['auth', 'login'] and method == 'POST':
            ip = self.ip()
            if too_many_attempts(ip):
                raise ApiError(429, 'auth/too-many-requests', 'Đăng nhập sai quá nhiều lần. Thử lại sau vài phút.')
            b = self.json_body()
            uid = check_login(str(b.get('username', b.get('email', ''))), str(b.get('password', '')))
            if not uid:
                _attempts.setdefault(ip, []).append(time.time())
                raise ApiError(401, 'auth/invalid-credential', 'Tên đăng nhập hoặc mật khẩu không đúng.')
            token = secrets.token_urlsafe(32)
            db().execute('INSERT INTO sessions VALUES (?,?,?)', (token, uid, time.time() + SESSION_TTL))
            username = db().execute('SELECT username FROM accounts WHERE uid=?', (uid,)).fetchone()[0]
            return self.send(200, {'user': {'uid': uid, 'username': username}}, self.cookie(token, SESSION_TTL))
        if p == ['auth', 'logout'] and method == 'POST':
            c = cookies.SimpleCookie(self.headers.get('Cookie') or '')
            if 'st_session' in c:
                db().execute('DELETE FROM sessions WHERE token=?', (c['st_session'].value,))
                db().execute('DELETE FROM push_subs WHERE session=?', (c['st_session'].value,))      # đăng xuất thì thiết bị này thôi nhận push
            return self.send(200, {'ok': True}, self.cookie('', 0))
        if p == ['auth', 'me'] and method == 'GET':
            return self.send(200, {'user': self.current_user()})
        if p == ['auth', 'forgot'] and method == 'POST':
            throttle_mail(self.ip())
            if not mail_ready():
                raise ApiError(503, 'mail-not-configured', 'Máy chủ chưa cấu hình gửi email. Hãy liên hệ quản trị viên.')
            uid = find_uid(str(self.json_body().get('identifier', '')))
            row = db().execute('SELECT email FROM contact_email WHERE uid=?', (uid,)).fetchone() if uid else None
            if row:
                try:
                    code = make_code('reset', uid, row[0])
                    mail_send(row[0], 'StudyTask – mã đặt lại mật khẩu',
                              f'Mã đặt lại mật khẩu StudyTask của bạn là: {code}\n\nMã có hiệu lực 15 phút. '
                              'Nếu bạn không yêu cầu, hãy bỏ qua email này – mật khẩu của bạn không thay đổi.')
                except ApiError as e:
                    if e.code != 'too-soon':
                        raise
            return self.send(200, {'ok': True})     # luôn trả lời giống nhau để không lộ tài khoản nào tồn tại
        if p == ['auth', 'reset'] and method == 'POST':
            ip = self.ip()
            if too_many_attempts(ip):
                raise ApiError(429, 'auth/too-many-requests', 'Thử sai quá nhiều lần. Thử lại sau vài phút.')
            b = self.json_body()
            uid = find_uid(str(b.get('identifier', '')))
            if len(str(b.get('newPassword', ''))) < 6:     # kiểm tra trước để không tiêu hao mã
                raise ApiError(400, 'auth/weak-password', 'Mật khẩu tối thiểu 6 ký tự.')
            try:
                if not uid:
                    raise ApiError(400, 'bad-code', 'Mã không đúng hoặc đã hết hạn.')
                sent_to = check_code('reset', uid, b.get('code', ''))
                # Mã chỉ hợp lệ khi email nhận mã VẪN là email đang liên kết (lớp phòng thủ thứ 2, kể cả khi
                # liên kết bị gỡ/đổi bằng đường khác mà không hủy mã).
                cur = db().execute('SELECT email FROM contact_email WHERE uid=?', (uid,)).fetchone()
                if not cur or cur[0].lower() != sent_to.lower():
                    raise ApiError(400, 'bad-code', 'Mã không đúng hoặc đã hết hạn.')
            except ApiError:
                _attempts.setdefault(ip, []).append(time.time())
                raise
            set_password(uid, str(b.get('newPassword', '')))     # đồng thời đăng xuất mọi phiên cũ
            return self.send(200, {'ok': True})
        if p == ['auth', 'change-password'] and method == 'POST':
            u = self.need_user()
            b = self.json_body()
            if not check_login(u['username'], str(b.get('currentPassword', ''))):
                raise ApiError(401, 'auth/wrong-password', 'Mật khẩu hiện tại không đúng.')
            set_password(u['uid'], str(b.get('newPassword', '')))
            token = secrets.token_urlsafe(32)   # set_password đã xóa phiên cũ → cấp phiên mới
            db().execute('INSERT INTO sessions VALUES (?,?,?)', (token, u['uid'], time.time() + SESSION_TTL))
            return self.send(200, {'ok': True}, self.cookie(token, SESSION_TTL))

        # ── email khôi phục + ảnh đại diện ──
        if p[:1] == ['account']:
            u = self.need_user()
            prof = doc_get('user', u['uid']) or {}
            if p == ['account'] and method == 'GET':
                row = db().execute('SELECT email FROM contact_email WHERE uid=?', (u['uid'],)).fetchone()
                return self.send(200, {'username': u['username'], 'recoveryEmail': row[0] if row else None,
                                       'avatar': prof.get('avatar', ''), 'mailReady': mail_ready()})
            if p == ['account', 'email'] and method == 'POST':
                b = self.json_body()
                email = str(b.get('email', '')).strip().lower()
                if not EMAIL_RE.match(email) or len(email) > 254:
                    raise ApiError(400, 'bad-email', 'Email không hợp lệ.')
                if not check_login(u['username'], str(b.get('password', ''))):
                    raise ApiError(401, 'auth/wrong-password', 'Mật khẩu hiện tại không đúng.')
                if db().execute('SELECT 1 FROM contact_email WHERE email=? AND uid<>?', (email, u['uid'])).fetchone():
                    raise ApiError(409, 'email-in-use', 'Email này đã được dùng cho tài khoản khác.')
                throttle_mail(self.ip())
                if not mail_ready():
                    raise ApiError(503, 'mail-not-configured', 'Máy chủ chưa cấu hình gửi email. Hãy liên hệ quản trị viên.')
                code = make_code('link', u['uid'], email)
                mail_send(email, 'StudyTask – xác nhận email cá nhân',
                          f'Mã xác nhận liên kết email cá nhân với tài khoản StudyTask "{u["username"]}": {code}\n\nMã có hiệu lực 15 phút. '
                          'Nếu không phải bạn thực hiện, hãy bỏ qua email này.')
                return self.send(200, {'ok': True})
            if p == ['account', 'email', 'verify'] and method == 'POST':
                email = check_code('link', u['uid'], self.json_body().get('code', ''))
                link_email(u['uid'], email)
                return self.send(200, {'ok': True, 'recoveryEmail': email})
            if p == ['account', 'email'] and method == 'DELETE':
                if not check_login(u['username'], str(self.json_body().get('password', ''))):
                    raise ApiError(401, 'auth/wrong-password', 'Mật khẩu hiện tại không đúng.')
                unlink_email(u['uid'])
                return self.send(200, {'ok': True})
            if p == ['account', 'avatar'] and method == 'POST':
                name = (q.get('filename') or ['a.jpg'])[0]
                ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
                if ext not in ('jpg', 'jpeg', 'png', 'webp'):
                    raise ApiError(400, 'bad-file-type', 'Ảnh đại diện chỉ nhận JPG, PNG hoặc WebP.')
                data = self.body(1024 * 1024)
                if not data or not data.startswith(MAGIC[ext][0]):
                    raise ApiError(400, 'bad-file-content', 'File không phải ảnh hợp lệ.')
                stored = f'{u["uid"][:8]}_{secrets.token_hex(6)}.{ext}'
                path = os.path.join(avatar_dir(), stored)
                with open(path, 'wb') as f:
                    f.write(data)
                os.chmod(path, 0o644)
                drop_avatar_file(prof.get('avatar'))
                prof['avatar'] = f'/uploads/avatars/{stored}'
                doc_put('user', u['uid'], prof)
                return self.send(200, {'avatar': prof['avatar']})
            if p == ['account', 'avatar'] and method == 'DELETE':
                drop_avatar_file(prof.pop('avatar', ''))
                doc_put('user', u['uid'], prof)
                return self.send(200, {'ok': True})

        # ── Hồ sơ SV-GV: thông tin liên hệ của sinh viên (email, số điện thoại, mã số…) ──
        # userData và contact_email chỉ chủ tài khoản và Admin đọc được qua /api/doc, nên giáo viên không thấy email của sinh viên.
        # Điểm cuối này trả đúng các trường liên hệ cho đúng phạm vi: giáo viên chỉ nhận sinh viên thuộc lớp học phần mình dạy
        # (teaches_student), Admin/Đào tạo/Tài chính nhận mọi sinh viên. Không trả mật khẩu, ghi chú, GPA hay dữ liệu học tập.
        if p == ['directory'] and method == 'GET':
            u = self.need_user()
            role = role_of(u)
            if role not in ('admin', 'teacher', 'training', 'finance'):
                raise ApiError(403, 'permission-denied', 'Bạn không có quyền xem hồ sơ sinh viên.')
            verified = dict(db().execute('SELECT uid, email FROM contact_email').fetchall())
            contacts = {}
            for uid, raw in db().execute("SELECT id, data FROM docs WHERE col='user'").fetchall():
                acct = json.loads(raw)
                if acct.get('role') != 'student':
                    continue
                if role == 'teacher' and not teaches_student(u['uid'], uid):
                    continue
                prof = (doc_get('userData', uid) or {}).get('profile') or {}
                row = {'email': prof.get('email') or verified.get(uid) or '',
                       'phone': prof.get('phone') or acct.get('phone') or '',
                       'studentId': prof.get('studentId') or acct.get('studentId') or '', 'faculty': prof.get('faculty') or '',
                       'major': prof.get('major') or ''}
                contacts[uid] = {k: str(v) for k, v in row.items() if v}
            return self.send(200, {'contacts': contacts})

        # ── Web Push: khóa công khai, lưu / xóa đăng ký của thiết bị này ──
        if p[:1] == ['push']:
            u = self.need_user()
            keys = vapid_keys()
            webpush = webpush_mod()
            if p == ['push', 'key'] and method == 'GET':
                return self.send(200, {'enabled': bool(keys), 'publicKey': webpush.b64e(keys[1]) if keys else ''})
            if p == ['push', 'subscribe'] and method == 'POST':
                if not keys:
                    raise ApiError(503, 'push-unavailable', 'Máy chủ chưa bật thông báo đẩy.')
                b = self.json_body()
                k = b.get('keys') if isinstance(b.get('keys'), dict) else {}
                ep = b.get('endpoint')
                if not webpush.endpoint_ok(ep, PUSH_TEST_HOSTS) or not webpush.keys_ok(k.get('p256dh'), k.get('auth')):
                    raise ApiError(400, 'bad-subscription', 'Đăng ký thông báo không hợp lệ.')
                token = cookies.SimpleCookie(self.headers.get('Cookie') or '')['st_session'].value
                with _lock:
                    db().execute('DELETE FROM push_subs WHERE session NOT IN (SELECT token FROM sessions)')     # dọn đăng ký của phiên đã hết
                    db().execute('INSERT OR REPLACE INTO push_subs VALUES (?,?,?,?,?,?,?)',
                                 (ep, u['uid'], k['p256dh'], k['auth'], token, (self.headers.get('User-Agent') or '')[:200], time.time()))
                    db().execute('DELETE FROM push_subs WHERE uid=? AND endpoint NOT IN '
                                 '(SELECT endpoint FROM push_subs WHERE uid=? ORDER BY created DESC LIMIT ?)', (u['uid'], u['uid'], PUSH_MAX_PER_USER))
                return self.send(200, {'ok': True})
            if p == ['push', 'unsubscribe'] and method == 'POST':
                db().execute('DELETE FROM push_subs WHERE endpoint=? AND uid=?', (str(self.json_body().get('endpoint') or ''), u['uid']))
                return self.send(200, {'ok': True})

        # ── liên hệ (chat): hộp thư đơn vị dùng chung, hộp thư riêng của từng giáo viên ──
        if p[:1] == ['chat']:
            u = self.need_user()
            uid = u['uid']
            role = role_of(u)
            own = own_box(uid, role)

            def conversation(thread):
                """(thread, box, là_bên_nhận). Có `thread` của người khác = đang ở hộp thư của mình; không thì là người hỏi."""
                if own and thread and thread != uid:
                    return thread, own, True
                if role == 'admin':
                    raise ApiError(400, 'bad-request', 'Thiếu thread.')
                return uid, None, False

            if p == ['chat', 'status'] and method == 'GET':
                inbox = db().execute('SELECT COUNT(*) FROM chat WHERE box=? AND from_staff=0 AND read=0', (own,)).fetchone()[0] if own else 0
                mine = db().execute('SELECT COUNT(*) FROM chat WHERE thread=? AND from_staff=1 AND read=0', (uid,)).fetchone()[0]
                return self.send(200, {'unread': inbox + mine, 'inbox': inbox, 'mine': mine, 'supportOnline': support_online()})
            if p == ['chat', 'boxes'] and method == 'GET':
                return self.send(200, {'boxes': [] if role == 'admin' else chat_boxes(uid, role)})
            if p == ['chat', 'students'] and method == 'GET':     # giáo viên chọn sinh viên để nhắn trước
                if role != 'teacher':
                    raise ApiError(403, 'permission-denied', 'Chỉ giáo viên dùng danh sách này.')
                out = []
                for sid, raw in db().execute("SELECT id, data FROM docs WHERE col='user'").fetchall():
                    pr = json.loads(raw)
                    if pr.get('role') == 'student' and teaches_student(uid, sid):
                        out.append({'uid': sid, 'name': pr.get('name', ''), 'username': pr.get('username', ''),
                                    'avatar': pr.get('avatar', ''), 'className': pr.get('className') or pr.get('classId') or ''})
                return self.send(200, {'students': out})
            if p == ['chat', 'threads'] and method == 'GET':
                if not own:
                    raise ApiError(403, 'permission-denied', 'Bạn không có hộp thư nhận tin.')
                rows = db().execute('''SELECT thread, SUM(CASE WHEN from_staff=0 AND read=0 THEN 1 ELSE 0 END) FROM chat
                      WHERE box=? GROUP BY thread ORDER BY MAX(id) DESC LIMIT 200''', (own,)).fetchall()
                online = {x for x in _subs}
                out = []
                for th, unread in rows:
                    pr = doc_get('user', th) or {}
                    out.append({'thread': th, 'name': pr.get('name', '(đã xóa)'), 'role': pr.get('role', ''), 'avatar': pr.get('avatar', ''),
                                'username': pr.get('username', ''), 'unread': unread or 0, 'last': chat_last(th, own), 'online': th in online})
                return self.send(200, {'threads': out})
            if p == ['chat', 'messages'] and method == 'GET':
                thread, box, _ = conversation((q.get('thread') or [''])[0])
                box = box or (q.get('box') or ['admin'])[0]
                after = int((q.get('after') or ['0'])[0] or 0)
                rows = db().execute(f'SELECT {CHAT_COLS} FROM chat WHERE thread=? AND box=? AND id>? ORDER BY id LIMIT 300',
                                    (thread, box, after)).fetchall()
                return self.send(200, {'messages': [chat_msg(r) for r in rows], 'supportOnline': support_online()})
            if p == ['chat', 'upload'] and method == 'POST':
                name = (q.get('filename') or ['file'])[0].replace('\\', '/').rsplit('/', 1)[-1][-120:]
                ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
                if ext not in CHAT_EXTS:
                    raise ApiError(400, 'bad-file-type', 'Tệp đính kèm chỉ nhận: ' + ', '.join('.' + x for x in sorted(CHAT_EXTS)) + '.')
                now = time.time()
                stale = [r[0] for r in db().execute('SELECT stored FROM chat_files WHERE msg IS NULL AND created<?', (now - 86400,)).fetchall()]
                db().execute('DELETE FROM chat_files WHERE msg IS NULL AND created<?', (now - 86400,))
                remove_chat_files(stale)
                if db().execute('SELECT COUNT(*) FROM chat_files WHERE uid=? AND created>?', (uid, now - 86400)).fetchone()[0] >= CHAT_UPLOADS_PER_DAY:
                    raise ApiError(429, 'too-many-requests', f'Mỗi tài khoản gửi tối đa {CHAT_UPLOADS_PER_DAY} tệp mỗi ngày.')
                data = self.body(MAX_CHAT_FILE)
                if not data:
                    raise ApiError(400, 'empty', 'File rỗng.')
                sig = MAGIC.get(ext)
                if sig and not data.startswith(sig):
                    raise ApiError(400, 'bad-file-content', f'Nội dung file không đúng định dạng .{ext}.')
                stored = f'{secrets.token_hex(16)}.{ext}'
                folder = os.path.join(DATA_DIR, CHAT_DIR_NAME)
                os.makedirs(folder, mode=0o700, exist_ok=True)
                with open(os.path.join(folder, stored), 'wb') as f:
                    f.write(data)
                db().execute('INSERT INTO chat_files VALUES (?,?,?,?,?,NULL)', (stored, uid, name, len(data), now))
                return self.send(200, {'id': stored, 'name': name, 'size': len(data)})
            if p == ['chat', 'messages'] and method == 'POST':
                b = self.json_body()
                text = str(b.get('text', '')).strip()
                files = b.get('files') or []
                if not isinstance(files, list) or len(files) > CHAT_FILES_MAX or len(set(map(str, files))) != len(files):
                    raise ApiError(400, 'bad-message', f'Mỗi tin kèm tối đa {CHAT_FILES_MAX} tệp.')
                if (not text and not files) or len(text) > 2000:
                    raise ApiError(400, 'bad-message', 'Tin nhắn phải từ 1 đến 2000 ký tự hoặc có tệp đính kèm.')
                for f in files:      # chỉ đính tệp do chính mình tải lên và chưa dùng ở tin khác
                    if not db().execute('SELECT 1 FROM chat_files WHERE stored=? AND uid=? AND msg IS NULL', (str(f), uid)).fetchone():
                        raise ApiError(400, 'bad-file', 'Tệp đính kèm không hợp lệ, hãy chọn lại.')
                thread, box, staff = conversation(str(b.get('thread') or ''))
                if staff:
                    if not doc_get('user', thread):
                        raise ApiError(404, 'not-found', 'Không tìm thấy người dùng.')
                    if not chat_last(thread, box) and not can_start(uid, role, thread):
                        raise ApiError(403, 'permission-denied', 'Bạn chỉ nhắn được người đã nhắn cho bạn hoặc sinh viên bạn đang dạy.')
                else:
                    box = str(b.get('box') or 'admin')
                    if not can_contact(uid, role, box):
                        raise ApiError(403, 'permission-denied', 'Bạn không gửi được tin cho nơi nhận này.')
                now = time.time()
                lst = [t for t in _chat_rate.get(uid, []) if now - t < 60]
                if len(lst) >= 20:
                    raise ApiError(429, 'too-many-requests', 'Bạn gửi quá nhanh, vui lòng chậm lại.')
                _chat_rate[uid] = lst + [now]
                cur = db().execute('INSERT INTO chat (thread,sender,from_staff,text,ts,read,box) VALUES (?,?,?,?,?,0,?)',
                                   (thread, uid, 1 if staff else 0, text, now, box))
                for f in files:
                    db().execute('UPDATE chat_files SET msg=? WHERE stored=?', (cur.lastrowid, str(f)))
                msg = chat_msg((cur.lastrowid, thread, uid, 1 if staff else 0, text, now, 0, box))
                sender = doc_get('user', uid) or {}
                publish(box_members(box) | {thread}, {'type': 'chat', 'thread': thread, 'box': box, 'boxName': box_name(box), 'msg': msg,
                                                      'fromName': sender.get('name', ''), 'fromRole': sender.get('role', '')})
                threading.Thread(target=push_notify_chat, args=(uid, thread, box, bool(staff), text, len(files)), daemon=True).start()
                return self.send(200, {'message': msg})
            if p == ['chat', 'read'] and method == 'POST':
                b = self.json_body()
                thread, box, staff = conversation(str(b.get('thread') or ''))
                box = box or str(b.get('box') or 'admin')
                db().execute('UPDATE chat SET read=1 WHERE thread=? AND box=? AND from_staff=?', (thread, box, 0 if staff else 1))
                publish(box_members(box) | {thread}, {'type': 'read', 'thread': thread, 'box': box, 'by': 'staff' if staff else 'user'})
                return self.send(200, {'ok': True})

        # ── tải tệp đính kèm tin nhắn: người tải lên, người hỏi trong hội thoại, hoặc bên nhận của đúng hộp thư đó ──
        if len(p) == 3 and p[:2] == ['files', 'chat'] and method == 'GET':
            u = self.need_user()
            stored = p[2]
            row = db().execute('SELECT f.uid, f.name, c.thread, c.box FROM chat_files f LEFT JOIN chat c ON c.id=f.msg WHERE f.stored=?',
                               (stored,)).fetchone() if CHAT_NAME.fullmatch(stored) else None
            if not row:
                raise ApiError(404, 'not-found', 'Không tìm thấy.')
            if u['uid'] not in (row[0], row[2]) and (row[3] is None or own_box(u['uid'], role_of(u)) != row[3]):
                raise ApiError(403, 'permission-denied', 'Bạn không có quyền xem tệp này.')
            path = os.path.join(DATA_DIR, CHAT_DIR_NAME, stored)
            if not os.path.isfile(path):
                raise ApiError(404, 'not-found', 'Không tìm thấy.')
            with open(path, 'rb') as f:
                data = f.read()
            ext = stored.rsplit('.', 1)[-1]
            self.send_response(200)
            self.send_header('Content-Type', INLINE_TYPES.get(ext, 'application/octet-stream'))
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Content-Disposition', ('inline' if ext in INLINE_TYPES else 'attachment') + f"; filename*=UTF-8''{quote(row[1])}")
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Cache-Control', 'private, no-store')
            self.end_headers()
            self.write(data)
            return

        # ── Dữ liệu cũ: Admin xem trước, tải bản trích lục, rồi xóa (học phần đã kết thúc ngoài khoảng hiển thị) ──
        if p == ['admin', 'old-data'] and method == 'GET':
            u = self.need_user()
            if role_of(u) != 'admin':
                raise ApiError(403, 'permission-denied', 'Chỉ Admin được dọn dữ liệu cũ.')
            plan = old_data_plan(check_purge_before((q.get('before') or [''])[0]))
            if (q.get('export') or [''])[0] == '1':
                return self.send(200, old_data_export(plan), {'Content-Disposition':
                                 f"attachment; filename=\"du-lieu-cu-truoc-{plan['before']}.json\""})
            return self.send(200, old_data_summary(plan))
        if p == ['admin', 'old-data', 'purge'] and method == 'POST':
            u = self.need_user()
            if role_of(u) != 'admin':
                raise ApiError(403, 'permission-denied', 'Chỉ Admin được dọn dữ liệu cũ.')
            b = self.json_body()
            plan = old_data_plan(check_purge_before(b.get('before')))
            if not plan['subjects']:
                raise ApiError(400, 'nothing', 'Không có học phần đã kết thúc nào trước năm học này.')
            if b.get('expect') != plan['total']:
                raise ApiError(409, 'changed', 'Dữ liệu đã thay đổi từ lúc xem trước. Hãy xem trước và tải bản trích lục lại.')
            name, files = purge_old_data(plan, u['uid'])
            return self.send(200, {'ok': True, 'counts': plan['counts'], 'export': name, 'files': len(files)})

        # ── [D3] mục 14: nhập danh sách lớp (chỉ Admin và Phòng Đào tạo; giáo viên chỉ xem) ──
        if p == ['admin', 'import-students'] and method == 'POST':
            u = self.need_user()
            if role_of(u) not in ('admin', 'training'):
                raise ApiError(403, 'permission-denied', 'Chỉ Admin và Phòng Đào tạo được nhập danh sách lớp.')
            rows = self.json_body().get('rows')
            if not isinstance(rows, list) or not 0 < len(rows) <= 500:
                raise ApiError(400, 'bad-request', 'Danh sách trống hoặc quá 500 dòng.')
            today_s, out = time.strftime('%Y-%m-%d'), []
            for r in rows:
                if not isinstance(r, dict):
                    out.append({'mssv': '', 'status': 'invalid'}); continue
                mssv, name = str(r.get('mssv', '')).strip(), str(r.get('name', '')).strip()
                cid, cohort = str(r.get('classId', '')).strip().upper(), str(r.get('cohort', '')).strip()
                if not re.fullmatch(r'\d{6,12}', mssv) or not 0 < len(name) <= 100 or not re.fullmatch(r'[A-Z0-9-]{2,20}', cid) \
                        or (cohort and not re.fullmatch(r'\d{4}-\d{4}', cohort)):
                    out.append({'mssv': mssv, 'status': 'invalid'}); continue
                pw = secrets.token_urlsafe(8)
                prof = {'name': name, 'role': 'student', 'subjectIds': [], 'createdAt': today_s, 'studentId': mssv,
                        'classId': cid, 'className': cid, 'importedBy': u['uid']}
                if cohort: prof['cohort'] = cohort
                try:
                    uid = create_account('sv' + mssv, pw, prof)
                except ApiError as e:
                    out.append({'mssv': mssv, 'status': 'exists' if e.code == 'auth/username-already-in-use' else 'invalid'}); continue
                out.append({'mssv': mssv, 'status': 'created', 'uid': uid, 'username': 'sv' + mssv, 'password': pw})
            return self.send(200, {'results': out})

        # ── quản trị tài khoản ──
        if p[:2] == ['admin', 'users']:
            u = self.need_user()
            if role_of(u) != 'admin':
                raise ApiError(403, 'permission-denied', 'Chỉ quản trị viên được thực hiện.')
            if len(p) == 2 and method == 'POST':
                b = self.json_body()
                prof = b.get('profile') or {}
                allowed = {k: prof[k] for k in ('name', 'role', 'subjectIds', 'phone', 'expiresAt') if k in prof}
                allowed.setdefault('name', b.get('username', b.get('email')))
                allowed.setdefault('role', 'student')
                allowed.setdefault('subjectIds', [])
                allowed['createdAt'] = time.strftime('%Y-%m-%d')
                err = teacher_limit_error(None, {}, allowed)
                if err:
                    raise ApiError(409, 'teacher-limit', err)
                uid = create_account(str(b.get('username', b.get('email', ''))), str(b.get('password', '')), allowed)
                return self.send(200, {'uid': uid})
            if len(p) == 4 and p[3] == 'password' and method == 'POST':
                if not db().execute('SELECT 1 FROM accounts WHERE uid=?', (p[2],)).fetchone():
                    raise ApiError(404, 'not-found', 'Không tìm thấy tài khoản.')
                npw = self.json_body().get('newPassword', '')
                set_password(p[2], npw if isinstance(npw, str) else '')
                return self.send(200, {'ok': True})
            if len(p) == 3 and method == 'DELETE':
                drop_avatar_file((doc_get('user', p[2]) or {}).get('avatar'))
                for t in ('accounts', 'sessions', 'contact_email', 'codes'):
                    db().execute(f'DELETE FROM {t} WHERE uid=?', (p[2],))
                drop_chat_of(p[2])
                for col in ('user', 'userData', 'activities'):
                    db().execute('DELETE FROM docs WHERE col=? AND id=?', (col, p[2]))
                drop_quiz_results(p[2])
                drop_grad_files(p[2])
                return self.send(200, {'ok': True})

        # ── tài liệu ──
        if p[:1] == ['doc'] and len(p) in (2, 3, 4):
            u = self.current_user()
            col = p[1]
            if len(p) == 2 and method == 'GET':
                if col == 'user':
                    return self.send(200, {'docs': user_list(u)})
                rows = db().execute('SELECT id, data FROM docs WHERE col=?', (p[1],)).fetchall()
                out = []
                for id_, data in rows:   # lọc theo quyền đọc từng tài liệu
                    if can('read', col, id_, u):
                        d = json.loads(data)
                        if col == 'sharedData' and id_ == 'global':
                            d = project_shared(u, d)
                        elif col == 'activities':
                            d = project_activities(u, id_, d)
                        elif col == 'graduationApps':
                            d = grad_view(id_, d)
                        elif col == 'theses':
                            d = thesis_view(u, role_of(u), d)
                            if d is None:
                                continue
                        out.append({'id': id_, **d})
                return self.send(200, {'docs': out})
            id_ = p[2]
            old = doc_get(col, id_)
            if len(p) == 3 and method == 'GET':
                if not can('read', col, id_, u):
                    raise ApiError(403, 'permission-denied', 'Bạn không có quyền thực hiện thao tác này.')
                data = old
                if col == 'sharedData' and id_ == 'global':
                    data = project_shared(u, old)
                elif col == 'activities':
                    data = project_activities(u, id_, old)
                elif col == 'graduationApps':
                    data = grad_view(id_, old)
                elif col == 'theses' and old is not None:
                    data = thesis_view(u, role_of(u), old)
                    if data is None:
                        raise ApiError(403, 'permission-denied', 'Bạn không có quyền thực hiện thao tác này.')
                return self.send(200, {'exists': old is not None, 'data': data})
            quiz_ops = []
            if len(p) == 3 and method == 'PUT':
                b = self.json_body()
                new = b.get('data')
                if not isinstance(new, dict):
                    raise ApiError(400, 'bad-json', 'Thiếu data.')
                merged = deep_merge(old or {}, new) if b.get('merge', True) else new
                sync_phone = None
                if col == 'userData' and u and u['uid'] == id_ and role_of(u) in LOCKED_ROLES:
                    merged = lock_profile(u, old, merged)
                    # Chỉ đồng bộ khi CHÍNH yêu cầu này gửi profile.phone (người dùng đang đổi số). `merged` còn chứa số cũ đã lưu, nên
                    # kiểm tra trên merged sẽ ghi đè user.phone mỗi khi sửa email hay dữ liệu khác. Giá trị ghi lấy từ `merged`: bản đã qua kiểm tra.
                    if isinstance(new.get('profile'), dict) and 'phone' in new['profile'] and 'phone' in (merged.get('profile') or {}):
                        sync_phone = merged['profile']['phone']
                if col == 'graduationApps':
                    merged = grad_write(id_, old or {}, new, merged)
                if col == 'sharedData' and id_ == 'global':
                    merged = strip_purged(merged)
                if col == 'sharedData' and id_ == 'global' and u and role_of(u) in STAFF:
                    merged, quiz_ops = guard_quizzes(u, role_of(u), old, merged)
                    guard_exams(old, merged)
                if not can('update' if old is not None else 'create', col, id_, u, old or {}, merged):
                    raise ApiError(403, 'permission-denied', 'Bạn không có quyền thực hiện thao tác này.')
                if col == 'sharedData' and id_ == 'global':
                    guard_shared_data(old, merged)       # sau can(): người không có quyền vẫn nhận 403 như trước
                    check_subject_removal(old, merged)
                if col == 'gradingPolicies':
                    check_grading_policy(id_, merged)
                if col == 'gradingColumns':
                    check_grading_columns(id_, merged)
                if col == 'user':
                    err = teacher_limit_error(id_, old or {}, merged)
                    if err:
                        raise ApiError(409, 'teacher-limit', err)
                apply_quiz_ops(quiz_ops, u)
                if sync_phone is None:
                    doc_put(col, id_, merged)
                else:
                    # Số điện thoại nằm ở userData.profile và user/{uid} (Danh bạ, Admin đọc ở đây): ghi cả hai trong MỘT
                    # giao dịch ở máy chủ, để giao diện báo lỗi/quá hạn giữa chừng cũng không để hai nơi lệch nhau (lỗi PR35 mục 4.1)
                    db().execute('BEGIN')
                    try:
                        doc_put(col, id_, merged)
                        acct = doc_get('user', id_)
                        if acct is not None and acct.get('phone', '') != sync_phone:
                            doc_put('user', id_, {**acct, 'phone': sync_phone})
                        db().execute('COMMIT')
                    except Exception:
                        db().execute('ROLLBACK')
                        raise
                if col == 'graduationApps' and u['uid'] == id_ and merged.get('status') == 'submitted':
                    remove_grad_files([f for f, _ in grad_orphans(id_)])     # sinh viên vừa nộp: bỏ tệp phiếu không còn dùng
                return self.send(200, {'ok': True})
            if len(p) == 3 and method == 'DELETE':
                if col == 'sharedData' and id_ == 'global':
                    raise ApiError(403, 'permission-denied', 'Không được xóa toàn bộ dữ liệu dùng chung.')
                if old is None:
                    return self.send(200, {'ok': True})
                if not can('delete', col, id_, u, old):
                    raise ApiError(403, 'permission-denied', 'Bạn không có quyền thực hiện thao tác này.')
                db().execute('DELETE FROM docs WHERE col=? AND id=?', (col, id_))
                return self.send(200, {'ok': True})
            if len(p) == 4 and p[3] == 'append' and method == 'POST':   # thay arrayUnion
                b = self.json_body()
                field, value = b.get('field'), b.get('value')
                merged = dict(old or {})
                for k, v in (b.get('set') or {}).items():
                    merged[k] = v
                arr = list(merged.get(field) or [])
                if value not in arr:
                    arr.append(value)
                    if col == 'activities' and field == 'events' and len(arr) > ACTIVITY_MAX_EVENTS:
                        # Nhật ký đầy (P1): bỏ sự kiện không phải quiz, cũ nhất. Nếu phải bỏ chính sự kiện mới (nhật ký toàn quiz)
                        # thì giữ nguyên để can() từ chối (403), không trả 200 khi thực ra không ghi gì.
                        trimmed = trim_activity_events(arr)
                        if trimmed and trimmed[-1] is value:
                            arr = trimmed
                merged[field] = arr
                if col == 'sharedData' and id_ == 'global':
                    merged = strip_purged(merged)
                if col == 'sharedData' and id_ == 'global' and u and role_of(u) in STAFF:
                    merged, quiz_ops = guard_quizzes(u, role_of(u), old, merged)
                    guard_exams(old, merged)
                if not can('update' if old is not None else 'create', col, id_, u, old or {}, merged):
                    raise ApiError(403, 'permission-denied', 'Bạn không có quyền thực hiện thao tác này.')
                if col == 'sharedData' and id_ == 'global':
                    guard_shared_data(old, merged)
                    check_subject_removal(old, merged)
                if col == 'gradingPolicies':
                    check_grading_policy(id_, merged)
                if col == 'gradingColumns':
                    check_grading_columns(id_, merged)
                apply_quiz_ops(quiz_ops, u)
                doc_put(col, id_, merged)
                return self.send(200, {'ok': True})

        # ── kho đề: lưu trữ riêng các bộ câu hỏi kèm đáp án để dùng lại ──
        if p[:1] == ['quizbank']:
            u = self.need_user()
            role = role_of(u)
            if role not in ('admin', 'teacher'):
                raise ApiError(403, 'permission-denied', 'Chỉ giáo viên và quản trị viên dùng kho đề.')
            rows = [(r[0], json.loads(r[1])) for r in db().execute("SELECT id, data FROM docs WHERE col='quizBank'").fetchall()]
            if p == ['quizbank'] and method == 'GET':
                items = [d for _, d in rows if bank_visible(u, role, d)]
                items.sort(key=lambda d: d.get('updatedAt', ''), reverse=True)
                meta = [{**{k: d.get(k) for k in ('id', 'title', 'subjectId', 'source', 'ownerName', 'ownerUid', 'createdAt', 'updatedAt')},
                         'count': len(d.get('questions') or [])} for d in items]
                return self.send(200, {'items': meta})
            if p == ['quizbank'] and method == 'POST':
                b = self.json_body()
                title, subject = str(b.get('title', '')).strip(), b.get('subjectId')
                if not title or len(title) > 200 or not is_number(subject):
                    raise ApiError(400, 'bad-bank', 'Cần tiêu đề và môn học.')
                if not quiz_authorized(u, role, subject):
                    raise ApiError(403, 'permission-denied', 'Bạn không dạy môn này.')
                if sum(1 for _, d in rows if d.get('ownerUid') == u['uid']) >= BANK_MAX_ITEMS_PER_USER:
                    raise ApiError(400, 'bank-full', 'Kho đã đủ %d mục; hãy xóa bớt.' % BANK_MAX_ITEMS_PER_USER)
                now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
                item = {'id': secrets.token_hex(8), 'title': title, 'subjectId': subject,
                        'source': b.get('source') if b.get('source') in ('file', 'quiz', 'manual') else 'manual',
                        'ownerUid': u['uid'], 'ownerName': (doc_get('user', u['uid']) or {}).get('name', ''),
                        'createdAt': now, 'updatedAt': now, 'questions': bank_clean_questions(b.get('questions'))}
                doc_put('quizBank', item['id'], item)
                return self.send(200, {'id': item['id'], 'count': len(item['questions'])})
            if len(p) == 2:
                item = next((d for i, d in rows if i == p[1]), None)
                if item is None or not bank_visible(u, role, item):
                    raise ApiError(404, 'not-found', 'Không tìm thấy mục trong kho.')
                if method == 'GET':
                    return self.send(200, {'item': item})
                if role != 'admin' and item.get('ownerUid') != u['uid']:
                    raise ApiError(403, 'permission-denied', 'Chỉ người tạo hoặc quản trị viên sửa/xóa mục này.')
                if method == 'DELETE':
                    db().execute("DELETE FROM docs WHERE col='quizBank' AND id=?", (p[1],))
                    return self.send(200, {'ok': True})
                if method == 'PUT':
                    b = self.json_body()
                    if 'title' in b:
                        t = str(b['title']).strip()
                        if not t or len(t) > 200:
                            raise ApiError(400, 'bad-bank', 'Tiêu đề không hợp lệ.')
                        item['title'] = t
                    if 'questions' in b:
                        item['questions'] = bank_clean_questions(b['questions'])
                    item['updatedAt'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
                    doc_put('quizBank', p[1], item)
                    return self.send(200, {'ok': True, 'count': len(item['questions'])})
            raise ApiError(404, 'not-found', 'Không tìm thấy.')

        # ── thi trực tuyến: mã truy cập, vào phòng thi, theo dõi phòng thi ──
        if p[:1] == ['exam'] and len(p) == 3:
            u = self.need_user()
            role = role_of(u)
            shared = doc_get('sharedData', 'global') or {}
            exam = find_exam(shared, p[1])
            if exam is None:
                raise ApiError(404, 'not-found', 'Không tìm thấy lịch thi.')
            eid = str(exam.get('id'))
            if (p[2] == 'room' and method == 'GET') or (p[2] == 'code' and method == 'POST'):
                if not exam_staff_ok(u, role, exam):
                    raise ApiError(403, 'permission-denied', 'Chỉ giáo viên dạy lớp này hoặc Admin phát mã và xem phòng thi.')
                if p[2] == 'code':
                    b = self.json_body()
                    code = str(b.get('code') or '').strip()
                    if not code:
                        code = ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
                    if not EXAM_CODE_RE.fullmatch(code):
                        raise ApiError(400, 'bad-code', 'Mã truy cập gồm 4 đến 12 chữ cái hoặc chữ số.')
                    doc_put('examKeys', eid, {'examId': exam.get('id'), 'code': code, 'updatedAt': iso_utc(time.time()), 'updatedBy': u['uid']})
                    return self.send(200, {'code': code})
                # id phiên là "{lịch thi}_{uid}": lấy theo khoảng khóa để khỏi phải thoát ký tự LIKE ("`" đứng ngay sau "_" trong ASCII)
                rows = db().execute("SELECT data FROM docs WHERE col='examSessions' AND id >= ? AND id < ?", (eid + '_', eid + '`')).fetchall()
                roster = []
                for r in rows:
                    sx = json.loads(r[0])
                    if not sx.get('startedAt'):
                        continue
                    pu = doc_get('user', sx.get('uid')) or {}
                    roster.append({'uid': sx.get('uid'), 'name': pu.get('name', ''), 'username': pu.get('username', ''),
                                   'startedAt': sx.get('startedAt'), 'submittedAt': sx.get('submittedAt')})
                roster.sort(key=lambda x: x['startedAt'])
                win = exam_window(exam)
                return self.send(200, {'code': (doc_get('examKeys', eid) or {}).get('code'), 'students': roster,
                                       'start': win and iso_utc(win[0]), 'end': win and iso_utc(win[1])})
            if p[2] == 'start' and method == 'POST':
                if role != 'student':
                    raise ApiError(403, 'permission-denied', 'Chỉ sinh viên vào phòng thi để làm bài.')
                b = self.json_body()
                prof = doc_get('user', u['uid']) or {}
                quiz = next((x for x in shared.get('quizzes') or [] if isinstance(x, dict) and exam.get('quizId') is not None and str(x.get('id')) == str(exam['quizId'])), None)
                if (quiz is None or quiz_status(quiz) == 'draft'
                        or (prof.get('subjectIds') is not None and exam.get('subjectId') not in prof['subjectIds'])
                        or (exam.get('classId') and prof.get('classId') and exam['classId'] != prof['classId'])):
                    raise ApiError(404, 'not-found', 'Không tìm thấy bài thi trực tuyến của bạn.')
                if quiz_status(quiz) != 'active':
                    raise ApiError(400, 'quiz-closed', 'Bài thi đã đóng.')
                win = exam_window(exam)
                if win is None:
                    raise ApiError(409, 'exam-no-time', 'Lịch thi chưa có ngày và giờ hợp lệ.')
                now = time.time()
                if now < win[0]:
                    raise ApiError(400, 'exam-not-started', 'Chưa đến giờ thi.')
                if now > win[1]:
                    raise ApiError(400, 'exam-ended', 'Đã hết giờ làm bài thi.')
                if db().execute("SELECT 1 FROM docs WHERE col='quizResults' AND id=?", (f"{quiz['id']}_{u['uid']}",)).fetchone():
                    raise ApiError(409, 'already-submitted', 'Bạn đã nộp bài thi này rồi.')
                sx = exam_session_of(eid, u['uid']) or {'uid': u['uid'], 'examId': exam.get('id'), 'tries': 0}
                if not sx.get('startedAt'):            # lần đầu vào phòng thi: bắt buộc mã; vào lại (tải lại trang) thì không cần
                    if sx.get('lockedUntil', 0) > now:
                        raise ApiError(429, 'exam-locked', 'Nhập sai mã quá nhiều lần, thử lại sau %d giây.' % math.ceil(sx['lockedUntil'] - now))
                    key = doc_get('examKeys', eid) or {}
                    if not key.get('code'):
                        raise ApiError(409, 'exam-no-code', 'Giám thị chưa phát mã truy cập.')
                    if not str(b.get('code') or '').strip():      # chưa nhập mã (giao diện hỏi thử xem đã vào phòng thi chưa): không tính là nhập sai
                        raise ApiError(403, 'exam-code-needed', 'Cần nhập mã truy cập.')
                    if not hmac.compare_digest(str(b.get('code') or '').strip().upper().encode(), str(key['code']).upper().encode()):
                        sx['tries'] = sx.get('tries', 0) + 1
                        if sx['tries'] >= EXAM_MAX_TRIES:
                            sx['tries'], sx['lockedUntil'] = 0, now + EXAM_LOCK_SECONDS
                        doc_put('examSessions', f'{eid}_{u["uid"]}', sx)
                        raise ApiError(403, 'exam-bad-code', 'Mã truy cập không đúng.')
                    sx = {**sx, 'tries': 0, 'startedAt': iso_utc(now)}
                    doc_put('examSessions', f'{eid}_{u["uid"]}', sx)
                return self.send(200, {'quiz': quiz_strip(quiz), 'startedAt': sx['startedAt'], 'endsAt': iso_utc(win[1]), 'serverNow': iso_utc(now)})
            raise ApiError(404, 'not-found', 'Không tìm thấy.')

        # ── trắc nghiệm (V3): máy chủ chấm và ghi điểm ──
        if p[:1] == ['quiz']:
            u = self.need_user()
            role = role_of(u)
            if p == ['quiz', 'mine'] and method == 'GET':       # kết quả chính thức của chính mình
                rows = db().execute("SELECT data FROM docs WHERE col='quizResults'").fetchall()
                mine = [d for d in (json.loads(r[0]) for r in rows) if d.get('uid') == u['uid']]
                return self.send(200, {'results': mine})
            if p == ['quiz', 'results'] and method == 'GET':    # điểm chính thức của mọi đề trong phạm vi quyền, cho Bảng điểm và Báo cáo lớp
                if role not in ('admin', 'teacher', 'training'):     # đào tạo cần điểm này để đối chiếu khi xét tốt nghiệp
                    raise ApiError(403, 'permission-denied', 'Chỉ Admin, giáo viên và Phòng Đào tạo xem điểm trắc nghiệm của lớp.')
                tprof = doc_get('user', u['uid']) or {}
                tsubs = set(tprof.get('subjectIds') or []) if role == 'teacher' else None
                secs = teacher_sections(tprof) if role == 'teacher' else None
                rows = db().execute("SELECT data FROM docs WHERE col='quizResults'").fetchall()
                people, out = {}, []
                for d in (json.loads(r[0]) for r in rows):
                    if tsubs is not None and d.get('subjectId') not in tsubs:     # cùng quy tắc với quiz_authorized
                        continue
                    pu = people.get(d.get('uid'))
                    if pu is None:
                        pu = people[d.get('uid')] = doc_get('user', d.get('uid')) or {}
                    if secs is not None and pu.get('classId') and (pu['classId'], d.get('subjectId')) not in secs:
                        continue      # cùng môn nhưng lớp học phần khác: không thuộc phạm vi giáo viên này
                    out.append({'uid': d.get('uid'), 'name': pu.get('name', ''), 'username': pu.get('username', ''),
                                'quizId': d.get('quizId'), 'subjectId': d.get('subjectId'), 'score': d.get('score'),
                                'correct': d.get('correct'), 'total': d.get('total'), 'submittedAt': d.get('submittedAt'),
                                'migrated': bool(d.get('migrated'))})      # không kèm `answers`: Bảng điểm chỉ cần điểm
                return self.send(200, {'results': out})
            if len(p) == 3 and p[2] == 'results' and method == 'GET':   # giáo viên dạy môn / Admin xem kết quả của đề
                shared = doc_get('sharedData', 'global') or {}
                quiz = next((x for x in shared.get('quizzes') or [] if isinstance(x, dict) and str(x.get('id')) == p[1]), None)
                if not quiz or not quiz_authorized(u, role, quiz.get('subjectId')):
                    raise ApiError(403, 'permission-denied', 'Bạn không có quyền xem kết quả của đề này.')
                rows = db().execute("SELECT data FROM docs WHERE col='quizResults'").fetchall()
                res = [d for d in (json.loads(r[0]) for r in rows) if str(d.get('quizId')) == p[1]]
                secs = teacher_sections(doc_get('user', u['uid'])) if role == 'teacher' else None
                out = []
                for d in res:      # tên sinh viên để giáo viên đối chiếu khi có khiếu nại
                    pu = doc_get('user', d.get('uid')) or {}
                    # giáo viên đã phân theo lớp chỉ xem kết quả của sinh viên thuộc lớp học phần mình dạy (cùng môn nhưng lớp khác thì không)
                    if secs is not None and pu.get('classId') and (pu['classId'], quiz.get('subjectId')) not in secs:
                        continue
                    d['name'], d['username'] = pu.get('name', ''), pu.get('username', '')
                    out.append(d)
                return self.send(200, {'results': out})
            if len(p) == 3 and p[2] == 'archive' and method == 'GET':    # bản lưu của đề đúng như đã giao cho sinh viên
                shared = doc_get('sharedData', 'global') or {}
                quiz = next((x for x in shared.get('quizzes') or [] if isinstance(x, dict) and str(x.get('id')) == p[1]), None)
                if not quiz or not quiz_authorized(u, role, quiz.get('subjectId')):
                    raise ApiError(403, 'permission-denied', 'Bạn không có quyền xem đề này.')
                arc = doc_get('quizArchive', p[1])
                if arc is None and quiz_status(quiz) != 'draft':    # đề mở trước khi có bản lưu: đề đang mở là bất biến nên bản hiện tại chính là bản đã giao
                    arc = {'quizId': quiz.get('id'), 'subjectId': quiz.get('subjectId'), 'activatedAt': None, 'activatedBy': None,
                           'note': 'Đề mở trước khi có bản lưu lúc mở; đề đang mở/đã đóng không sửa được nên đây là bản đã giao.',
                           'quiz': quiz_merge(quiz, doc_get('quizKeys', p[1]))}
                if arc is None:
                    raise ApiError(404, 'not-found', 'Đề còn là bản nháp, chưa có bản lưu.')
                return self.send(200, {'archive': arc})
            if len(p) == 3 and p[2] == 'submit' and method == 'POST':
                if role != 'student':
                    raise ApiError(403, 'permission-denied', 'Chỉ sinh viên nộp bài trắc nghiệm.')
                b = self.json_body()                    # chỉ lấy `answers`; score, uid, subjectId do client gửi bị bỏ qua
                shared = doc_get('sharedData', 'global') or {}
                quiz = next((x for x in shared.get('quizzes') or [] if isinstance(x, dict) and str(x.get('id')) == p[1]), None)
                prof = doc_get('user', u['uid']) or {}
                if (not quiz or quiz_status(quiz) == 'draft'
                        or (prof.get('subjectIds') is not None and quiz.get('subjectId') not in prof['subjectIds'])):
                    raise ApiError(404, 'not-found', 'Không tìm thấy đề hoặc bạn không học môn này.')
                if quiz_status(quiz) != 'active':
                    raise ApiError(400, 'quiz-closed', 'Đề đã đóng.')
                linked = [e for e in shared.get('exams') or [] if isinstance(e, dict) and str(e.get('quizId')) == p[1]
                          and (not e.get('classId') or not prof.get('classId') or e['classId'] == prof['classId'])]
                session = None
                if linked:          # đề thi trực tuyến: chỉ nộp được sau khi vào phòng thi bằng mã và trong giờ thi
                    for e in linked:
                        sx = exam_session_of(e.get('id'), u['uid'])
                        win = exam_window(e)
                        if sx and sx.get('startedAt') and win:
                            session = (e, sx, win)
                            break
                    if session is None:
                        raise ApiError(403, 'exam-code-required', 'Đây là bài thi trực tuyến: hãy vào phòng thi ở trang Lịch thi và nhập mã truy cập.')
                    if time.time() > session[2][1] + EXAM_GRACE_SECONDS:
                        raise ApiError(400, 'exam-ended', 'Đã hết giờ làm bài thi.')
                elif quiz_due_passed(quiz):
                    raise ApiError(400, 'quiz-expired', 'Đã quá hạn làm bài.')
                key = doc_get('quizKeys', p[1])
                if not key:
                    raise ApiError(409, 'quiz-no-key', 'Đề chưa có khóa đáp án.')
                norm, correct, total, score = grade_quiz(quiz, key, b.get('answers'))
                now = time.time()
                result = {'uid': u['uid'], 'quizId': quiz['id'], 'subjectId': quiz.get('subjectId'), 'answers': norm,
                          'score': score, 'correct': correct, 'total': total,
                          'submittedAt': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now))}
                try:     # khóa chính (col, id) bảo đảm mỗi sinh viên chỉ nộp một lần
                    db().execute('INSERT INTO docs VALUES (?,?,?)', ('quizResults', f'{p[1]}_{u["uid"]}', json.dumps(result, ensure_ascii=False)))
                except sqlite3.IntegrityError:
                    raise ApiError(409, 'already-submitted', 'Bạn đã nộp bài này rồi.')
                if session:
                    doc_put('examSessions', f"{session[0].get('id')}_{u['uid']}", {**session[1], 'submittedAt': result['submittedAt']})
                act = doc_get('activities', u['uid']) or {}       # bản sao cho Bảng điểm / Báo cáo lớp; client không tự ghi, không xóa được (V4)
                events = list(act.get('events') or [])
                events.append({'type': 'quiz', 'at': time.strftime('%Y-%m-%d', time.gmtime(now)), 'subjectId': quiz.get('subjectId'),
                               'refId': quiz['id'], 'refTitle': str(quiz.get('title', ''))[:500], 'score': score, 'total': total, 'correct': correct})
                doc_put('activities', u['uid'], {**act, 'uid': u['uid'], 'name': prof.get('name', ''), 'username': u['username'],
                                                 'events': trim_activity_events(events)})
                return self.send(200, {'quizId': quiz['id'], 'score': score, 'correct': correct, 'total': total,
                                       'submittedAt': result['submittedAt']})
            raise ApiError(404, 'not-found', 'Không tìm thấy.')

        # ── sách điện tử của Thư viện: chỉ người đã đăng nhập tải. API kiểm tra quyền rồi nhờ nginx phát tệp (X-Accel-Redirect),
        #    nên hỗ trợ Range (đọc từng trang, tua nhanh) mà không đọc cả tệp hàng trăm MB vào bộ nhớ của API. Tệp KHÔNG nằm ở /uploads công khai. ──
        if len(p) == 3 and p[:2] == ['files', 'library'] and method == 'GET':
            bid = p[2][:-4] if p[2].endswith('.pdf') else p[2]
            try:
                self.need_user()
                book = doc_get('libraryBooks', bid) if LIBRARY_ID.fullmatch(bid) else None
                fname = (book or {}).get('file') or ''
                if not book or not LIBRARY_FILE.fullmatch(fname) or not os.path.isfile(os.path.join(LIBRARY_DIR, 'books', fname)):
                    raise ApiError(404, 'not-found', 'Không tìm thấy sách.')
            except ApiError as e:
                # Mở liên kết sách thẳng trên trình duyệt (tab mới, link chia sẻ): trả trang báo lỗi dễ đọc thay vì JSON thô
                if 'text/html' not in (self.headers.get('Accept') or ''):
                    raise
                return self.send_library_error_page(e)
            self.send_response(200)
            self.send_header('Content-Type', 'application/pdf')
            self.send_header('Content-Length', '0')
            self.send_header('X-Accel-Redirect', '/_library/' + fname)
            self.send_header('Content-Disposition', f'inline; filename="{bid}.pdf"')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Cache-Control', 'private, max-age=3600')
            self.end_headers()
            return

        # ── sinh viên hủy nộp / bỏ đánh dấu hoàn thành: DELETE /api/homework/<id>/submission ──
        if len(p) == 3 and p[0] == 'homework' and p[2] == 'submission' and method == 'DELETE':
            u = self.need_user()
            homework_for_student(u, p[1])
            return self.send(200, {'ok': True, 'removed': cancel_submission(u['uid'], p[1])})

        # ── sinh viên "Cập nhật bài nộp" bằng tệp mới: POST /api/homework/<id>/submission/prune {keep: url tệp đang nộp}.
        #    Xóa các tệp bài nộp KHÁC của chính sinh viên cho bài này (bản cũ, tệp đã chọn nhưng không nộp). Không xóa ngay lúc
        #    tải lên, vì sinh viên có thể chọn tệp rồi đóng khung mà không bấm cập nhật: khi đó bài nộp cũ vẫn phải mở được. ──
        if len(p) == 4 and p[0] == 'homework' and p[2:] == ['submission', 'prune'] and method == 'POST':
            u = self.need_user()
            homework_for_student(u, p[1])
            keep = str(self.json_body().get('keep') or '').rsplit('/', 1)[-1]
            files = submission_rows(u['uid'], p[1])
            if keep not in files:      # không đoán tệp nào đang nộp: thiếu hoặc sai `keep` thì không xóa gì
                raise ApiError(400, 'bad-keep', 'Không tìm thấy tệp bài nộp cần giữ.')
            gone = [s for s in files if s != keep]
            db().execute('BEGIN')
            try:
                for s in gone:
                    db().execute('DELETE FROM submission_files WHERE stored=?', (s,))
                db().execute('COMMIT')
            except Exception:
                db().execute('ROLLBACK')
                raise
            remove_submission_files(gone)
            return self.send(200, {'ok': True, 'removed': len(gone)})

        # ── sinh viên có thuộc đề tài nào không (để hiện mục Công bố khóa luận) ──
        if p == ['theses', 'mine'] and method == 'GET':
            uid = self.need_user()['uid']
            rows = db().execute("SELECT data FROM docs WHERE col='theses'").fetchall()
            return self.send(200, {'count': sum(uid in thesis_uids(json.loads(d)) for (d,) in rows)})

        # ── tệp minh chứng khóa luận (nginx chuyển /uploads/theses/* về đây) ──
        if len(p) == 3 and p[:2] == ['files', 'theses'] and method == 'GET':
            u = self.need_user()
            stored = p[2]
            if not SUBMISSION_NAME.fullmatch(stored):
                raise ApiError(404, 'not-found', 'Không tìm thấy.')
            if not thesis_file_readable(u, role_of(u), f'/uploads/theses/{stored}'):
                raise ApiError(403, 'permission-denied', 'Chỉ Phòng Đào tạo, Admin, sinh viên thực hiện và giảng viên hướng dẫn mở được tệp này.')
            return self.send_private_file(os.path.join(UPLOAD_DIR, 'theses', stored), stored)

        # ── tải bài nộp về: chỉ người nộp và nhân viên (nginx chuyển /uploads/submissions/* về đây); minh chứng xét tốt nghiệp: chỉ người nộp, Đào tạo, Admin ──
        if len(p) == 3 and p[:1] == ['files'] and p[1] in ('submissions', 'graduation', 'notices') and method == 'GET':
            u = self.need_user()
            stored = p[2]
            if not SUBMISSION_NAME.fullmatch(stored):
                raise ApiError(404, 'not-found', 'Không tìm thấy.')
            owner = db().execute('SELECT uid FROM submission_files WHERE stored=?', (stored,)).fetchone()
            who = ('admin', 'training') if p[1] == 'graduation' else STAFF
            if p[1] == 'notices':      # công văn, minh chứng của tin: mọi tài khoản đã đăng nhập
                who = (role_of(u),)
            if owner is None and role_of(u) not in who:     # bài đã hủy nộp hoặc đã thay bằng tệp mới: liên kết cũ là 404, không phải 403
                raise ApiError(404, 'not-found', 'Không tìm thấy.')
            if role_of(u) not in who and owner[0] != u['uid']:
                raise ApiError(403, 'permission-denied', 'Bạn không có quyền xem bài nộp này.')
            return self.send_private_file(os.path.join(UPLOAD_DIR, p[1], stored), stored)

        # ── tải file lên ──
        if p == ['upload'] and method == 'POST':
            u = self.need_user()
            role = role_of(u)
            name = (q.get('filename') or ['file'])[0]
            ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
            hw_id = (q.get('hw') or [''])[0]
            sub_dir, limit = '', MAX_UPLOAD
            grad = (q.get('purpose') or [''])[0] == 'graduation'
            notice = (q.get('purpose') or [''])[0] == 'notice'
            thesis = (q.get('purpose') or [''])[0] == 'thesis'
            if thesis:     # tệp minh chứng khóa luận: chỉ Phòng Đào tạo, Admin
                if role not in ('admin', 'training'):
                    raise ApiError(403, 'permission-denied', 'Chỉ Phòng Đào tạo và Admin tải tệp minh chứng khóa luận.')
                if ext not in THESIS_EXTS:
                    raise ApiError(400, 'bad-file-type', 'Tệp minh chứng chỉ nhận: ' + ', '.join('.' + x for x in sorted(THESIS_EXTS)) + '.')
                sub_dir, limit, hw_id = 'theses', MAX_THESIS_FILE, 'thesis'
            elif notice:     # công văn, minh chứng, biểu mẫu: chỉ người được đăng
                if not post_scopes(u, role):
                    raise ApiError(403, 'permission-denied', 'Bạn không được phân công đăng tin, biểu mẫu.')
                if ext not in NOTICE_EXTS:
                    raise ApiError(400, 'bad-file-type', 'Tệp đính kèm chỉ nhận: ' + ', '.join('.' + x for x in sorted(NOTICE_EXTS)) + '.')
                sub_dir, limit, hw_id = 'notices', MAX_NOTICE_FILE, 'notice'
            elif grad:       # minh chứng xét tốt nghiệp: chỉ sinh viên, file nhẹ, đúng định dạng
                if role != 'student':
                    raise ApiError(403, 'permission-denied', 'Chỉ sinh viên tải minh chứng xét tốt nghiệp.')
                if ext not in GRAD_EXTS:
                    raise ApiError(400, 'bad-file-type', 'Minh chứng chỉ nhận file: ' + ', '.join('.' + x for x in sorted(GRAD_EXTS)) + '. Với file nặng hơn, hãy gửi đường link.')
                if db().execute("SELECT COUNT(*) FROM submission_files WHERE uid=? AND hw='graduation'", (u['uid'],)).fetchone()[0] >= GRAD_FILES_MAX:
                    raise ApiError(400, 'too-many', f'Mỗi sinh viên tải tối đa {GRAD_FILES_MAX} file minh chứng.')
                sub_dir, limit, hw_id = 'graduation', MAX_GRAD_FILE, 'graduation'
            elif hw_id:      # sinh viên nộp bài: chỉ nhận đúng định dạng giáo viên đã chọn
                if role != 'student':
                    raise ApiError(403, 'permission-denied', 'Chỉ sinh viên nộp bài bằng cách này.')
                hw = next((h for h in (doc_get('sharedData', 'global') or {}).get('homeworks', []) if str(h.get('id')) == hw_id), None)
                if not hw or hw.get('allowSubmit') is False:
                    raise ApiError(400, 'no-submit', 'Bài tập này không nhận bài nộp.')
                prof = doc_get('user', u['uid']) or {}
                if prof.get('subjectIds') is not None and hw.get('subjectId') not in prof['subjectIds']:
                    raise ApiError(403, 'permission-denied', 'Bạn không học môn này.')
                allowed = [x.lower().lstrip('.') for x in (hw.get('allowedExts') or SUBMIT_DEFAULT)]
                allowed = [x for x in allowed if x in SUBMIT_EXTS]
                if ext not in allowed:
                    raise ApiError(400, 'bad-file-type', 'Bài tập này chỉ nhận file: ' + ', '.join('.' + x for x in allowed))
                sub_dir, limit = 'submissions', MAX_SUBMIT
            elif role not in STAFF:
                raise ApiError(403, 'permission-denied', 'Chỉ quản trị viên / giáo viên được tải file lên.')
            elif ext not in UPLOAD_EXTS:
                raise ApiError(400, 'bad-file-type', 'Định dạng file không được hỗ trợ.')
            data = self.body(limit)
            if not data:
                raise ApiError(400, 'empty', 'File rỗng.')
            sig = MAGIC.get(ext)
            if (hw_id or grad or notice or thesis) and sig and not data.startswith(sig):
                raise ApiError(400, 'bad-file-content', f'Nội dung file không đúng định dạng .{ext}.')
            stem = re.sub(r'[^A-Za-z0-9._-]+', '_', name.rsplit('.', 1)[0])[:60] or 'file'
            stored = f'{secrets.token_hex(8)}_{stem}.{ext}'
            folder = os.path.join(UPLOAD_DIR, sub_dir)
            os.makedirs(folder, mode=0o755, exist_ok=True)
            with open(os.path.join(folder, stored), 'wb') as f:
                f.write(data)
            os.chmod(os.path.join(folder, stored), 0o644)
            if sub_dir:    # ghi người nộp để chỉ họ và nhân viên mới tải lại được
                db().execute('INSERT INTO submission_files VALUES (?,?,?,?)', (stored, u['uid'], hw_id, time.time()))
            rel = f'{sub_dir}/{stored}' if sub_dir else stored
            return self.send(200, {'url': f'/uploads/{rel}', 'name': name, 'size': len(data)})

        raise ApiError(404, 'not-found', 'Không tìm thấy.')


def start_memory_trim(seconds=5):
    """Định kỳ trả phần bộ nhớ đã giải phóng về hệ điều hành (glibc trên Linux; hệ khác không làm gì).
    Mỗi lần đọc sharedData/global tạm chiếm vài chục MB; không trả thì RSS đứng ở mức cao (báo cáo 01, mục 8.4j)."""
    try:
        import ctypes
        trim = ctypes.CDLL(None).malloc_trim
    except (ImportError, OSError, AttributeError, TypeError):
        return False

    def run():
        while True:
            time.sleep(seconds)
            trim(0)

    threading.Thread(target=run, daemon=True).start()
    return True


def cli(argv):
    if argv[1:2] == ['serve'] or len(argv) == 1:
        db()
        start_memory_trim()
        srv = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
        print(f'StudyTask API tại 127.0.0.1:{PORT}, dữ liệu: {DATA_DIR}', flush=True)
        srv.serve_forever()
    elif argv[1] == 'create-user':
        _, _, username, pw, role, name = argv
        print(create_account(username, pw, {'name': name, 'role': role, 'subjectIds': [], 'phone': '',
                                         'createdAt': time.strftime('%Y-%m-%d')}))
    elif argv[1] == 'set-password':
        r = db().execute('SELECT uid FROM accounts WHERE username=?', (norm_user(argv[2]),)).fetchone()
        set_password(r[0], argv[3]); print('OK')
    elif argv[1] == 'delete-user':
        r = db().execute('SELECT uid FROM accounts WHERE username=?', (norm_user(argv[2]),)).fetchone()
        for t in ('accounts', 'sessions'):
            db().execute(f'DELETE FROM {t} WHERE uid=?', (r[0],))
        drop_chat_of(r[0])
        for col in ('user', 'userData', 'activities'):
            db().execute('DELETE FROM docs WHERE col=? AND id=?', (col, r[0]))
        drop_quiz_results(r[0])
        drop_grad_files(r[0])
        print('OK')
    elif argv[1] == 'prune-graduation':      # mặc định chỉ liệt kê; thêm --apply mới xóa. Bỏ qua tệp mới tải trong 24 giờ.
        found = grad_orphans(min_age=24 * 3600)
        for stored, owner in found:
            print(owner, stored)
        if argv[2:] == ['--apply']:
            remove_grad_files([f for f, _ in found])
            print('Đã xóa %d tệp minh chứng không còn dùng.' % len(found))
        else:
            print('%d tệp minh chứng không còn dùng (chưa xóa; thêm --apply để xóa).' % len(found))
    elif argv[1:2] == ['mail-config']:
        import getpass
        host, port, user, sender = argv[2:6]
        pw = getpass.getpass('Mật khẩu SMTP (ẩn khi gõ; với Gmail dùng "mật khẩu ứng dụng"): ')
        with open(MAIL_CFG, 'w', encoding='utf-8') as f:
            json.dump({'host': host, 'port': int(port), 'user': user, 'password': pw, 'from': sender}, f)
        os.chmod(MAIL_CFG, 0o600)
        print('Đã lưu', MAIL_CFG)
    elif argv[1:2] == ['mail-test']:
        os.environ.pop('STUDYTASK_MAIL_DEBUG', None)
        mail_send(argv[2], 'StudyTask – thử gửi email', 'Nếu bạn nhận được thư này, cấu hình gửi email đã hoạt động.')
        time.sleep(6)
        print('Đã gửi (xem lỗi, nếu có, ở dòng MAIL-ERROR phía trên).')
    else:
        print(__doc__)


if __name__ == '__main__':
    cli(sys.argv)
