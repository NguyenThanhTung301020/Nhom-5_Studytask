#!/usr/bin/env python3
"""Nạp khóa luận MẪU (dữ liệu giả lập) cho cả một khóa sinh viên, kèm tệp minh chứng lưu trên máy chủ.

Chạy TRÊN MÁY CHỦ, sau khi máy chủ đã có tài khoản sinh viên và giảng viên:

  python3 scripts/seed_theses.py --data-dir /var/lib/studytask --dry-run          # chỉ báo kế hoạch
  python3 scripts/seed_theses.py --data-dir /var/lib/studytask                    # nạp cho khóa đã học xong
  python3 scripts/seed_theses.py --data-dir /var/lib/studytask --khoa 2022-2026 --limit 50
  python3 scripts/seed_theses.py --data-dir /var/lib/studytask --remove           # gỡ đúng dữ liệu script đã nạp

Mỗi khóa luận (theses/kl-<mã sinh viên>) gắn với uid sinh viên, uid giảng viên hướng dẫn và một tệp PDF ghi rõ là dữ liệu mẫu.
Sinh viên đã có khóa luận thì bỏ qua nên chạy lại nhiều lần được; không sửa, không xóa khóa luận do người dùng tạo.
Trước khi ghi, script sao lưu CSDL sang studytask.db.bak-truoc-khoa-luan. Chỉ dùng thư viện chuẩn.
"""
import argparse, json, os, random, sqlite3, sys, time, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER_DIR = os.path.join(HERE, '..', 'server')
TAG = 'theses-v1'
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


def build(api, khoa, limit, seed):
    sys.path.insert(0, HERE)
    from seed_curriculum import BO_MON
    from seed_semester import make_topics

    users = docs_of(api, 'user')
    students = [(i, u) for i, u in users if u.get('role') == 'student']
    khoa = khoa or pick_khoa(students)
    cohort = sorted(((i, u) for i, u in students if u.get('cohort') == khoa), key=lambda x: (str(x[1].get('studentId', '')), x[0]))
    if not cohort:
        sys.exit(f'Khóa {khoa} không có sinh viên nào.')
    teachers = sorted(((i, u) for i, u in users if u.get('role') == 'teacher'), key=lambda x: (str(x[1].get('username', '')), x[0]))
    it_groups = {BO_MON[k] for k in ('lt', 'mmt', 'pm', 'ai')}
    advisors = [t for t in teachers if t[1].get('boMon') in it_groups] or teachers       # ưu tiên giảng viên bộ môn chuyên ngành
    if not advisors:
        sys.exit('Máy chủ chưa có tài khoản giảng viên.')

    old = docs_of(api, 'theses')
    have = {t.get('studentUid') for _, t in old} | {t.get('studentId') for _, t in old}
    todo = [(i, u) for i, u in cohort if i not in have and (not u.get('studentId') or u.get('studentId') not in have)]
    if limit:
        todo = todo[:limit]
    r = random.Random(seed)
    advisors = advisors[:]
    r.shuffle(advisors)
    topics = make_topics(seed, len(cohort))
    end = int(khoa[-4:])
    plan = []
    for n, (uid, u) in enumerate(todo):
        tid, teacher = advisors[n % len(advisors)]           # chia đều theo vòng
        code = str(u.get('studentId') or uid)
        profile = (api.doc_get('userData', uid) or {}).get('profile') or {}
        title = topics[n % len(topics)]
        day = f'{end}-06-{1 + n % 28:02d}'
        plan.append(('kl-' + code, {
            'title': title, 'studentName': u.get('name', ''), 'studentId': u.get('studentId', ''), 'studentUid': uid,
            'advisor': teacher.get('name', ''), 'advisorUid': tid, 'major': profile.get('major') or 'Công nghệ thông tin',
            'year': end, 'defenseDate': day, 'council': '', 'score': None,
            'abstract': f'Dữ liệu mẫu phục vụ thử nghiệm hệ thống, không phải khóa luận thật. Đề tài: {title}.',
            'keywords': ['dữ liệu mẫu'], 'fileUrl': '', 'publishedBy': 'Dữ liệu mẫu', 'publishedAt': f'{day}T00:00:00Z', 'seed': TAG}))
    return khoa, len(cohort), len(advisors), plan


def write(api, plan):
    con = api.db()
    backup = sqlite3.connect(api.DB_PATH + '.bak-truoc-khoa-luan')
    con.backup(backup)
    backup.close()
    folder = os.path.join(api.UPLOAD_DIR, 'theses')
    os.makedirs(folder, mode=0o755, exist_ok=True)
    os.chmod(folder, 0o755)
    made = []
    con.execute('BEGIN IMMEDIATE')
    try:
        for doc_id, d in plan:
            if api.doc_get('theses', doc_id):
                continue
            data = sample_pdf(['DU LIEU MAU - KHONG PHAI KHOA LUAN THAT', 'Bien ban bao ve khoa luan (gia lap)',
                               f'Sinh vien: {d["studentName"]} - {d["studentId"]}', f'Giang vien huong dan: {d["advisor"]}',
                               f'De tai: {d["title"][:70]}', d['title'][70:150], f'Ngay bao ve: {d["defenseDate"]}'])
            stored = f'{os.urandom(8).hex()}_minh_chung_mau.pdf'
            path = os.path.join(folder, stored)
            with open(path, 'wb') as f:
                f.write(data)
            os.chmod(path, 0o644)
            made.append(path)
            con.execute('INSERT INTO submission_files VALUES (?,?,?,?)', (stored, OWNER, 'thesis', time.time()))
            api.doc_put('theses', doc_id, {**d, 'evidence': [{'url': f'/uploads/theses/{stored}', 'name': f'Minh chung mau {d["studentId"]}.pdf', 'size': len(data)}]})
        con.execute('COMMIT')
    except BaseException:
        con.execute('ROLLBACK')
        for path in made:
            os.remove(path)
        raise
    return len(made)


def remove(api):
    con = api.db()
    mine = [(i, d) for i, d in docs_of(api, 'theses') if d.get('seed') == TAG]
    for doc_id, _ in mine:
        con.execute("DELETE FROM docs WHERE col='theses' AND id=?", (doc_id,))
    # chỉ xóa tệp do script này tạo (chủ tệp là OWNER), tệp người dùng tải lên giữ nguyên
    for (stored,) in con.execute("SELECT stored FROM submission_files WHERE uid=? AND hw='thesis'", (OWNER,)).fetchall():
        path = os.path.join(api.UPLOAD_DIR, 'theses', stored)
        if os.path.isfile(path):
            os.remove(path)
        con.execute('DELETE FROM submission_files WHERE stored=?', (stored,))
    return len(mine)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--data-dir', required=True, help='thư mục dữ liệu của máy chủ (STUDYTASK_DATA), chứa studytask.db')
    p.add_argument('--khoa', help='khóa cần nạp, ví dụ 2022-2026 (mặc định: khóa đã học xong)')
    p.add_argument('--limit', type=int, default=0, help='số khóa luận tối đa (0 = cả khóa)')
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
        print(f'Đã gỡ {remove(api)} khóa luận mẫu.')
        return 0
    khoa, size, n_adv, plan = build(api, a.khoa, a.limit, a.seed)
    print(f'Khóa {khoa}: {size} sinh viên; sẽ nạp {len(plan)} khóa luận mẫu, chia cho {n_adv} giảng viên hướng dẫn.')
    if a.dry_run:
        print('(--dry-run: chưa ghi gì)')
        return 0
    print(f'Đã nạp {write(api, plan)} khóa luận, mỗi khóa luận một tệp minh chứng. Gỡ bằng: --remove')
    return 0


if __name__ == '__main__':
    sys.exit(main())
