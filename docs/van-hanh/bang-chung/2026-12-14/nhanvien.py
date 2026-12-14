# Đọc sharedData/global bằng tài khoản nhân viên (nhận bản đầy đủ) trên API THỬ. Đặt mật khẩu thử trong BẢN SAO.
import hashlib, json, os, secrets, sqlite3, sys, time
D = os.path.expanduser('~/loadtest/rss'); os.chdir(D)
src = open('chay_tai.py').read()
ns = {}
exec(src[:src.index('threading.Thread(target=sampler')], ns)
db = sqlite3.connect('studytask.db', timeout=30)
cols = [r[1] for r in db.execute('PRAGMA table_info(docs)')]; idcol = 'id' if 'id' in cols else 'doc_id'
ids = {i for i, d in db.execute("SELECT %s, data FROM docs WHERE col='user'" % idcol) if json.loads(d).get('role') in ('admin', 'training')}
uid, name = next(a for a in db.execute('SELECT uid, username FROM accounts') if a[0] in ids)
pw = secrets.token_urlsafe(12); salt = secrets.token_hex(16)
db.execute('UPDATE accounts SET salt=?, pwhash=? WHERE uid=?', (salt, hashlib.pbkdf2_hmac('sha256', pw.encode(), bytes.fromhex(salt), 200000).hex(), uid)); db.commit(); db.close()
import http.client
c = http.client.HTTPConnection('127.0.0.1', 8788, timeout=60)
c.request('POST', '/api/auth/login', json.dumps({'username': name, 'password': pw}), {'Content-Type': 'application/json'})
r = c.getresponse(); r.read(); assert r.status == 200; ck = r.getheader('Set-Cookie').split(';')[0]
for nm, n, conc in [('S1-nhanvien-tuan-tu', 50, 1), ('S2-nhanvien-x5', 100, 5), ('S3-nhanvien-x10', 100, 10), ('S4-nhanvien-x10-lap', 100, 10)]:
    res = ns['burst']('/api/doc/sharedData/global', n, conc, ck)
    ns['mark'](nm, res)
