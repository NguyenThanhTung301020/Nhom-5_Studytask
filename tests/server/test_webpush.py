#!/usr/bin/env python3
"""Web Push: mã hóa đúng RFC 8291, ký VAPID, đăng ký theo tài khoản + thiết bị, gửi đúng người nhận, dọn đăng ký chết.
API tạm (cổng 8841), dữ liệu tạm, dịch vụ đẩy GIẢ ở 127.0.0.1:8842 (không gọi ra Internet)."""
import base64, http.client, json, os, shutil, sqlite3, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HERE = os.path.dirname(os.path.abspath(__file__))
SRV = os.path.join(HERE, '..', '..', 'server')
sys.path.insert(0, SRV)
import webpush as w   # noqa: E402

ok = True


def chk(n, c):
    global ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + n)


# ── 1. thuật toán: đối chiếu vector chuẩn ──
chk('AES-128-GCM đúng vector NIST (khóa 0, iv 0, 16 byte 0)', w.aes128gcm_encrypt(bytes(16), bytes(12), bytes(16)).hex() == '0388dace60b6a392f328c2b971b2fe78ab6e47d42cec13bdf53a67b21257bddf')
chk('AES-128-GCM đúng vector NIST có AAD', w.aes128gcm_encrypt(bytes.fromhex('feffe9928665731c6d6a8f9467308308'), bytes.fromhex('cafebabefacedbaddecaf888'),
    bytes.fromhex('d9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a721c3c0c95956809532fcf0e2449a6b525b16aedf5aa0de657ba637b39'),
    bytes.fromhex('feedfacedeadbeeffeedfacedeadbeefabaddad2')).hex().endswith('5bc94fbc3221a5db94fae95ae7121a47'))
rfc = w.encrypt_payload(b'When I grow up, I want to be a watermelon', w.b64d('BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4'),
    w.b64d('BTBZMqHH6r4Tts7J_aSIgg'), int.from_bytes(w.b64d('yfWPiYE-n46HLnH0KqZOF1fJJU3MYrct3AELtAQ-oRw'), 'big'), w.b64d('DGv6ra1nlYgDCS1FRnbzlw'))
chk('mã hóa đúng ví dụ RFC 8291 mục 5 (từng byte)', w.b64e(rfc) == 'DGv6ra1nlYgDCS1FRnbzlwAAEABBBP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A_yl95bQpu6cVPTpK4Mqgkf1CXztLVBSt2Ks3oZwbuwXPXLWyouBWLVWGNWQexSgSxsj_Qulcy4a-fN')
d = w.new_private(); pub = w.public_of(d)
chk('khóa công khai sinh ra nằm trên đường cong P-256', w.point_from(pub) is not None and len(pub) == 65)
sig = w.ecdsa_sign(d, b'hello')
chk('ECDSA ký rồi kiểm lại đúng; sửa nội dung thì sai', w.ecdsa_verify(pub, b'hello', sig) and not w.ecdsa_verify(pub, b'hellx', sig) and len(sig) == 64)
chk('ECDH hai phía ra cùng khóa chung', w.ecdh(d, w.public_of(7)) == w.ecdh(7, pub))
chk('điểm không nằm trên đường cong bị từ chối', w.point_from(b'\x04' + bytes(64)) is None and not w.keys_ok('AAAA', 'AAAA'))
hdr = w.vapid_header('https://fcm.googleapis.com/fcm/send/abc', d, pub, 'mailto:a@b.vn', now=1000)
t, k = hdr[len('vapid t='):].split(', k=')
h64, c64, s64 = t.split('.')
claims = json.loads(w.b64d(c64))
chk('VAPID: aud là gốc của dịch vụ đẩy, hết hạn sau 12 giờ, chữ ký kiểm được bằng khóa công khai', claims == {'aud': 'https://fcm.googleapis.com', 'exp': 1000 + 43200, 'sub': 'mailto:a@b.vn'}
    and w.ecdsa_verify(w.b64d(k), f'{h64}.{c64}'.encode(), w.b64d(s64)) and w.b64d(k) == pub)

for ep, good in (('https://fcm.googleapis.com/fcm/send/x', 1), ('https://updates.push.services.mozilla.com/wpush/v2/x', 1), ('https://web.push.apple.com/x', 1),
                 ('https://wns2-par02p.notify.windows.com/?token=x', 1), ('http://fcm.googleapis.com/x', 0), ('https://evil.example/x', 0),
                 ('https://fcm.googleapis.com.evil.example/x', 0), ('https://127.0.0.1/x', 0), ('https://localhost:8787/x', 0), ('', 0), (None, 0), ('x' * 2000, 0)):
    chk(f'endpoint {str(ep)[:45]!r} {"được nhận" if good else "bị từ chối"}', w.endpoint_ok(ep) == bool(good))
chk('máy chủ thử chỉ được nhận khi khai báo', w.endpoint_ok('http://127.0.0.1:8842/x') is False and w.endpoint_ok('http://127.0.0.1:8842/x', ('127.0.0.1',)) is True)

# ── 2. người nhận và nội dung ──
UNITS = ('admin', 'training', 'finance')
roles = {'ad': 'admin', 'dt1': 'training', 'dt2': 'training', 'tc': 'finance', 'gv': 'teacher', 'sv': 'student', 'sv2': 'student'}
rc = lambda *a: w.push_recipients(*a, UNITS, roles)
chk('sinh viên hỏi hộp thư đơn vị: mọi tài khoản đơn vị (kể cả offline), không phải người gửi', rc('sv', 'sv', 'training', False) == {'dt1', 'dt2'})
chk('sinh viên hỏi Admin: chỉ Admin', rc('sv', 'sv', 'admin', False) == {'ad'})
chk('sinh viên hỏi giáo viên: đúng giáo viên đó', rc('sv', 'sv', 'gv', False) == {'gv'})
chk('đơn vị / giáo viên trả lời: chỉ sinh viên của cuộc trò chuyện', rc('dt1', 'sv', 'training', True) == {'sv'} and rc('gv', 'sv', 'gv', True) == {'sv'})
chk('Admin nhắn trước cho sinh viên: sinh viên nhận', rc('ad', 'sv2', 'admin', True) == {'sv2'})
chk('giáo viên tự nhắn vào hộp thư của mình (thread = chính mình): không gửi cho chính họ', rc('gv', 'gv', 'gv', False) == set())
p = w.push_payload('dt1', 'sv', 'training', 'Sinh Viên Một', 'Phòng Đào tạo', '  xin   chào \n bạn ', 0)
chk('người nhận câu hỏi: tên người gửi, intent {thread}, tag theo cuộc trò chuyện, nội dung gọn', p == {'title': 'Sinh Viên Một vừa nhắn tin', 'body': 'xin chào bạn', 'tag': 'chat-sv', 'page': 'contact', 'intent': {'thread': 'sv'}})
p = w.push_payload('sv', 'sv', 'training', 'Nhân viên', 'Phòng Đào tạo', 'đã nhận', 0)
chk('người hỏi nhận trả lời: tên hộp thư, intent {box}', p['title'] == 'Phòng Đào tạo vừa nhắn tin' and p['intent'] == {'box': 'training'})
chk('chỉ có tệp: "Đã gửi tệp đính kèm"; tin dài bị cắt', w.push_payload('a', 'b', 'c', 'X', 'Y', '', 2)['body'] == 'Đã gửi tệp đính kèm'
    and len(w.push_payload('a', 'b', 'c', 'X', 'Y', 'a' * 500, 0)['body']) == 120)

# ── 3. máy chủ thật + dịch vụ đẩy giả ──
API_PORT, FAKE_PORT = 8841, 8842
D = tempfile.mkdtemp()
ENV = dict(os.environ, STUDYTASK_DATA=D, STUDYTASK_PORT=str(API_PORT), STUDYTASK_PUSH_TEST_HOSTS='127.0.0.1')
got, status_for = [], {}      # got: [(đường dẫn, tiêu đề Authorization, thân)]
lock = threading.Lock()


class Fake(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        with lock:
            got.append((self.path, self.headers.get('Authorization'), self.headers.get('Content-Encoding'), self.headers.get('TTL'), body))
        self.send_response(status_for.get(self.path, 201)); self.end_headers()

    def log_message(self, *a): pass


fake = ThreadingHTTPServer(('127.0.0.1', FAKE_PORT), Fake)
threading.Thread(target=fake.serve_forever, daemon=True).start()
subprocess.run([sys.executable, os.path.join(SRV, 'studytask_api.py'), 'create-user', 'ad01', 'adminpass1', 'admin', 'AD'], env=ENV, check=True, capture_output=True)
srv = subprocess.Popen([sys.executable, os.path.join(SRV, 'studytask_api.py'), 'serve'], env=ENV, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)


def req(m, path, b=None, ck=''):
    c = http.client.HTTPConnection('127.0.0.1', API_PORT, timeout=10)
    c.request(m, path, json.dumps(b) if b is not None else None, {'Content-Type': 'application/json', 'Cookie': ck})
    r = c.getresponse(); sc = r.getheader('Set-Cookie'); raw = r.read()
    try: js = json.loads(raw.decode()) if raw else {}
    except ValueError: js = {}
    return r.status, js, (sc.split(';')[0] if sc and 'st_session=' in sc else '')


def device(name):
    """Một thiết bị giả: khóa của trình duyệt (UA) + endpoint trỏ tới dịch vụ đẩy giả."""
    priv, auth = w.new_private(), os.urandom(16)
    return {'priv': priv, 'auth': auth, 'path': '/' + name, 'body': {'endpoint': f'http://127.0.0.1:{FAKE_PORT}/{name}',
            'keys': {'p256dh': w.b64e(w.public_of(priv)), 'auth': w.b64e(auth)}}}


def decrypt(dev, raw):
    salt, rs, idlen = raw[:16], int.from_bytes(raw[16:20], 'big'), raw[20]
    as_pub, ct = raw[21:21 + idlen], raw[21 + idlen:]
    ua_pub = w.public_of(dev['priv'])
    ikm = w._hkdf(dev['auth'], w.ecdh(dev['priv'], as_pub), b'WebPush: info\0' + ua_pub + as_pub, 32)
    cek, nonce = w._hkdf(salt, ikm, b'Content-Encoding: aes128gcm\0', 16), w._hkdf(salt, ikm, b'Content-Encoding: nonce\0', 12)
    plain = w.aes128gcm_encrypt(cek, nonce, ct[:-16])[:-16]            # CTR đối xứng: mã hóa lại bản mã ra bản rõ
    assert w.aes128gcm_encrypt(cek, nonce, plain)[-16:] == ct[-16:], 'thẻ xác thực GCM sai'
    assert rs == 4096 and plain.endswith(b'\x02')
    return json.loads(plain[:-1])


def wait_for(n, t=6):
    end = time.time() + t
    while time.time() < end:
        with lock:
            if len(got) >= n: break
        time.sleep(0.05)
    time.sleep(0.4)          # chờ thêm để chắc không có tin thừa
    with lock:
        return list(got)


try:
    for _ in range(75):
        try:
            if req('GET', '/api/auth/me')[0] == 200: break
        except OSError:
            time.sleep(0.2)
    assert srv.poll() is None, 'API thoát khi khởi động (trùng cổng?)'
    ad = req('POST', '/api/auth/login', {'username': 'ad01', 'password': 'adminpass1'})[2]
    uid, ck = {}, {}
    for u, role, extra in (('dt01', 'training', {}), ('dt02', 'training', {}), ('gv01', 'teacher', {'subjectIds': [1]}), ('sv01', 'student', {'subjectIds': [1]})):
        uid[u] = req('POST', '/api/admin/users', {'username': u, 'password': 'matkhau123', 'profile': dict(extra, name=u.upper(), role=role)}, ad)[1]['uid']
        ck[u] = req('POST', '/api/auth/login', {'username': u, 'password': 'matkhau123'})[2]
    S = uid['sv01']
    vp = os.path.join(D, 'vapid.json')

    chk('chưa đăng nhập: không xem được khóa, không đăng ký được', req('GET', '/api/push/key')[0] == 401 and req('POST', '/api/push/subscribe', {})[0] == 401)
    st, key, _ = req('GET', '/api/push/key', ck=ck['sv01'])
    chk('máy chủ tạo khóa VAPID, trả khóa công khai 65 byte', st == 200 and key['enabled'] and len(w.b64d(key['publicKey'])) == 65 and os.path.exists(vp))
    saved = json.load(open(vp))
    chk('khóa riêng lưu ở thư mục dữ liệu, khóa công khai khớp', saved['public'] == key['publicKey'] and w.b64e(w.public_of(int.from_bytes(w.b64d(saved['private']), 'big'))) == key['publicKey'])
    if os.name != 'nt': chk('vapid.json quyền 0600', oct(os.stat(vp).st_mode & 0o777) == '0o600')

    dev = {n: device(n) for n in ('sv', 'dt1', 'dt2', 'gv', 'gv_old')}
    bad = {'endpoint': 'https://evil.example/x', 'keys': dev['sv']['body']['keys']}
    chk('đăng ký tới địa chỉ lạ (không phải dịch vụ đẩy) bị từ chối', req('POST', '/api/push/subscribe', bad, ck['sv01'])[0] == 400)
    chk('đăng ký sai khóa bị từ chối', req('POST', '/api/push/subscribe', {'endpoint': dev['sv']['body']['endpoint'], 'keys': {'p256dh': 'AAAA', 'auth': 'AAAA'}}, ck['sv01'])[0] == 400)
    chk('đăng ký thiếu thân bị từ chối', req('POST', '/api/push/subscribe', {}, ck['sv01'])[0] == 400)
    for u, n in (('sv01', 'sv'), ('dt01', 'dt1'), ('dt02', 'dt2'), ('gv01', 'gv')):
        chk(f'{u} đăng ký thiết bị', req('POST', '/api/push/subscribe', dev[n]['body'], ck[u])[0] == 200)
    db = sqlite3.connect(os.path.join(D, 'studytask.db'))
    count = lambda: db.execute('SELECT COUNT(*) FROM push_subs').fetchone()[0]
    chk('bốn đăng ký, gắn với tài khoản', count() == 4 and db.execute('SELECT uid FROM push_subs WHERE endpoint=?', (dev['gv']['body']['endpoint'],)).fetchone()[0] == uid['gv01'])
    req('POST', '/api/push/subscribe', dev['sv']['body'], ck['sv01'])
    chk('đăng ký lại cùng thiết bị không nhân đôi', count() == 4)

    # sinh viên hỏi Phòng Đào tạo → cả hai tài khoản đào tạo nhận, sinh viên không tự nhận
    chk('sinh viên gửi tin cho Phòng Đào tạo', req('POST', '/api/chat/messages', {'box': 'training', 'text': 'Em hỏi về học phí'}, ck['sv01'])[0] == 200)
    r = wait_for(2)
    chk('đúng hai push: cả hai nhân viên đào tạo, không có sinh viên', sorted(x[0] for x in r) == ['/dt1', '/dt2'])
    m = decrypt(dev['dt1'], r[0][4] if r[0][0] == '/dt1' else r[1][4])
    chk('nội dung giải mã được: tiêu đề, nội dung, tag, intent {thread}', m == {'title': 'SV01 vừa nhắn tin', 'body': 'Em hỏi về học phí', 'tag': 'chat-' + S, 'page': 'contact', 'intent': {'thread': S}})
    path, auth, enc, ttl, body = r[0]
    t, kk = auth[len('vapid t='):].split(', k=')
    a, b2, c = t.split('.')
    chk('tiêu đề VAPID: chữ ký đúng khóa của máy chủ, Content-Encoding aes128gcm, có TTL', w.b64d(kk) == w.b64d(key['publicKey']) and enc == 'aes128gcm' and ttl
        and w.ecdsa_verify(w.b64d(kk), f'{a}.{b2}'.encode(), w.b64d(c)) and json.loads(w.b64d(b2))['aud'] == f'http://127.0.0.1:{FAKE_PORT}')

    # nhân viên trả lời → chỉ sinh viên nhận, intent {box}
    n0 = len(got)
    req('POST', '/api/chat/messages', {'thread': S, 'text': 'Mời em lên phòng'}, ck['dt01'])
    r = wait_for(n0 + 1)[n0:]
    chk('trả lời chỉ đến sinh viên của cuộc trò chuyện', [x[0] for x in r] == ['/sv'])
    m = decrypt(dev['sv'], r[0][4])
    chk('sinh viên nhận: tên hộp thư, intent {box}', m['title'] == 'Phòng Đào tạo vừa nhắn tin' and m['intent'] == {'box': 'training'} and m['body'] == 'Mời em lên phòng')

    # giáo viên: hộp thư riêng
    n0 = len(got)
    req('POST', '/api/chat/messages', {'box': uid['gv01'], 'text': 'Thầy ơi'}, ck['sv01'])
    r = wait_for(n0 + 1)[n0:]
    chk('tin gửi giáo viên chỉ đến giáo viên đó', [x[0] for x in r] == ['/gv'])

    # đăng ký chết (410) bị dọn; thiết bị còn lại vẫn nhận
    req('POST', '/api/push/subscribe', dev['gv_old']['body'], ck['gv01'])
    status_for['/gv_old'] = 410
    n0 = len(got)
    req('POST', '/api/chat/messages', {'box': uid['gv01'], 'text': 'Thầy ơi, lần hai'}, ck['sv01'])
    r = wait_for(n0 + 2)[n0:]
    time.sleep(0.3)
    chk('giáo viên có hai thiết bị: cả hai được gửi', sorted(x[0] for x in r) == ['/gv', '/gv_old'])
    chk('thiết bị trả 410 bị xóa khỏi bảng, thiết bị tốt còn lại', db.execute('SELECT COUNT(*) FROM push_subs WHERE endpoint LIKE ?', ('%/gv_old',)).fetchone()[0] == 0
        and db.execute('SELECT COUNT(*) FROM push_subs WHERE endpoint LIKE ?', ('%/gv',)).fetchone()[0] == 1)

    # hủy đăng ký
    chk('tài khoản khác không hủy được đăng ký của người khác', req('POST', '/api/push/unsubscribe', {'endpoint': dev['gv']['body']['endpoint']}, ck['sv01'])[0] == 200 and count() == 4)
    chk('giáo viên hủy đăng ký của mình', req('POST', '/api/push/unsubscribe', {'endpoint': dev['gv']['body']['endpoint']}, ck['gv01'])[0] == 200 and count() == 3)
    n0 = len(got)
    req('POST', '/api/chat/messages', {'box': uid['gv01'], 'text': 'Còn đó không'}, ck['sv01'])
    chk('hủy rồi thì không nhận nữa', len(wait_for(n0 + 1)) == n0)

    # đăng xuất → thiết bị thôi nhận; đăng nhập lại và đăng ký lại thì nhận lại
    chk('đăng xuất thành công', req('POST', '/api/auth/logout', ck=ck['sv01'])[0] == 200)
    left = [r[0] for r in db.execute('SELECT endpoint FROM push_subs')]
    chk('sau đăng xuất chỉ còn hai nhân viên đào tạo', sorted(e.rsplit('/', 1)[1] for e in left) == ['dt1', 'dt2'])
    ck['sv01'] = req('POST', '/api/auth/login', {'username': 'sv01', 'password': 'matkhau123'})[2]
    n0 = len(got)
    req('POST', '/api/chat/messages', {'thread': S, 'text': 'Em còn đó không'}, ck['dt01'])
    chk('sinh viên chưa đăng ký lại thì chưa nhận', len(wait_for(n0 + 1)) == n0)
    req('POST', '/api/push/subscribe', dev['sv']['body'], ck['sv01'])
    req('POST', '/api/chat/messages', {'thread': S, 'text': 'Có nhận được không'}, ck['dt01'])
    r = wait_for(n0 + 1)[n0:]
    chk('đăng ký lại sau khi đăng nhập thì nhận lại', [x[0] for x in r] == ['/sv'])

    # giới hạn số thiết bị mỗi tài khoản
    for i in range(12):
        req('POST', '/api/push/subscribe', device(f'extra{i}')['body'], ck['dt02'])
    chk('mỗi tài khoản giữ tối đa 10 thiết bị', db.execute('SELECT COUNT(*) FROM push_subs WHERE uid=?', (uid['dt02'],)).fetchone()[0] == 10)
    db.close()
    srv.terminate(); srv.wait(5)
    srv = subprocess.Popen([sys.executable, os.path.join(SRV, 'studytask_api.py'), 'serve'], env=ENV, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    for _ in range(75):
        try:
            if req('GET', '/api/auth/me')[0] == 200: break
        except OSError:
            time.sleep(0.2)
    chk('khởi động lại: khóa VAPID giữ nguyên (đăng ký cũ vẫn dùng được)', req('GET', '/api/push/key', ck=ad)[1]['publicKey'] == key['publicKey'])
finally:
    srv.terminate()
    try: srv.wait(5)
    except Exception: srv.kill()
    fake.shutdown()
    shutil.rmtree(D, ignore_errors=True)
print('ĐẠT' if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)
