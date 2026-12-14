# Tạo bản sao CSDL để kiểm tải, đặt mật khẩu THỬ (ngẫu nhiên) cho một số tài khoản TRONG BẢN SAO, ghi accounts.csv.
import csv, hashlib, json, os, secrets, sqlite3
D = os.path.expanduser('~/loadtest/rss')
os.makedirs(D, mode=0o700, exist_ok=True)
dst_path = os.path.join(D, 'studytask.db')
for x in ('', '-wal', '-shm'):
    if os.path.exists(dst_path + x): os.remove(dst_path + x)
src = sqlite3.connect('file:/var/lib/studytask/studytask.db?mode=ro', uri=True)
dst = sqlite3.connect(dst_path); src.backup(dst); src.close()
dst.execute('DELETE FROM sessions'); dst.execute('DELETE FROM contact_email'); dst.execute('DELETE FROM codes')
cols = [r[1] for r in dst.execute('PRAGMA table_info(docs)')]
idcol = 'id' if 'id' in cols else 'doc_id'
roles = {i: json.loads(d).get('role') for i, d in dst.execute("SELECT %s, data FROM docs WHERE col='user'" % idcol)}
acc = dst.execute('SELECT uid, username FROM accounts ORDER BY uid').fetchall()
st = [a for a in acc if roles.get(a[0]) == 'student'][:200]
te = [a for a in acc if roles.get(a[0]) == 'teacher'][:10]
pw = secrets.token_urlsafe(12)
with open(os.path.join(D, 'accounts.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['username', 'password', 'role'])
    for uid, name in st + te:
        salt = secrets.token_hex(16)
        dst.execute('UPDATE accounts SET salt=?, pwhash=? WHERE uid=?', (salt, hashlib.pbkdf2_hmac('sha256', pw.encode(), bytes.fromhex(salt), 200000).hex(), uid))
        w.writerow([name, pw, roles[uid]])
dst.commit(); dst.close()
os.chmod(dst_path, 0o600); os.chmod(os.path.join(D, 'accounts.csv'), 0o600)
print('tai khoan thu:', len(st), 'sinh vien,', len(te), 'giao vien')
