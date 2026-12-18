"""Tổng hợp KPI buổi thử nghiệm nhóm sinh viên ([D3] mục 18, việc 10 tuần 11).

Chỉ dùng thư viện chuẩn của Python. Chỉ tính từ dữ liệu có thật; chỉ số nào thiếu dữ liệu gốc thì in "chưa đo".

    python scripts/kiem-thu/tong-hop-thu-nghiem.py <tệp xuất Google Form .xlsx> [phiếu ghi nhận .csv]

- Tệp Google Form: "Phiếu khảo sát sau khi thử StudyTask (Câu trả lời)", tải về dạng .xlsx. Giữ NGOÀI repo.
- Phiếu ghi nhận (tùy chọn): CSV theo mẫu docs/kiem-thu/mau/phieu-ghi-nhan-thu-nghiem.csv, mỗi dòng là một người
  tham gia × một nhiệm vụ, giờ dạng HH:MM:SS. Không có phiếu thì thời gian thao tác (K5), tra cứu (K6) là "chưa đo".

Mã trạng thái nhiệm vụ (cùng nghĩa ở Google Form và phiếu ghi nhận; nhóm xác nhận ngày 17/12/2026):
    1 = Tự làm được ngay          2 = Làm được nhưng phải mò    3 = Làm được khi có người hỗ trợ
    4 = Không làm được            5 = Không được giao / bỏ qua
"""
import csv
import re
import statistics
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, OrderedDict
from datetime import datetime, timedelta

TASKS = ['N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7', 'N8', 'N9']
LOOKUP_TASKS = ['N5', 'N6']          # K6: thời gian tra cứu (deadline, lịch thi)
STATUS = OrderedDict([(1, 'Tự làm được ngay'), (2, 'Làm được nhưng phải mò'), (3, 'Làm được khi có người hỗ trợ'),
                      (4, 'Không làm được'), (5, 'Không được giao / bỏ qua')])
DONE, UNAIDED, FAILED, SKIPPED = {1, 2, 3}, {1, 2}, {4}, {5}
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}


# ── Đọc .xlsx (trang đầu tiên) ──────────────────────────────────
def read_xlsx(path):
    z = zipfile.ZipFile(path)
    shared = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', NS):
            shared.append(''.join(t.text or '' for t in si.iter('{%s}t' % NS['m'])))
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
    first = wb.find('m:sheets', NS)[0]
    target = rels[first.get('{%s}id' % NS['r'])].lstrip('/')
    target = target if target.startswith('xl/') else 'xl/' + target
    rows = []
    for row in ET.fromstring(z.read(target)).iter('{%s}row' % NS['m']):
        cells = {}
        for c in row.findall('m:c', NS):
            col = 0
            for ch in re.match(r'[A-Z]+', c.get('r')).group(0):
                col = col * 26 + ord(ch) - 64
            v = c.find('m:v', NS)
            if c.get('t') == 's' and v is not None:
                val = shared[int(v.text)]
            elif c.get('t') == 'inlineStr':
                val = ''.join(x.text or '' for x in c.iter('{%s}t' % NS['m']))
            else:
                val = v.text if v is not None else None
            cells[col - 1] = val.strip() if isinstance(val, str) else val
        if cells:
            rows.append([cells.get(i) for i in range(max(cells) + 1)])
    head = rows[0]
    return head, [r + [None] * (len(head) - len(r)) for r in rows[1:]]


def find_col(head, *keys, all_=False):
    hits = [i for i, h in enumerate(head) if h and all(k.lower() in h.lower() for k in keys)]
    if all_:
        return hits
    if len(hits) != 1:
        raise SystemExit(f'Không tìm được đúng một cột chứa {keys!r} (thấy {len(hits)})')
    return hits[0]


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def excel_time(v):
    """Số ngày kiểu Excel/Google Sheets → datetime (giờ theo múi giờ của bảng tính)."""
    f = num(v)
    return datetime(1899, 12, 30) + timedelta(days=f) if f is not None else None


def pct(a, b):
    return f'{a}/{b} = {a / b * 100:.1f}%'.replace('.', ',') if b else 'không có lượt được giao'


def fmt(x, d=2):
    return f'{x:.{d}f}'.replace('.', ',')


def stats_line(vals, d=2):
    if not vals:
        return 'chưa đo'
    return (f'TB {fmt(statistics.mean(vals), d)}; trung vị {fmt(statistics.median(vals), d)}; '
            f'nhỏ nhất {fmt(min(vals), d)}; lớn nhất {fmt(max(vals), d)} (n = {len(vals)})')


# ── Google Form ─────────────────────────────────────────────────
def form_report(path):
    head, rows = read_xlsx(path)
    n = len(rows)
    out = [f'# Tổng hợp tệp Google Form ({n} lượt trả lời)', '']
    ts = [excel_time(r[find_col(head, 'Dấu thời gian')]) for r in rows]
    ts = [t for t in ts if t]
    if ts:
        out.append(f'- Thời gian gửi phiếu: {min(ts):%d/%m/%Y %H:%M}–{max(ts):%H:%M} (giờ của bảng tính)')
    for label, keys in [('Đồng ý tham gia', ('Đồng ý tham gia',)), ('Hình thức', ('Hình thức thử',)),
                        ('Thiết bị', ('thiết bị nào',)), ('Trình duyệt', ('trình duyệt nào',)),
                        ('Năm học', ('sinh viên năm mấy',)), ('Đã từng dùng StudyTask', ('đã từng dùng StudyTask',))]:
        c = Counter(r[find_col(head, *keys)] or '(bỏ trống)' for r in rows)
        out.append(f'- {label}: ' + '; '.join(f'{k}: {v}' for k, v in c.most_common()))
    fmt_col = find_col(head, 'Hình thức thử')

    # K4, B1: theo mã trạng thái tự khai
    out += ['', '## K4, B1: trạng thái từng nhiệm vụ (tự khai trên phiếu)', '',
            '| Nhiệm vụ | ' + ' | '.join(f'{k}. {v}' for k, v in STATUS.items()) + ' | Khác/trống | Được giao (1–4) | '
            'K4 hoàn thành (1–3) | B1 không hỗ trợ (1–2) | Tự làm ngay (1) | Có hỗ trợ (3) |',
            '|' + '---|' * (len(STATUS) + 7)]
    tot = Counter()
    per_task = {}
    task_cols = find_col(head, 'làm từng nhiệm vụ', all_=True)
    for col in task_cols:
        t = re.search(r'\[(N\d)', head[col]).group(1)
        codes = [int(num(r[col])) if num(r[col]) is not None else None for r in rows]
        c = Counter(codes)
        per_task[t] = codes
        given = sum(c[k] for k in (1, 2, 3, 4))
        done, unaided = sum(c[k] for k in DONE), sum(c[k] for k in UNAIDED)
        other = sum(v for k, v in c.items() if k not in STATUS)
        tot.update({k: v for k, v in c.items() if k in STATUS})
        out.append(f'| {t} | ' + ' | '.join(str(c[k]) for k in STATUS) + f' | {other} | {given} | {pct(done, given)} | '
                   f'{pct(unaided, given)} | {pct(c[1], given)} | {pct(c[3], given)} |')
    given = sum(tot[k] for k in (1, 2, 3, 4))
    out.append(f'| **Chung** | ' + ' | '.join(str(tot[k]) for k in STATUS) + f' | | {given} | '
               f'{pct(sum(tot[k] for k in DONE), given)} | {pct(sum(tot[k] for k in UNAIDED), given)} | '
               f'{pct(tot[1], given)} | {pct(tot[3], given)} |')

    # Theo hình thức thử (để thấy phiếu tự làm không có người quan sát)
    out += ['', '### Số lượt "3. có người hỗ trợ" theo hình thức thử', '']
    for f_ in sorted({r[fmt_col] for r in rows}, key=str):
        idx = [i for i, r in enumerate(rows) if r[fmt_col] == f_]
        n3 = sum(1 for t in per_task for i in idx if per_task[t][i] == 3)
        n_given = sum(1 for t in per_task for i in idx if per_task[t][i] in (1, 2, 3, 4))
        out.append(f'- {f_} ({len(idx)} người): {n3}/{n_given} lượt được giao')

    # Nhiệm vụ khó nhất
    c = Counter(r[find_col(head, 'Nhiệm vụ nào bạn thấy khó nhất')] or '(bỏ trống)' for r in rows)
    out += ['', '- Nhiệm vụ khó nhất (tự chọn): ' + '; '.join(f'{k}: {v}' for k, v in c.most_common())]

    # B3: SUS
    sus_cols = find_col(head, 'đồng ý đến mức nào', all_=True)
    out += ['', '## B3: điểm SUS', '']
    if len(sus_cols) != 10:
        out.append(f'Không tính: cần 10 câu SUS, tệp có {len(sus_cols)} cột')
    else:
        scores, missing = [], 0
        for r in rows:
            v = [num(r[c]) for c in sus_cols]
            if None in v:
                missing += 1
                continue
            s = sum((x - 1) if i % 2 == 0 else (5 - x) for i, x in enumerate(v)) * 2.5
            scores.append(s)
        out.append(f'- Điểm SUS (0–100): {stats_line(scores, 1)}; phiếu thiếu câu, không tính: {missing}')
        out.append('- Từng người: ' + ', '.join(fmt(s, 1) for s in scores))
        out.append('- Trung bình từng câu (1–5): ' + '; '.join(
            f'C{i + 1} {fmt(statistics.mean([num(r[c]) for r in rows if num(r[c]) is not None]))}'
            for i, c in enumerate(sus_cols)))

    # Đánh giá các mặt, B4 hữu ích
    for title, key in [('Đánh giá các mặt (1–5)', 'đánh giá thế nào về các mặt'), ('B4: mức hữu ích (1–5)', 'hữu ích đến mức nào')]:
        out += ['', f'## {title}', '', '| Mục | Số người chấm | Trung bình | Số người chọn 1 / 2 / 3 / 4 / 5 | Không thử/khác |', '|---|---|---|---|---|']
        for col in find_col(head, key, all_=True):
            vals = [num(r[col]) for r in rows]
            ok = [v for v in vals if v is not None]
            cc = Counter(int(v) for v in ok)
            label = re.search(r'\[(.*)\]', head[col]).group(1)
            out.append(f'| {label} | {len(ok)} | {fmt(statistics.mean(ok)) if ok else "–"} | '
                       f'{" / ".join(str(cc[k]) for k in range(1, 6))} | {len(vals) - len(ok)} |')

    # Mức phù hợp, B5, giới thiệu, thay thế hay song song
    fit = [num(r[find_col(head, 'mức độ phù hợp')]) for r in rows]
    fit = [v for v in fit if v is not None]
    out += ['', '## Dùng thật', '', f'- Mức phù hợp nếu dùng thật (1–5): {stats_line(fit)}']
    for label, keys in [('B5. Muốn dùng tiếp', ('muốn dùng tiếp',)), ('Giới thiệu cho bạn bè', ('giới thiệu StudyTask',)),
                        ('So với công cụ đang dùng', ('So với công cụ',))]:
        c = Counter(r[find_col(head, *keys)] or '(bỏ trống)' for r in rows)
        out.append(f'- {label}: ' + '; '.join(f'{k}: {pct(v, n)}' for k, v in c.most_common()))

    # Câu hỏi mở: in nguyên văn theo mã KSxx để gom nhóm bằng tay
    out += ['', '## Câu trả lời mở (mã KSxx theo thứ tự gửi phiếu)']
    for key in ('kẹt ở bước nào', 'Vì sao bạn chọn', 'gặp lỗi nào', 'khó hiểu hoặc khó làm', 'hữu ích nhất',
                'THÊM chức năng', 'SỬA hoặc cải thiện', 'XÓA hoặc gộp', 'Ý kiến khác'):
        col = find_col(head, key)
        out += ['', f'### {head[col]}']
        for i, r in enumerate(rows, 1):
            out.append(f'- KS{i:02d}: {r[col] or "(bỏ trống)"}')
    return out


# ── Phiếu ghi nhận (CSV) ────────────────────────────────────────
def parse_hms(s):
    s = (s or '').strip()
    if not s:
        return None
    for f in ('%H:%M:%S', '%H:%M'):
        try:
            return datetime.strptime(s, f)
        except ValueError:
            pass
    raise SystemExit(f'Giờ không đúng dạng HH:MM:SS: {s!r}')


def sheet_report(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.DictReader(f) if (r.get('ma') or '').strip()]
    out = ['', f'# Tổng hợp phiếu ghi nhận ({len({r["ma"] for r in rows})} người, {len(rows)} dòng)', '',
           '| Nhiệm vụ | Được giao (1–4) | Bỏ qua (5) | K4 hoàn thành | B1 không hỗ trợ | K5 thời gian thao tác (giây, lượt hoàn thành) | '
           'K6 thời gian tra cứu (giây) | B2 thao tác sai TB |', '|---|---|---|---|---|---|---|---|']
    for t in TASKS:
        rs = [r for r in rows if r['nhiem_vu'].strip() == t]
        codes = [int(r['trang_thai']) for r in rs if r['trang_thai'].strip()]
        given = sum(1 for c in codes if c in (1, 2, 3, 4))
        done = [r for r in rs if r['trang_thai'].strip() and int(r['trang_thai']) in DONE]
        dur = [(parse_hms(r['ket_thuc']) - parse_hms(r['bat_dau'])).total_seconds()
               for r in done if parse_hms(r['bat_dau']) and parse_hms(r['ket_thuc'])]
        look = [(parse_hms(r['tim_thay']) - parse_hms(r['bat_dau_tra_cuu'])).total_seconds()
                for r in done if t in LOOKUP_TASKS and parse_hms(r['bat_dau_tra_cuu']) and parse_hms(r['tim_thay'])]
        if any(d < 0 for d in dur + look):
            raise SystemExit(f'{t}: giờ kết thúc sớm hơn giờ bắt đầu, kiểm tra lại phiếu')
        errs = [int(r['so_thao_tac_sai']) for r in rs if (r.get('so_thao_tac_sai') or '').strip()]
        out.append(f'| {t} | {given} | {codes.count(5)} | {pct(len(done), given)} | '
                   f'{pct(sum(1 for c in codes if c in UNAIDED), given)} | {stats_line(dur, 0)} | '
                   f'{stats_line(look, 0) if t in LOOKUP_TASKS else "–"} | '
                   f'{fmt(sum(errs) / given) if errs and given else "chưa đo"} |')
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    lines = form_report(sys.argv[1])
    lines += sheet_report(sys.argv[2]) if len(sys.argv) > 2 else [
        '', '# Phiếu ghi nhận: không có tệp. K5 (thời gian thao tác), K6 (thời gian tra cứu), B2 (thao tác sai): chưa đo.']
    sys.stdout.reconfigure(encoding='utf-8')
    print('\n'.join(lines))
