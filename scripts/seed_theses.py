#!/usr/bin/env python3
"""Nạp khóa luận MẪU (dữ liệu giả lập) cho cả một khóa sinh viên, kèm tệp minh chứng lưu trên máy chủ.

Chạy TRÊN MÁY CHỦ, sau khi máy chủ đã có tài khoản sinh viên và giảng viên:

  python3 scripts/seed_theses.py --data-dir /var/lib/studytask --dry-run          # chỉ báo kế hoạch
  python3 scripts/seed_theses.py --data-dir /var/lib/studytask                    # nạp cho khóa đã học xong
  python3 scripts/seed_theses.py --data-dir /var/lib/studytask --khoa 2022-2026 --limit 50
  python3 scripts/seed_theses.py --data-dir /var/lib/studytask --lam-lai 30       # thêm sinh viên khóa trước làm lại
  python3 scripts/seed_theses.py --data-dir /var/lib/studytask --remove           # gỡ đúng dữ liệu script đã nạp

Mỗi đề tài có 1–3 sinh viên cùng ngành, chia nhóm ngẫu nhiên (theo --seed); khóa luận (theses/kl-<mã sinh viên đứng đầu>)
gắn với uid từng sinh viên, uid giảng viên hướng dẫn và một tệp PDF ghi rõ là dữ liệu mẫu.
Sinh viên khóa liền trước (còn nợ môn hoặc bảo vệ chưa đạt nên làm lại) cũng được xếp vào nhóm. Nếu máy chủ chưa có đủ,
--lam-lai N tạo thêm tài khoản sinh viên MẪU cho đủ N người (mật khẩu ngẫu nhiên, không lưu lại; --remove gỡ luôn).
Sinh viên đã có khóa luận thì bỏ qua nên chạy lại nhiều lần được; không sửa, không xóa khóa luận do người dùng tạo.
Trước khi ghi, script sao lưu CSDL sang studytask.db.bak-truoc-khoa-luan. Chỉ dùng thư viện chuẩn.
"""
import argparse, json, os, random, secrets, sqlite3, sys, time, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER_DIR = os.path.join(HERE, '..', 'server')
TAG = 'theses-v2'              # --remove gỡ mọi khóa luận có seed bắt đầu bằng 'theses-' (kể cả đợt nạp v1)
ACCOUNT_TAG = 'theses-lam-lai'  # tài khoản sinh viên mẫu khóa trước do --lam-lai tạo
OWNER = 'seed-theses'          # chủ tệp trong submission_files: không trùng tài khoản nào


def ascii_text(s):
    s = str(s).replace('đ', 'd').replace('Đ', 'D')
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()


def sample_pdf(lines):
    """PDF một trang, chữ không dấu (phông Helvetica có sẵn), đủ để mở xem."""
    esc = lambda s: ascii_text(s).replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
    body = 'BT /F1 12 Tf 60 780 Td 18 TL ' + ' '.join(f'({esc(x)}) Tj T*' for x in lines) + ' ET'
    objs = ['<< /Type /Catalog /Pages 2 0 R >>', '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
            '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
            '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>', f'<< /Length {len(body)} >>\nstream\n{body}\nendstream']
    out, offs = b'%PDF-1.4\n', []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += f'{i} 0 obj\n{o}\nendobj\n'.encode('ascii')
    xref = len(out)
    out += f'xref\n0 {len(objs) + 1}\n0000000000 65535 f \n'.encode()
    out += ''.join(f'{o:010d} 00000 n \n' for o in offs).encode()
    return out + f'trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()


def docs_of(api, col):
    return [(i, json.loads(d)) for i, d in api.db().execute('SELECT id, data FROM docs WHERE col=?', (col,)).fetchall()]


def pick_khoa(students):
    done = sorted({u.get('cohort') for _, u in students if u.get('daHocXong') and u.get('cohort')})
    if not done:
        sys.exit('Không thấy khóa nào đã học xong; chọn khóa bằng --khoa, ví dụ --khoa 2022-2026.')
    return done[-1]


def member_uids(thesis):
    return {thesis.get('studentUid')} | {m.get('uid') for m in thesis.get('members') or [] if isinstance(m, dict)}


def build(api, khoa, limit, seed, lam_lai=0):
    sys.path.insert(0, HERE)
    from seed_curriculum import BO_MON, person_name
    from seed_semester import make_topics

    users = docs_of(api, 'user')
    students = [(i, u) for i, u in users if u.get('role') == 'student']
    khoa = khoa or pick_khoa(students)
    start, end = int(khoa[:4]), int(khoa[-4:])
    prev_khoa = f'{start - 1}-{end - 1}'
    order = lambda x: (str(x[1].get('studentId', '')), x[0])
    cohort = sorted(((i, u) for i, u in students if u.get('cohort') == khoa), key=order)
    if not cohort:
        sys.exit(f'Khóa {khoa} không có sinh viên nào.')
    previous = sorted(((i, u) for i, u in students if u.get('cohort') == prev_khoa), key=order)
    teachers = sorted(((i, u) for i, u in users if u.get('role') == 'teacher'), key=lambda x: (str(x[1].get('username', '')), x[0]))
    it_groups = {BO_MON[k] for k in ('lt', 'mmt', 'pm', 'ai')}
    advisors = [t for t in teachers if t[1].get('boMon') in it_groups] or teachers       # ưu tiên giảng viên bộ môn chuyên ngành
    if not advisors:
        sys.exit('Máy chủ chưa có tài khoản giảng viên.')

    r = random.Random(seed)
    # Tài khoản mẫu khóa trước còn thiếu (chỉ tạo thật khi ghi; uid tạm là khóa trong kế hoạch)
    used = {str(u.get('studentId')) for _, u in students} | {str(u.get('username')) for _, u in users}
    new_students, number = [], 0
    while len(previous) + len(new_students) < lam_lai:
        number += 1
        code = f'{(start - 1) % 100:02d}99{number:03d}'
        if code in used or f'sv{code}' in used:
            continue
        new_students.append(('moi-' + code, {'studentId': code, 'name': person_name(r), 'cohort': prev_khoa}))

    old = docs_of(api, 'theses')
    have = {u for _, t in old for u in member_uids(t)}
    have_codes = {t.get('studentId') for _, t in old} | {m.get('studentId') for _, t in old for m in t.get('members') or []}
    pool = [(i, u) for i, u in cohort + previous + new_students
            if i not in have and (not u.get('studentId') or u.get('studentId') not in have_codes)]
    r.shuffle(pool)
    by_major = {}
    for uid, u in pool:
        profile = (api.doc_get('userData', uid) or {}).get('profile') or {}
        by_major.setdefault(profile.get('major') or 'Công nghệ thông tin', []).append((uid, u))
    groups = []
    for major, people in sorted(by_major.items()):
        while people:
            size = r.randint(1, 3)
            groups.append((major, people[:size]))
            people = people[size:]
    if limit:
        groups = groups[:limit]

    advisors = advisors[:]
    r.shuffle(advisors)
    topics = make_topics(seed, max(len(groups), 1))
    plan = []
    for n, (major, people) in enumerate(groups):
        tid, teacher = advisors[n % len(advisors)]           # chia đều theo vòng
        members = [{'uid': uid, 'studentId': str(u.get('studentId') or ''), 'name': u.get('name', '')} for uid, u in people]
        title = topics[n % len(topics)]
        day = f'{end}-06-{1 + n % 28:02d}'
        plan.append(('kl-' + (members[0]['studentId'] or members[0]['uid']), {
            'title': title, 'members': members, 'studentName': members[0]['name'], 'studentId': members[0]['studentId'],
            'studentUid': members[0]['uid'], 'advisor': teacher.get('name', ''), 'advisorUid': tid, 'major': major,
            'year': end, 'defenseDate': day, 'council': '', 'score': None,
            'abstract': f'Dữ liệu mẫu phục vụ thử nghiệm hệ thống, không phải khóa luận thật. Đề tài: {title}.',
            'keywords': ['dữ liệu mẫu'], 'fileUrl': '', 'publishedBy': 'Dữ liệu mẫu', 'publishedAt': f'{day}T00:00:00Z', 'seed': TAG}))
    chosen = {m['uid'] for _, d in plan for m in d['members']}
    info = {'khoa': khoa, 'size': len(cohort), 'prev': prev_khoa, 'advisors': len(advisors),
            'from_khoa': len(chosen & {i for i, _ in cohort}),
            'from_prev': len(chosen & {i for i, _ in previous + new_students}),
            'new': [(i, u) for i, u in new_students if i in chosen]}
    return info, plan


def create_students(api, new_students):
    """Tạo tài khoản sinh viên mẫu; trả về {uid tạm: uid thật}."""
    today, uid_of = time.strftime('%Y-%m-%d'), {}
    for temp, u in new_students:
        code = u['studentId']
        uid = api.create_account(f'sv{code}', secrets.token_urlsafe(18), {
            'name': u['name'], 'role': 'student', 'subjectIds': [], 'phone': '', 'createdAt': today,
            'studentId': code, 'cohort': u['cohort'], 'daHocXong': False, 'seed': ACCOUNT_TAG})
        api.doc_put('userData', uid, {'profile': {'name': u['name'], 'email': '', 'phone': '', 'studentId': code, 'faculty': 'Công nghệ thông tin',
                                                  'major': 'Công nghệ thông tin', 'cohort': u['cohort']}, 'seed': ACCOUNT_TAG})
        uid_of[temp] = uid
    return uid_of


def write(api, plan, new_students=()):
    con = api.db()
    backup = sqlite3.connect(api.DB_PATH + '.bak-truoc-khoa-luan')
    con.backup(backup)
    backup.close()
    folder = os.path.join(api.UPLOAD_DIR, 'theses')
    os.makedirs(folder, mode=0o755, exist_ok=True)
    os.chmod(folder, 0o755)
    made, count = [], 0
    con.execute('BEGIN IMMEDIATE')
    try:
        uid_of = create_students(api, new_students)
        for doc_id, d in plan:
            if api.doc_get('theses', doc_id):
                continue
            members = [{**m, 'uid': uid_of.get(m['uid'], m['uid'])} for m in d['members']]
            d = {**d, 'members': members, 'studentUid': members[0]['uid']}
            data = sample_pdf(['DU LIEU MAU - KHONG PHAI KHOA LUAN THAT', 'Bien ban bao ve khoa luan (gia lap)',
                               *[f'Sinh vien: {m["name"]} - {m["studentId"]}' for m in members], f'Giang vien huong dan: {d["advisor"]}',
                               f'De tai: {d["title"][:70]}', d['title'][70:150], f'Ngay bao ve: {d["defenseDate"]}'])
            stored = f'{os.urandom(8).hex()}_minh_chung_mau.pdf'
            path = os.path.join(folder, stored)
            with open(path, 'wb') as f:
                f.write(data)
            os.chmod(path, 0o644)
            made.append(path)
            con.execute('INSERT INTO submission_files VALUES (?,?,?,?)', (stored, OWNER, 'thesis', time.time()))
            api.doc_put('theses', doc_id, {**d, 'evidence': [{'url': f'/uploads/theses/{stored}', 'name': f'Minh chung mau {d["studentId"]}.pdf', 'size': len(data)}]})
            count += 1
        con.execute('COMMIT')
    except BaseException:
        con.execute('ROLLBACK')
        for path in made:
            os.remove(path)
        raise
    return count


def remove(api):
    con = api.db()
    mine = [(i, d) for i, d in docs_of(api, 'theses') if str(d.get('seed', '')).startswith('theses-')]
    for doc_id, _ in mine:
        con.execute("DELETE FROM docs WHERE col='theses' AND id=?", (doc_id,))
    # chỉ xóa tệp do script này tạo (chủ tệp là OWNER), tệp người dùng tải lên giữ nguyên
    for (stored,) in con.execute("SELECT stored FROM submission_files WHERE uid=? AND hw='thesis'", (OWNER,)).fetchall():
        path = os.path.join(api.UPLOAD_DIR, 'theses', stored)
        if os.path.isfile(path):
            os.remove(path)
        con.execute('DELETE FROM submission_files WHERE stored=?', (stored,))
    # tài khoản sinh viên mẫu: giữ lại nếu khóa luận do người dùng tạo vẫn đang dẫn tới
    used = {u for _, t in docs_of(api, 'theses') for u in member_uids(t)}
    accounts = [i for i, u in docs_of(api, 'user') if u.get('seed') == ACCOUNT_TAG and i not in used]
    shared = api.doc_get('sharedData', 'global') or {}      # gỡ cả điểm mẫu của các tài khoản sắp xóa (seed_bang_diem_lam_lai.py)
    if any(uid in (shared.get('grades') or {}) for uid in accounts):
        shared['grades'] = {k: v for k, v in shared['grades'].items() if k not in accounts}
        api.doc_put('sharedData', 'global', shared)
    for uid in accounts:
        for table in ('accounts', 'sessions'):
            con.execute(f'DELETE FROM {table} WHERE uid=?', (uid,))
        con.execute("DELETE FROM docs WHERE col IN ('user', 'userData', 'activities') AND id=?", (uid,))
    return len(mine), len(accounts)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--data-dir', required=True, help='thư mục dữ liệu của máy chủ (STUDYTASK_DATA), chứa studytask.db')
    p.add_argument('--khoa', help='khóa cần nạp, ví dụ 2022-2026 (mặc định: khóa đã học xong)')
    p.add_argument('--limit', type=int, default=0, help='số khóa luận tối đa (0 = cả khóa)')
    p.add_argument('--lam-lai', type=int, default=0, help='số sinh viên khóa liền trước làm lại cần có (thiếu thì tạo tài khoản mẫu)')
    p.add_argument('--seed', type=int, default=20261214, help='hạt giống ngẫu nhiên')
    p.add_argument('--dry-run', action='store_true', help='chỉ in kế hoạch, không ghi gì')
    p.add_argument('--remove', action='store_true', help='gỡ khóa luận mẫu do script này nạp rồi thoát')
    a = p.parse_args(argv)
    data_dir = os.path.abspath(a.data_dir)
    if not os.path.isfile(os.path.join(data_dir, 'studytask.db')):
        sys.exit(f'Không thấy {os.path.join(data_dir, "studytask.db")}.')
    os.environ['STUDYTASK_DATA'] = data_dir
    sys.path.insert(0, SERVER_DIR)
    import studytask_api as api

    if a.remove:
        theses, accounts = remove(api)
        print(f'Đã gỡ {theses} khóa luận mẫu và {accounts} tài khoản sinh viên mẫu.')
        return 0
    info, plan = build(api, a.khoa, a.limit, a.seed, a.lam_lai)
    sizes = [sum(len(d['members']) == k for _, d in plan) for k in (1, 2, 3)]
    print(f'Khóa {info["khoa"]}: {info["size"]} sinh viên; sẽ nạp {len(plan)} khóa luận mẫu '
          f'({sizes[0]} đề tài 1 người, {sizes[1]} đề tài 2 người, {sizes[2]} đề tài 3 người), chia cho {info["advisors"]} giảng viên hướng dẫn.')
    print(f'Sinh viên tham gia: {info["from_khoa"]} của khóa {info["khoa"]}, {info["from_prev"]} làm lại của khóa {info["prev"]}; '
          f'cần tạo {len(info["new"])} tài khoản mẫu.')
    if a.dry_run:
        print('(--dry-run: chưa ghi gì)')
        return 0
    print(f'Đã nạp {write(api, plan, info["new"])} khóa luận, mỗi khóa luận một tệp minh chứng. Gỡ bằng: --remove')
    return 0


if __name__ == '__main__':
    sys.exit(main())
