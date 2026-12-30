#!/usr/bin/env python3
"""Đổi mật khẩu, gửi email qua SMTP thật (máy chủ SMTP giả có STARTTLS chạy tại chỗ), giới hạn tần suất, ngắt kết nối SSE và lệnh quản trị
(tăng độ phủ tuần 13). Các phần này trước đây chưa có kiểm thử: test_account.py chỉ chạy chế độ STUDYTASK_MAIL_DEBUG nên không đi qua SMTP.
API tạm cổng 8853, dữ liệu tạm. Chứng chỉ tự ký tạo lúc chạy bằng openssl, không gửi thư ra ngoài."""
import base64, http.client, json, os, re, shutil, socket, socketserver, ssl, subprocess, sys, tempfile, threading, time
from email import message_from_bytes
API = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'studytask_api.py')
PORT = 8853
D = tempfile.mkdtemp()
CERT, KEY, LOG = (os.path.join(D, x) for x in ('smtp.crt', 'smtp.key', 'srv.log'))
# SSL_CERT_FILE: tin chứng chỉ tự ký này, để ca kiểm thử vẫn đúng nếu sau này API bật kiểm tra chứng chỉ SMTP
ENV = {**os.environ, 'STUDYTASK_DATA': D, 'STUDYTASK_PORT': str(PORT), 'SSL_CERT_FILE': CERT, 'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1'}
ENV.pop('STUDYTASK_MAIL_DEBUG', None)
ok = True


def chk(n, c, extra=''):
    global ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + n + (f' | {extra}' if extra and not c else ''))


def cli(*a, pre=''):
    """Chạy một lệnh quản trị; `pre` là mã chạy trước (thay getpass khi không có bàn phím)."""
    if not pre:
        return subprocess.run([sys.executable, API, *a], env=ENV, capture_output=True, text=True, encoding='utf-8', timeout=60)
    code = f"import runpy, sys\n{pre}\nsys.argv = sys.argv[1:]\nrunpy.run_path(sys.argv[0], run_name='__main__')"
    return subprocess.run([sys.executable, '-c', code, API, *a], env=ENV, capture_output=True, text=True, encoding='utf-8', timeout=60)


def req(m, p, b=None, ck='', ip=None):
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=15)
    c.request(m, p, json.dumps(b) if b is not None else None, {'Content-Type': 'application/json', 'Cookie': ck, **({'X-Real-IP': ip} if ip else {})})
    r = c.getresponse(); sc = r.getheader('Set-Cookie') or ''; txt = r.read().decode()
    c.close()
    j = json.loads(txt) if txt.startswith('{') else {}
    return r.status, {**j, **(j.get('error') or {})}, (sc.split(';')[0] if 'st_session=' in sc else '')


login = lambda u, pw: req('POST', '/api/auth/login', {'username': u, 'password': pw})
me = lambda ck: req('GET', '/api/auth/me', ck=ck)[1].get('user')


# ── máy chủ SMTP giả: EHLO, STARTTLS bắt buộc trước AUTH, nhận thư vào THU ──
THU, PHIEN = [], []


class Smtp(socketserver.StreamRequestHandler):
    def handle(self):
        tls, auth = False, None
        say = lambda s: (self.wfile.write(s.encode() + b'\r\n'), self.wfile.flush())
        say('220 thu')
        while True:
            line = self.rfile.readline().decode('utf-8', 'replace').strip()
            cmd = line.upper()
            if not line: return
            if cmd.startswith('EHLO'): say('250-thu'); say('250 AUTH PLAIN' if tls else '250 STARTTLS')
            elif cmd == 'STARTTLS':
                say('220 ok')
                ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(CERT, KEY)
                self.connection = ctx.wrap_socket(self.connection, server_side=True)
                self.rfile, self.wfile, tls = self.connection.makefile('rb'), self.connection.makefile('wb'), True
            elif cmd.startswith('AUTH PLAIN') and tls: auth = base64.b64decode(line.split()[2]).decode().split('\0')[1:]; say('235 ok')
            elif cmd == 'DATA':
                say('354 go'); buf = b''
                while not buf.endswith(b'\r\n.\r\n'): buf += self.rfile.readline()
                PHIEN.append((tls, auth)); THU.append(message_from_bytes(buf[:-5])); say('250 ok')
            elif cmd == 'QUIT': say('221 bye'); return
            else: say('250 ok')


def cho_thu(n, giay=10):
    end = time.time() + giay
    while len(THU) < n and time.time() < end: time.sleep(0.05)
    return THU[n - 1] if len(THU) >= n else None


ma = lambda thu: re.search(r'\b(\d{6})\b', thu.get_payload(decode=True).decode()).group(1) if thu else ''


def tim_openssl():
    git = os.path.join(os.environ.get('ProgramFiles', ''), 'Git', 'usr', 'bin', 'openssl.exe')      # Windows chạy từ PowerShell
    return shutil.which('openssl') or (git if os.path.exists(git) else None)


def sse(ck, out):
    """Mở luồng sự kiện, đưa sự kiện nhận được vào out; trả socket để ngắt đột ngột như khi đóng trình duyệt."""
    s = socket.create_connection(('127.0.0.1', PORT), timeout=60)
    s.sendall(f'GET /api/events HTTP/1.1\r\nHost: x\r\nCookie: {ck}\r\n\r\n'.encode())

    def run():
        f = s.makefile('rb')
        try:
            for line in f:
                if line.startswith(b'data: '): out.append(json.loads(line[6:].decode()))
        except (OSError, ValueError): pass
    threading.Thread(target=run, daemon=True).start()
    end = time.time() + 5
    while not out and time.time() < end: time.sleep(0.05)
    return s


srv = None
try:
    openssl = tim_openssl()
    if not openssl:
        print('FAIL cần có openssl trong PATH để tạo chứng chỉ SMTP tạm'); sys.exit(1)
    subprocess.run([openssl, 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '2', '-keyout', KEY, '-out', CERT, '-subj', '/CN=127.0.0.1',
                    '-addext', 'subjectAltName=IP:127.0.0.1'], check=True, capture_output=True, env={**os.environ, 'MSYS_NO_PATHCONV': '1'})
    for u, role in (('ad01', 'admin'), ('sv01', 'student'), ('sv02', 'student'), ('sv03', 'student')):
        chk(f'lệnh create-user tạo {u}', cli('create-user', u, 'matkhau123', role, u.upper()).returncode == 0)
    log = open(LOG, 'w', encoding='utf-8')
    srv = subprocess.Popen([sys.executable, API, 'serve'], env=ENV, stderr=log, stdout=log)
    for _ in range(100):
        try:
            if req('GET', '/api/auth/me')[0] == 200: break
        except OSError: pass
        time.sleep(0.15)

    # ── đổi mật khẩu khi đang đăng nhập ──
    a, b = login('sv01', 'matkhau123')[2], login('sv01', 'matkhau123')[2]          # hai thiết bị
    doi = lambda cu, moi, ck: req('POST', '/api/auth/change-password', {'currentPassword': cu, 'newPassword': moi}, ck)
    chk('đổi mật khẩu khi chưa đăng nhập: 401', doi('matkhau123', 'matkhaumoi', '')[0] == 401)
    s, j, _ = doi('sai', 'matkhaumoi', a)
    chk('mật khẩu hiện tại sai: 401 auth/wrong-password, phiên vẫn còn', s == 401 and j.get('code') == 'auth/wrong-password' and me(a), (s, j))
    s, j, _ = doi('matkhau123', 'ngan', a)
    chk('mật khẩu mới dưới 6 ký tự: 400 auth/weak-password, chưa đổi', s == 400 and j.get('code') == 'auth/weak-password' and login('sv01', 'matkhau123')[0] == 200, (s, j))
    s, _, moi = doi('matkhau123', 'matkhaumoi', a)
    chk('đổi đúng: 200 và cấp phiên mới dùng được', s == 200 and moi and moi != a and (me(moi) or {}).get('username') == 'sv01')
    chk('phiên cũ của cả hai thiết bị hết hiệu lực', me(a) is None and me(b) is None)
    chk('mật khẩu cũ hết dùng được, mật khẩu mới dùng được', login('sv01', 'matkhau123')[0] == 401 and login('sv01', 'matkhaumoi')[0] == 200)

    # ── chưa cấu hình email ──
    s, j, _ = req('POST', '/api/account/email', {'email': 'sv01@example.com', 'password': 'matkhaumoi'}, moi)
    chk('liên kết email khi máy chủ chưa cấu hình: 503 mail-not-configured', s == 503 and j.get('code') == 'mail-not-configured', (s, j))
    chk('quên mật khẩu khi chưa cấu hình: 503', req('POST', '/api/auth/forgot', {'identifier': 'sv01'})[0] == 503)

    # ── lệnh mail-config, mail-test và gửi thật qua SMTP ──
    smtp = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Smtp); smtp.daemon_threads = True
    threading.Thread(target=smtp.serve_forever, daemon=True).start()
    r = cli('mail-config', '127.0.0.1', str(smtp.server_address[1]), 'hopthu', 'studytask@example.com', pre="import getpass; getpass.getpass = lambda *_: 'mk-smtp'")
    chk('lệnh mail-config lưu cấu hình, không in mật khẩu', r.returncode == 0 and os.path.exists(os.path.join(D, 'mail.json')) and 'mk-smtp' not in r.stdout + r.stderr, r.stderr[-300:])
    r = cli('mail-test', 'thu@example.com')
    t = cho_thu(1)
    chk('lệnh mail-test gửi được thư', r.returncode == 0 and t and t['To'] == 'thu@example.com' and t['From'] == 'studytask@example.com', r.stderr[-300:])
    chk('chỉ đăng nhập SMTP sau khi đã bật mã hóa TLS', PHIEN and PHIEN[0] == (True, ['hopthu', 'mk-smtp']))

    lk = lambda mail, pw='matkhaumoi': req('POST', '/api/account/email', {'email': mail, 'password': pw}, moi)
    chk('liên kết email: 200', lk('sv01@example.com')[0] == 200)
    t = cho_thu(2)
    chk('mã xác nhận gửi đúng địa chỉ', t and t['To'] == 'sv01@example.com' and len(ma(t)) == 6)
    s, j, _ = lk('sv01@example.com')
    chk('xin lại mã trong vòng 1 phút: 429 too-soon', s == 429 and j.get('code') == 'too-soon', (s, j))
    chk('xác nhận đúng mã: email được liên kết', req('POST', '/api/account/email/verify', {'code': ma(t)}, moi)[1].get('recoveryEmail') == 'sv01@example.com')

    chk('quên mật khẩu: 200', req('POST', '/api/auth/forgot', {'identifier': 'sv01@example.com'})[0] == 200)
    t = cho_thu(3)
    chk('xin mã lần hai ngay sau đó vẫn trả 200 như thường (không lộ tài khoản có tồn tại) và không gửi thêm thư',
        req('POST', '/api/auth/forgot', {'identifier': 'sv01'})[0] == 200 and not cho_thu(4, 1))
    dat = lambda code, pw: req('POST', '/api/auth/reset', {'identifier': 'sv01', 'code': code, 'newPassword': pw})
    chk('đặt lại bằng mã sai: 400', dat('000000' if ma(t) != '000000' else '111111', 'matkhaukhac')[0] == 400)
    chk('đặt lại bằng mật khẩu yếu: 400 và không mất mã', dat(ma(t), 'x')[0] == 400)
    chk('đặt lại bằng mã trong thư: 200, phiên cũ bị đăng xuất', dat(ma(t), 'matkhaukhac')[0] == 200 and me(moi) is None)
    chk('mã chỉ dùng được một lần', dat(ma(t), 'matkhaukhac2')[0] == 400)
    ck1 = login('sv01', 'matkhaukhac')[2]
    chk('đăng nhập bằng mật khẩu vừa đặt', ck1)

    # SMTP chết: người dùng không phải chờ, lỗi nằm trong log máy chủ
    smtp.shutdown(); smtp.server_close()
    ck2 = login('sv02', 'matkhau123')[2]
    t0 = time.time()
    s = req('POST', '/api/account/email', {'email': 'sv02@example.com', 'password': 'matkhau123'}, ck2, ip='10.0.0.2')[0]      # địa chỉ khác: hạn mức gửi thư tính theo IP
    chk('máy chủ thư không trả lời: yêu cầu vẫn xong ngay', s == 200 and time.time() - t0 < 3, s)
    end = time.time() + 25
    while 'MAIL-ERROR' not in open(LOG, encoding='utf-8').read() and time.time() < end: time.sleep(0.2)
    chk('lỗi gửi thư được ghi vào log', 'MAIL-ERROR' in open(LOG, encoding='utf-8').read())
    ma_loi = [req('POST', '/api/auth/forgot', {'identifier': f'khongco{i}'})[0] for i in range(7)]
    chk('xin mã quá 6 lần trong một giờ từ một địa chỉ: 429', ma_loi[-1] == 429, ma_loi)

    # ── ngắt kết nối SSE: máy chủ gỡ người dùng khỏi danh sách online ──
    ad = login('ad01', 'matkhau123')[2]
    uid2 = me(ck2)['uid']
    ev_ad, ev_sv = [], []
    k_ad = sse(ad, ev_ad); k_sv = sse(ck2, ev_sv)
    chk('mở luồng sự kiện nhận lời chào, thấy có quản trị viên online', ev_sv and ev_sv[0] == {'type': 'hello', 'supportOnline': True}, ev_sv)
    on = lambda v: any(e.get('type') == 'presence' and e.get('uid') == uid2 and e.get('online') is v for e in ev_ad)
    end = time.time() + 5
    while not on(True) and time.time() < end: time.sleep(0.05)
    chk('quản trị viên được báo sinh viên online', on(True), ev_ad)
    k_sv.shutdown(socket.SHUT_RDWR); k_sv.close()
    end = time.time() + 10
    while not on(False) and time.time() < end:        # máy chủ chỉ biết mất kết nối khi ghi: gửi tin để có sự kiện
        req('POST', '/api/chat/messages', {'thread': uid2, 'text': 'chào'}, ad); time.sleep(0.6)
    chk('sinh viên đóng trình duyệt: quản trị viên được báo offline', on(False), ev_ad[-3:])
    chk('API vẫn chạy bình thường sau khi ngắt kết nối', me(ck2))
    k_ad.close()

    # ── lệnh quản trị trên máy chủ ──
    r = cli('set-password', 'sv02', 'matkhaucli')
    chk('lệnh set-password đổi mật khẩu và đăng xuất phiên cũ', r.returncode == 0 and me(ck2) is None and login('sv02', 'matkhaucli')[0] == 200, r.stderr[-300:])
    r = cli('delete-user', 'sv03')
    ds = json.dumps(req('GET', '/api/doc/user', ck=ad)[1]).lower()
    chk('lệnh delete-user xóa tài khoản và hồ sơ', r.returncode == 0 and login('sv03', 'matkhau123')[0] == 401 and 'sv02' in ds and 'sv03' not in ds, r.stderr[-300:])
    chk('lệnh prune-graduation mặc định chỉ liệt kê', 'chưa xóa' in cli('prune-graduation').stdout)
    chk('lệnh lạ: in hướng dẫn, không làm gì', 'create-user' in cli('lenh-la').stdout)

    # ── dò mật khẩu (để cuối: khóa theo địa chỉ IP) ──
    kq = [login('ad01', f'sai{i}')[0] for i in range(12)]
    chk('đăng nhập sai liên tục bị khóa: 429, kể cả khi sau đó gõ đúng', kq[-1] == 429 and login('ad01', 'matkhau123')[0] == 429, kq)
    chk('đang bị khóa thì cũng không thử mã đặt lại được', dat('123456', 'matkhaukhac3')[0] == 429)
finally:
    if srv: srv.terminate(); srv.wait(10); log.close()
    shutil.rmtree(D, ignore_errors=True)
print('KẾT QUẢ:', 'TẤT CẢ ĐẠT' if ok else 'CÓ MỤC HỎNG')
sys.exit(0 if ok else 1)
