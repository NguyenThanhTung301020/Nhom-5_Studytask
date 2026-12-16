"""Web Push (RFC 8030, VAPID RFC 8292, mã hóa nội dung RFC 8291 aes128gcm) chỉ bằng thư viện chuẩn của Python.

Vì sao tự viết: máy chủ StudyTask chỉ có python3 chuẩn, không pip. `pywebpush` kéo theo `cryptography`, `py-vapid`,
`http-ece`, `requests`... mà máy chủ không có và deploy.sh không cài. Ở đây cần ba thứ, mỗi thứ vài chục dòng:
ECDSA P-256 (ký JWT của VAPID), ECDH P-256 (khóa chung với trình duyệt), AES-128-GCM (mã hóa nội dung).
Mỗi tin chỉ vài trăm byte nên bản Python thuần đủ nhanh (khoảng 30-60 ms một tin, chạy ở luồng nền).

Đã đối chiếu với ví dụ trong RFC 8291 mục 5 và vector AES-GCM của NIST (tests/server/test_webpush.py).
Khóa riêng VAPID chỉ lưu trong thư mục dữ liệu (vapid.json, quyền 0600), không đưa vào git.
"""
import base64, hashlib, hmac, json, os, secrets, struct, time
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# ── số học trên đường cong P-256 ──
P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
A = P - 3
B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
     0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)


def _add(p, q):
    if p is None: return q
    if q is None: return p
    if p[0] == q[0]:
        if (p[1] + q[1]) % P == 0: return None
        lam = (3 * p[0] * p[0] + A) * pow(2 * p[1], -1, P) % P
    else:
        lam = (q[1] - p[1]) * pow(q[0] - p[0], -1, P) % P
    x = (lam * lam - p[0] - q[0]) % P
    return x, (lam * (p[0] - x) - p[1]) % P


def _mul(k, pt):
    out = None
    while k:
        if k & 1: out = _add(out, pt)
        pt = _add(pt, pt)
        k >>= 1
    return out


def on_curve(pt):
    return pt is not None and 0 <= pt[0] < P and 0 <= pt[1] < P and (pt[1] * pt[1] - (pt[0] ** 3 + A * pt[0] + B)) % P == 0


def b64e(b):
    return base64.urlsafe_b64encode(b).rstrip(b'=').decode()


def b64d(s):
    s = str(s).strip()
    return base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))


def point_bytes(pt):
    return b'\x04' + pt[0].to_bytes(32, 'big') + pt[1].to_bytes(32, 'big')


def point_from(raw):
    """Điểm công khai 65 byte không nén; None nếu sai dạng hoặc không nằm trên đường cong."""
    if len(raw) != 65 or raw[0] != 4: return None
    pt = (int.from_bytes(raw[1:33], 'big'), int.from_bytes(raw[33:], 'big'))
    return pt if on_curve(pt) else None


def new_private():
    return secrets.randbelow(N - 1) + 1


def public_of(d):
    return point_bytes(_mul(d, G))


def ecdh(d, peer_raw):
    pt = point_from(peer_raw)
    if pt is None: raise ValueError('khóa công khai không hợp lệ')
    return _mul(d, pt)[0].to_bytes(32, 'big')


def ecdsa_sign(d, msg, k=None):
    """Chữ ký ES256 dạng r||s (64 byte) như JWT cần."""
    z = int.from_bytes(hashlib.sha256(msg).digest(), 'big')
    while True:
        kk = k or new_private()
        r = _mul(kk, G)[0] % N
        s = pow(kk, -1, N) * (z + r * d) % N
        if r and s: return r.to_bytes(32, 'big') + s.to_bytes(32, 'big')
        k = None


def ecdsa_verify(pub_raw, msg, sig):
    pt = point_from(pub_raw)
    if pt is None or len(sig) != 64: return False
    r, s = int.from_bytes(sig[:32], 'big'), int.from_bytes(sig[32:], 'big')
    if not (0 < r < N and 0 < s < N): return False
    z = int.from_bytes(hashlib.sha256(msg).digest(), 'big')
    w = pow(s, -1, N)
    pt2 = _add(_mul(z * w % N, G), _mul(r * w % N, pt))
    return pt2 is not None and pt2[0] % N == r


# ── AES-128-GCM ──
def _sbox():
    box, p, q = [0] * 256, 1, 1
    while True:
        p = p ^ ((p << 1) & 0xFF) ^ (0x1B if p & 0x80 else 0)          # nhân 3
        q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 0xFF               # chia 3
        if q & 0x80: q ^= 0x09
        x = q ^ (q << 1 | q >> 7) & 0xFF ^ (q << 2 | q >> 6) & 0xFF ^ (q << 3 | q >> 5) & 0xFF ^ (q << 4 | q >> 4) & 0xFF
        box[p] = (x ^ 0x63) & 0xFF
        if p == 1: break
    box[0] = 0x63
    return box


_SBOX = _sbox()


def _xt(a):
    return ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else a << 1


def _expand(key):
    w, rc = [list(key[i:i + 4]) for i in range(0, 16, 4)], 1
    for i in range(4, 44):
        t = list(w[i - 1])
        if i % 4 == 0:
            t = [_SBOX[t[1]] ^ rc, _SBOX[t[2]], _SBOX[t[3]], _SBOX[t[0]]]
            rc = _xt(rc)
        w.append([a ^ b for a, b in zip(w[i - 4], t)])
    return [sum(w[r * 4:r * 4 + 4], []) for r in range(11)]


def aes_block(rks, block):
    s = [b ^ k for b, k in zip(block, rks[0])]
    for rnd in range(1, 11):
        s = [_SBOX[b] for b in s]
        s = [s[(i + 4 * (i % 4)) % 16] for i in range(16)]             # ShiftRows (cột chính)
        if rnd < 10:
            m = []
            for c in range(0, 16, 4):
                a = s[c:c + 4]
                t = a[0] ^ a[1] ^ a[2] ^ a[3]
                m += [a[i] ^ t ^ _xt(a[i] ^ a[(i + 1) % 4]) for i in range(4)]
            s = m
        s = [b ^ k for b, k in zip(s, rks[rnd])]
    return bytes(s)


def _gmul(x, y):
    z, v = 0, y
    for i in range(127, -1, -1):
        if (x >> i) & 1: z ^= v
        v = (v >> 1) ^ (0xE1000000000000000000000000000000 if v & 1 else 0)
    return z


def _ghash(h, data):
    y = 0
    for i in range(0, len(data), 16):
        y = _gmul(y ^ int.from_bytes(data[i:i + 16].ljust(16, b'\0'), 'big'), h)
    return y


def aes128gcm_encrypt(key, iv, plain, aad=b''):
    """Trả về bản mã + thẻ xác thực 16 byte. iv phải 12 byte."""
    if len(key) != 16 or len(iv) != 12: raise ValueError('độ dài khóa/iv sai')
    rks = _expand(key)
    h = int.from_bytes(aes_block(rks, bytes(16)), 'big')
    j0 = iv + b'\0\0\0\1'
    out = bytearray()
    for i in range(0, len(plain), 16):
        ctr = iv + struct.pack('>I', 2 + i // 16)
        out += bytes(a ^ b for a, b in zip(plain[i:i + 16], aes_block(rks, ctr)))
    pad = lambda b: b + bytes(-len(b) % 16)
    s = _ghash(h, pad(aad) + pad(bytes(out)) + struct.pack('>QQ', len(aad) * 8, len(out) * 8))
    tag = bytes(a ^ b for a, b in zip(s.to_bytes(16, 'big'), aes_block(rks, j0)))
    return bytes(out) + tag


# ── RFC 8291: mã hóa nội dung tin ──
def _hkdf(salt, ikm, info, n):
    prk = hmac.new(salt, ikm, hashlib.sha256).digest()
    return hmac.new(prk, info + b'\x01', hashlib.sha256).digest()[:n]      # n <= 32 nên chỉ cần một khối


def encrypt_payload(plain, ua_public, auth_secret, as_private=None, salt=None):
    """Nội dung gửi đi (aes128gcm, một bản ghi). ua_public: 65 byte, auth_secret: 16 byte của trình duyệt."""
    if len(plain) > 3993: raise ValueError('nội dung quá dài (tối đa 3993 byte)')
    as_private = as_private or new_private()
    salt = salt or secrets.token_bytes(16)
    as_public = public_of(as_private)
    ikm = _hkdf(auth_secret, ecdh(as_private, ua_public), b'WebPush: info\0' + ua_public + as_public, 32)
    cek = _hkdf(salt, ikm, b'Content-Encoding: aes128gcm\0', 16)
    nonce = _hkdf(salt, ikm, b'Content-Encoding: nonce\0', 12)
    body = aes128gcm_encrypt(cek, nonce, plain + b'\x02')
    return salt + struct.pack('>IB', 4096, len(as_public)) + as_public + body


# ── VAPID (RFC 8292) ──
def load_or_create_vapid(path):
    """Khóa VAPID của máy chủ: tạo một lần, lưu vapid.json (0600) trong thư mục dữ liệu. Trả về (private int, public bytes)."""
    try:
        with open(path, encoding='utf-8') as f:
            d = int.from_bytes(b64d(json.load(f)['private']), 'big')
        if 0 < d < N: return d, public_of(d)
    except (OSError, ValueError, KeyError, TypeError):
        pass
    d = new_private()
    tmp = path + '.tmp'
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump({'private': b64e(d.to_bytes(32, 'big')), 'public': b64e(public_of(d)), 'created': time.strftime('%Y-%m-%d')}, f)
    os.replace(tmp, path)
    return d, public_of(d)


def vapid_header(endpoint, d, pub, sub, now=None):
    u = urlparse(endpoint)
    head = b64e(json.dumps({'typ': 'JWT', 'alg': 'ES256'}, separators=(',', ':')).encode())
    claims = b64e(json.dumps({'aud': f'{u.scheme}://{u.netloc}', 'exp': int(now or time.time()) + 12 * 3600, 'sub': sub},
                             separators=(',', ':')).encode())
    sig = ecdsa_sign(d, f'{head}.{claims}'.encode())
    return f'vapid t={head}.{claims}.{b64e(sig)}, k={b64e(pub)}'


# ── nơi nhận hợp lệ ──
PUSH_HOSTS = ('fcm.googleapis.com', 'push.services.mozilla.com', 'push.apple.com', 'notify.windows.com')


def endpoint_ok(endpoint, extra_hosts=()):
    """Chỉ chấp nhận https tới dịch vụ đẩy của trình duyệt (tránh dùng máy chủ để gọi tới địa chỉ tùy ý).
    extra_hosts: máy chủ thử (http cũng được), chỉ đặt qua biến môi trường STUDYTASK_PUSH_TEST_HOSTS khi kiểm thử."""
    if not isinstance(endpoint, str) or len(endpoint) > 1000: return False
    try:
        u = urlparse(endpoint)
        host = (u.hostname or '').lower()
    except ValueError:
        return False
    if host in extra_hosts and u.scheme in ('http', 'https'): return True
    return u.scheme == 'https' and u.port in (None, 443) and any(host == h or host.endswith('.' + h) for h in PUSH_HOSTS)


def keys_ok(p256dh, auth):
    try:
        return point_from(b64d(p256dh)) is not None and len(b64d(auth)) == 16
    except (ValueError, TypeError):
        return False


def send(endpoint, p256dh, auth, payload, d, pub, sub, ttl=86400, urgency='high', timeout=10):
    """Gửi một tin. Trả về mã HTTP của dịch vụ đẩy (201 là đã nhận), 0 nếu không nối được.
    404/410 nghĩa là đăng ký đã chết: người gọi phải xóa."""
    body = encrypt_payload(json.dumps(payload, ensure_ascii=False, separators=(',', ':')).encode(), b64d(p256dh), b64d(auth))
    req = Request(endpoint, data=body, method='POST', headers={
        'Authorization': vapid_header(endpoint, d, pub, sub), 'Content-Encoding': 'aes128gcm',
        'Content-Type': 'application/octet-stream', 'TTL': str(ttl), 'Urgency': urgency})
    try:
        with urlopen(req, timeout=timeout) as r:
            return r.status
    except HTTPError as e:
        return e.code
    except (URLError, OSError, ValueError):
        return 0


# ── hàm thuần: chọn người nhận và dựng nội dung ──
def push_recipients(sender, thread, box, from_staff, unit_boxes, role_by_uid):
    """Ai nhận push cho một tin mới (cùng quy tắc với publish() của /api/chat/messages, nhưng gồm cả người đang offline).
    Bên nhận gửi (from_staff) → chỉ người hỏi `thread`. Người hỏi gửi → hộp thư đơn vị: mọi tài khoản có vai trò đó;
    hộp thư giáo viên: chính giáo viên (box là uid). Không bao giờ gửi cho người gửi."""
    if from_staff:
        out = {thread}
    elif box in unit_boxes:
        out = {u for u, r in role_by_uid.items() if r == box}
    else:
        out = {box}
    out.discard(sender)
    return out


def push_payload(recipient, thread, box, from_name, box_name, text, n_files=0):
    """Nội dung thông báo cho `recipient`. Người hỏi (recipient == thread) nhận trả lời từ hộp thư `box` → intent {box};
    bên nhận nhận câu hỏi → intent {thread}. Khớp intent của thông báo trong trang (app.js)."""
    mine = recipient == thread
    text = ' '.join(str(text or '').split())
    if not text:
        text = 'Đã gửi tệp đính kèm' if n_files else 'Tin nhắn mới'
    if len(text) > 120: text = text[:117].rstrip() + '...'
    name = (box_name if mine else from_name) or 'Người dùng'
    return {'title': f'{name} vừa nhắn tin', 'body': text, 'tag': 'chat-' + thread, 'page': 'contact',
            'intent': {'box': box} if mine else {'thread': thread}}
