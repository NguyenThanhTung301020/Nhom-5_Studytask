#!/usr/bin/env python3
"""Kiểm thử: trình duyệt (qua nginx) đóng kết nối trong lúc API đang đọc yêu cầu hoặc gửi phản hồi thì KHÔNG ghi mã 500,
không ghi Traceback; lỗi thật của máy chủ vẫn trả và ghi mã 500 (việc 5 tuần 9).

API chạy ngay trong tiến trình kiểm thử (cổng tự chọn, dữ liệu tạm) để giữ yêu cầu lại đúng lúc phía gọi đã ngắt,
không phụ thuộc may rủi về thời gian. Không dùng dữ liệu người dùng thật.
"""
import http.client, io, json, os, shutil, socket, struct, sys, tempfile, threading, time

DATA = tempfile.mkdtemp()
os.environ['STUDYTASK_DATA'] = DATA
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'server'))
import studytask_api as api   # noqa: E402  (phải đặt STUDYTASK_DATA trước khi nạp)

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

fails = []


def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + ((' | ' + str(extra)) if (extra and not cond) else ''))
    if not cond:
        fails.append(name)


class Log(io.TextIOBase):
    """Thay sys.stderr: nhật ký của API và Traceback của socketserver đều đi vào đây (trên máy chủ là journalctl)."""
    def __init__(self):
        self.buf, self.lock = [], threading.Lock()

    def write(self, s):
        with self.lock:
            self.buf.append(s)
        return len(s)

    def take(self):
        with self.lock:
            s, self.buf = ''.join(self.buf), []
        return s


# Cổng chặn: khi `armed`, yêu cầu dừng ngay trước khi xử lý, chờ kiểm thử đóng kết nối rồi mới chạy tiếp
armed, entered, release = threading.Event(), threading.Event(), threading.Event()
inject = []          # ngoại lệ cần ném ra từ phần xử lý của yêu cầu kế tiếp (giả lập lỗi của máy chủ)
real_route = api.Handler.route


def gated_route(self, method, p, q):
    if armed.is_set():
        armed.clear()
        entered.set()
        release.wait(5)
    if inject:
        raise inject.pop()
    return real_route(self, method, p, q)


api.Handler.route = gated_route
finished = threading.Semaphore(0)     # mỗi kết nối được máy chủ đóng xong thì nhả một lần


class Server(api.ThreadingHTTPServer):
    def shutdown_request(self, request):
        super().shutdown_request(request)
        finished.release()


uid = api.create_account('ngat01', 'ngatpass123', {'name': 'NGAT', 'role': 'student', 'subjectIds': []})
log = Log()
real_stderr, sys.stderr = sys.stderr, log
srv = Server(('127.0.0.1', 0), api.Handler)
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()


def drain():
    while finished.acquire(blocking=False):
        pass
    log.take()


def req(method, path, body=None, cookie=''):
    drain()
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=10)
    headers = {'Cookie': cookie, 'Connection': 'close'}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers['Content-Type'] = 'application/json'
    c.request(method, path, body=data, headers=headers)
    r = c.getresponse()
    out = r.status, r.read(), r.getheader('Set-Cookie')
    c.close()
    finished.acquire(timeout=10)
    time.sleep(0.05)
    return out


def raw(method, path, body=b'', cookie='', length=None):
    head = f'{method} {path} HTTP/1.1\r\nHost: 127.0.0.1:{PORT}\r\n'
    if cookie:
        head += f'Cookie: {cookie}\r\n'
    if body or length:
        head += f'Content-Type: application/json\r\nContent-Length: {length or len(body)}\r\n'
    return head.encode() + b'\r\n' + body


def abort(s):
    """Đóng kết nối đột ngột (gửi RST)."""
    s.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack('HH' if os.name == 'nt' else 'ii', 1, 0))
    s.close()


def leave_before_reply(request, how=abort):
    """Gửi yêu cầu, đợi API nhận, đóng kết nối, rồi mới cho API xử lý và trả lời. Trả về nhật ký của yêu cầu đó."""
    drain()
    entered.clear()
    release.clear()
    armed.set()
    s = socket.create_connection(('127.0.0.1', PORT), timeout=10)
    s.sendall(request)
    ok = entered.wait(5)
    how(s)
    time.sleep(0.2)
    release.set()
    done = finished.acquire(timeout=10)
    time.sleep(0.05)
    out = log.take()
    check('  (yêu cầu tới được API và API đóng kết nối xong)', ok and done, out)
    return out


def leave_while_sending(partial):
    """Đóng kết nối đột ngột khi mới gửi một phần yêu cầu. Trả về nhật ký."""
    drain()
    s = socket.create_connection(('127.0.0.1', PORT), timeout=10)
    s.sendall(partial)
    time.sleep(0.2)
    abort(s)
    done = finished.acquire(timeout=10)
    time.sleep(0.05)
    out = log.take()
    check('  (API đóng kết nối xong)', done, out)
    return out


def quiet(name, out):
    check(name + ': không ghi mã 500', '" 500 ' not in out, out)
    check(name + ': không có Traceback', 'Traceback' not in out, out)
    check(name + ': không ghi dòng ERROR', 'ERROR' not in out, out)


try:
    st, _, sc = req('POST', '/api/auth/login', {'username': 'ngat01', 'password': 'ngatpass123'})
    check('đăng nhập được', st == 200 and sc, st)
    COOKIE = sc.split(';')[0]

    print('── Phía gọi ngắt trước khi nhận phản hồi')
    out = leave_before_reply(raw('GET', '/api/auth/me', cookie=COOKIE))
    quiet('GET, ngắt đột ngột', out)
    check('GET, ngắt đột ngột: ghi một dòng CLIENT-GONE', out.count('CLIENT-GONE') == 1, out)

    saved = json.dumps({'data': {'ghiChu': 'luu-luc-ngat'}}).encode()
    out = leave_before_reply(raw('PUT', f'/api/doc/userData/{uid}', saved, COOKIE))
    quiet('Lệnh lưu, ngắt đột ngột', out)
    check('Lệnh lưu, ngắt đột ngột: ghi một dòng CLIENT-GONE', out.count('CLIENT-GONE') == 1, out)
    st, data, _ = req('GET', f'/api/doc/userData/{uid}', cookie=COOKIE)
    check('Lệnh lưu, ngắt đột ngột: dữ liệu vẫn được ghi đủ', st == 200 and b'luu-luc-ngat' in data, (st, data[:200]))

    saved = json.dumps({'data': {'ghiChu': 'luu-luc-dong-thuong'}}).encode()
    out = leave_before_reply(raw('PUT', f'/api/doc/userData/{uid}', saved, COOKIE), how=lambda s: s.close())
    quiet('Lệnh lưu, đóng thường (như nginx)', out)
    st, data, _ = req('GET', f'/api/doc/userData/{uid}', cookie=COOKIE)
    check('Lệnh lưu, đóng thường: dữ liệu vẫn được ghi đủ', st == 200 and b'luu-luc-dong-thuong' in data, (st, data[:200]))

    out = leave_before_reply(raw('GET', '/api/chat/status'))
    quiet('Phản hồi báo lỗi 401, ngắt đột ngột', out)
    check('Phản hồi 401: ghi một dòng CLIENT-GONE', out.count('CLIENT-GONE') == 1, out)

    print('── Phía gọi ngắt khi đang gửi yêu cầu')
    quiet('Ngắt giữa dòng yêu cầu', leave_while_sending(b'GET /api/au'))
    quiet('Ngắt giữa phần tiêu đề', leave_while_sending(b'GET /api/auth/me HTTP/1.1\r\nHost: x\r\n'))
    quiet('Ngắt giữa phần thân', leave_while_sending(raw('PUT', f'/api/doc/userData/{uid}', b'{"data":', COOKIE, length=100)))

    print('── Lỗi thật của máy chủ vẫn được ghi')
    for label, err in (('Lỗi trong mã', RuntimeError('loi-gia-lap')),
                       ('Lỗi kết nối không phải của phía gọi', ConnectionResetError('dich-vu-ngoai'))):
        inject.append(err)
        st, data, _ = req('GET', '/api/auth/me', cookie=COOKIE)
        out = log.take()
        check(label + ': trả 500', st == 500 and b'internal' in data, (st, data))
    for label, err in (('Lỗi trong mã', RuntimeError('loi-gia-lap')),
                       ('Lỗi kết nối không phải của phía gọi', ConnectionResetError('dich-vu-ngoai'))):
        inject.append(err)
        drain()
        c = socket.create_connection(('127.0.0.1', PORT), timeout=10)
        c.sendall(raw('GET', '/api/auth/me', cookie=COOKIE))
        c.shutdown(socket.SHUT_WR)
        while c.recv(4096):
            pass
        c.close()
        finished.acquire(timeout=10)
        time.sleep(0.05)
        out = log.take()
        check(label + ': nhật ký có dòng ERROR và mã 500', 'ERROR ' in out and '" 500 ' in out, out)

    inject.append(RuntimeError('loi-gia-lap'))
    out = leave_before_reply(raw('GET', '/api/auth/me', cookie=COOKIE))
    check('Lỗi thật và phía gọi đã ngắt: vẫn ghi dòng ERROR', 'loi-gia-lap' in out, out)
    check('Lỗi thật và phía gọi đã ngắt: không có Traceback', 'Traceback' not in out, out)

    st, data, _ = req('GET', '/api/auth/me', cookie=COOKIE)
    check('API vẫn phục vụ sau các lần ngắt', st == 200 and b'ngat01' in data, (st, data))
finally:
    sys.stderr = real_stderr
    release.set()
    srv.shutdown()
    srv.server_close()
    if api._db is not None:
        api._db.close()
    shutil.rmtree(DATA, ignore_errors=True)

print('\nKẾT QUẢ:', 'ĐẠT' if not fails else 'KHÔNG ĐẠT (%d): %s' % (len(fails), ', '.join(fails)))
sys.exit(1 if fails else 0)
