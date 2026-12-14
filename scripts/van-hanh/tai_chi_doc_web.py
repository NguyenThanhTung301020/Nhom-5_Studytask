#!/usr/bin/env python3
"""Tải CHỈ ĐỌC lên web đang chạy (mặc định https://sutdytask.io.vn), đo thời gian phản hồi. Chỉ thư viện chuẩn.

  python scripts/van-hanh/tai_chi_doc_web.py                 # không đăng nhập: trang chủ, tệp giao diện, /api/auth/me
  python scripts/van-hanh/tai_chi_doc_web.py --dang-nhap     # hỏi tên đăng nhập và mật khẩu (không lưu, không in),
                                                             # đăng nhập MỘT lần rồi đọc sharedData/global, xong đăng xuất

Không tạo hay sửa dữ liệu (ngoài phiên đăng nhập). Tự dừng nếu tỉ lệ lỗi > 5% hoặc p95 > 5 giây.
Nên dùng tài khoản THỬ. Chỉ chạy trên web của nhóm.
"""
import argparse, getpass, http.client, json, re, ssl, sys, threading, time
from urllib.parse import urlparse

try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass


def connect(u):
    if u.scheme == 'https':
        return http.client.HTTPSConnection(u.netloc, timeout=30, context=ssl.create_default_context())
    return http.client.HTTPConnection(u.netloc, timeout=30)


def call(conn, method, path, cookie='', body=None):
    headers = {'User-Agent': 'StudyTask-tai-chi-doc/1.0', 'Cookie': cookie}
    if body is not None:
        headers['Content-Type'] = 'application/json'
    conn.request(method, path, json.dumps(body) if body is not None else None, headers)
    r = conn.getresponse()
    return r.status, r.read(), r


def stage(u, name, paths, workers, seconds, pause, cookie=''):
    rows, stop = [], time.time() + seconds

    def work(k):
        conn = connect(u)
        i = k
        while time.time() < stop:
            path = paths[i % len(paths)]
            i += 1
            t = time.perf_counter()
            try:
                status, raw, _ = call(conn, 'GET', path, cookie)
                rows.append((path, status, (time.perf_counter() - t) * 1000, len(raw)))
            except (OSError, http.client.HTTPException) as e:
                rows.append((path, type(e).__name__, (time.perf_counter() - t) * 1000, 0))
                conn.close()
                conn = connect(u)
            time.sleep(pause)
        conn.close()

    threads = [threading.Thread(target=work, args=(k,), daemon=True) for k in range(workers)]
    start = time.time()
    print(f'[{time.strftime("%H:%M:%S", time.gmtime())} UTC] {name}: {workers} luồng, {seconds}s', flush=True)
    for t in threads:
        t.start()
    for t in threads:
        t.join(seconds + 40)
    wall = time.time() - start
    ms = sorted(r[2] for r in rows)
    bad = sum(1 for r in rows if r[1] != 200)
    pick = lambda p: ms[min(len(ms) - 1, int(len(ms) * p / 100))] if ms else 0
    res = {'dot': name, 'luong': workers, 'yeu_cau': len(rows), 'loi': bad, 'yc_giay': round(len(rows) / wall, 1),
           'p50_ms': round(pick(50)), 'p95_ms': round(pick(95)), 'max_ms': round(pick(100)),
           'MB': round(sum(r[3] for r in rows) / 1e6, 1),
           'ma': {str(k): sum(1 for r in rows if r[1] == k) for k in {r[1] for r in rows}}}
    print(json.dumps(res, ensure_ascii=False), flush=True)
    if rows and (bad / len(rows) > 0.05 or res['p95_ms'] > 5000):
        print('DỪNG: lỗi > 5% hoặc p95 > 5 giây.')
        sys.exit(2)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='https://sutdytask.io.vn')
    ap.add_argument('--dang-nhap', action='store_true')
    ap.add_argument('--giay', type=int, default=40, help='thời gian mỗi đợt')
    a = ap.parse_args()
    u = urlparse(a.base)
    conn = connect(u)
    status, html, _ = call(conn, 'GET', '/')
    if status != 200:
        sys.exit(f'Trang chủ trả {status}')
    assets = re.findall(r'(?:src|href)="\./?(assets/[^"]+)"|(?:src|href)="/(assets/[^"]+)"', html.decode('utf-8', 'replace'))
    assets = ['/' + (x or y) for x, y in assets]

    if not a.dang_nhap:
        mix = ['/', '/api/auth/me', '/manifest.json', '/api/auth/me'] + assets + ['/api/auth/me']
        for n in (5, 10, 20):
            stage(u, f'khach-{n}', mix, n, a.giay, 0.5)
        return

    name = input('Tên đăng nhập (tài khoản thử): ').strip()
    password = getpass.getpass('Mật khẩu (không hiện khi gõ): ')
    status, raw, r = call(conn, 'POST', '/api/auth/login', body={'username': name, 'password': password})
    del password
    if status != 200:
        sys.exit(f'Đăng nhập không được (mã {status}).')
    cookie = (r.getheader('Set-Cookie') or '').split(';')[0]
    role = 'đã đăng nhập'
    try:
        role = json.loads(raw)['user'].get('role') or role
    except (ValueError, KeyError, TypeError):
        pass
    print('Vai trò:', role)
    try:
        for n in (1, 5, 10, 20):
            stage(u, f'doc-chung-{n}', ['/api/doc/sharedData/global'], n, a.giay, 1.0, cookie)
    finally:
        out = connect(u)
        call(out, 'POST', '/api/auth/logout', cookie, {})
        print('Đã đăng xuất.')


if __name__ == '__main__':
    main()
