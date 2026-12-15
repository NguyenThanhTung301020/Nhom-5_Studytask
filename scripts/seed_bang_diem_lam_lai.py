#!/usr/bin/env python3
"""Nạp BẢNG ĐIỂM MẪU các học kỳ trước cho sinh viên mẫu khóa làm lại (tài khoản do `seed_theses.py --lam-lai` tạo).

Chạy TRÊN MÁY CHỦ, sau khi đã nạp khóa luận:

  python3 scripts/seed_bang_diem_lam_lai.py --data-dir /var/lib/studytask --dry-run
  python3 scripts/seed_bang_diem_lam_lai.py --data-dir /var/lib/studytask
  python3 scripts/seed_bang_diem_lam_lai.py --data-dir /var/lib/studytask --remove

Khóa làm lại chưa có học phần nào, nên script chép các học phần đã kết thúc của khóa liền sau, lùi một năm học (kèm quy chế điểm),
rồi ghi điểm chuyên cần, giữa kỳ, cuối kỳ cho từng sinh viên mẫu. Phần lớn sinh viên còn nợ 1–2 học phần (lý do làm lại).
Chỉ đụng tới tài khoản, học phần và quy chế do bộ nạp mẫu tạo; điểm của sinh viên khác giữ nguyên. Chạy lại không nạp trùng.
"""
import argparse, json, os, random, sqlite3, sys

TAG = 'lamlai-diem-v1'
ACCOUNT_TAG = 'theses-lam-lai'
FIRST_ID = 700000
SERVER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'server')


def shift(period):                       # '2022-2026' -> '2021-2025'; '2022-2023' -> '2021-2022'
    return '-'.join(str(int(x) - 1) for x in str(period).split('-'))


def docs_of(con, col):
    return {i: json.loads(d) for i, d in con.execute('SELECT id, data FROM docs WHERE col=?', (col,)).fetchall()}


def put(con, col, id_, data):
    con.execute('INSERT OR REPLACE INTO docs VALUES (?,?,?)', (col, str(id_), json.dumps(data, ensure_ascii=False)))


def next_khoa(khoa):
    return '-'.join(str(int(x) + 1) for x in khoa.split('-'))


def sample_cell(r, ability, fail):
    """Điểm một học phần đã kết thúc. Không nợ thì mọi thành phần ≥ 5 (điểm môn chắc chắn đạt); nợ thì thấp để điểm môn dưới 4."""
    if fail:
        return {'att': r.choice([4.0, 4.5, 5.0]), 'gk': round(r.uniform(1.5, 3.0), 1), 'ck': round(r.uniform(0.5, 2.5), 1)}
    mark = lambda spread: round(min(10.0, max(5.0, r.gauss(ability, spread))), 1)
    return {'att': round(min(10.0, max(5.0, r.gauss(ability + 1.3, 0.8))) * 2) / 2, 'gk': mark(1.0), 'ck': mark(1.1)}


def run(con, seed, dry):
    users = docs_of(con, 'user')
    students = sorted((u.get('username', ''), i, u) for i, u in users.items() if u.get('seed') == ACCOUNT_TAG)
    if not students:
        sys.exit('Không có tài khoản sinh viên mẫu khóa làm lại (chạy seed_theses.py --lam-lai trước).')
    shared = docs_of(con, 'sharedData').get('global') or {}
    subjects = shared.setdefault('subjects', [])
    grades = shared.setdefault('grades', {})
    policies = docs_of(con, 'gradingPolicies')
    r = random.Random(seed)
    used = {s.get('id') for s in subjects}
    number = FIRST_ID
    added, filled, debts = [], 0, 0
    for khoa in sorted({u.get('cohort') for _, _, u in students if u.get('cohort')}):
        offerings = [s for s in subjects if s.get('khoa') == khoa]
        if not offerings:                                   # chép học phần đã kết thúc của khóa liền sau
            source = [s for s in subjects if s.get('khoa') == next_khoa(khoa) and s.get('trangThai') == 'da-ket-thuc']
            if not source:
                sys.exit(f'Không có học phần đã kết thúc của khóa {next_khoa(khoa)} để làm mẫu cho khóa {khoa}.')
            for s in source:
                while number in used:
                    number += 1
                used.add(number)
                new = {**s, 'id': number, 'khoa': khoa, 'namHoc': shift(s.get('namHoc')), 'seed': TAG}
                offerings.append(new)
                added.append(new)
                old_policy = policies.get(str(s.get('id')))
                if old_policy and not dry:
                    put(con, 'gradingPolicies', number, {**old_policy, 'seed': TAG})
        finished = sorted((s for s in offerings if s.get('trangThai') == 'da-ket-thuc'), key=lambda s: (s.get('namHoc', ''), s.get('ky', 0), s.get('code', '')))
        for _, uid, u in students:
            if u.get('cohort') != khoa or grades.get(uid):
                continue
            ability = min(8.0, max(5.8, r.gauss(6.6, 0.7)))
            owed = set(r.sample(range(len(finished)), r.choice([1, 2]))) if r.random() < 0.7 else set()    # còn lại: bảo vệ chưa đạt
            grades[uid] = {str(s['id']): sample_cell(r, ability, i in owed) for i, s in enumerate(finished)}
            filled += 1
            debts += len(owed)
    subjects.extend(added)
    if not dry and (added or filled):
        put(con, 'sharedData', 'global', shared)
    return len(students), filled, len(added), debts


def remove(con):
    shared = docs_of(con, 'sharedData').get('global') or {}
    mine = {str(s.get('id')) for s in shared.get('subjects', []) if s.get('seed') == TAG}
    shared['subjects'] = [s for s in shared.get('subjects', []) if s.get('seed') != TAG]
    grades = shared.get('grades') or {}
    uids = [i for i, u in docs_of(con, 'user').items() if u.get('seed') == ACCOUNT_TAG and i in grades]
    for uid in uids:
        del grades[uid]
    put(con, 'sharedData', 'global', shared)
    for i, p in docs_of(con, 'gradingPolicies').items():
        if p.get('seed') == TAG:
            con.execute("DELETE FROM docs WHERE col='gradingPolicies' AND id=?", (i,))
    return len(uids), len(mine)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--data-dir', required=True, help='thư mục dữ liệu của máy chủ (STUDYTASK_DATA), chứa studytask.db')
    p.add_argument('--seed', type=int, default=20261215)
    p.add_argument('--dry-run', action='store_true', help='chỉ in kế hoạch, không ghi gì')
    p.add_argument('--remove', action='store_true', help='gỡ điểm, học phần và quy chế mẫu do script này nạp')
    a = p.parse_args(argv)
    data_dir = os.path.abspath(a.data_dir)
    if not os.path.isfile(os.path.join(data_dir, 'studytask.db')):
        sys.exit(f'Không thấy {os.path.join(data_dir, "studytask.db")}.')
    os.environ['STUDYTASK_DATA'] = data_dir
    sys.path.insert(0, SERVER_DIR)
    import studytask_api as api
    con = api.db()
    if not a.dry_run:
        backup = sqlite3.connect(api.DB_PATH + '.bak-truoc-diem-lam-lai')
        con.backup(backup)
        backup.close()
    con.execute('BEGIN IMMEDIATE')            # đọc và ghi sharedData trong một giao dịch, không đè lần ghi của người khác
    try:
        if a.remove:
            students, courses = remove(con)
            message = f'Đã gỡ bảng điểm của {students} sinh viên mẫu và {courses} học phần mẫu.'
        else:
            total, filled, courses, debts = run(con, a.seed, a.dry_run)
            message = f'{total} sinh viên mẫu: nạp điểm cho {filled} người, thêm {courses} học phần các kỳ trước, {debts} lượt học phần còn nợ.'
        con.execute('ROLLBACK' if a.dry_run else 'COMMIT')
    except BaseException:
        con.execute('ROLLBACK')
        raise
    print(message + (' (--dry-run: chưa ghi gì)' if a.dry_run else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
