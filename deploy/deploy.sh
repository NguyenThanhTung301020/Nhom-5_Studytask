#!/bin/bash
# Triển khai StudyTask lên server Ubuntu (nginx + API Python + Cloudflare Tunnel).
# Chạy trong thư mục đã clone repo:   sudo bash deploy/deploy.sh
# Chạy lại nhiều lần được; lần đầu sẽ sao lưu web và cấu hình nginx hiện có.
# Giao diện được dựng bằng Vite (cần Node 20.19+ hoặc 22.12+ cài cho cả hệ thống, và mạng để tải gói).
# Máy chủ không có Node: dựng ở máy khác, chép thư mục dist/ vào repo rồi chạy:  sudo bash deploy/deploy.sh --prebuilt
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
WEB=/var/www/studytask
OWNER="${SUDO_USER:-studytask}"
PREBUILT=0; [ "${1:-}" = "--prebuilt" ] && PREBUILT=1

# Dựng TRƯỚC khi đụng tới hệ thống: lỗi ở bước này thì máy chủ giữ nguyên bản đang chạy.
echo "== 0. Dựng giao diện =="
if [ "$PREBUILT" = 1 ]; then
  echo "Dùng bản đã dựng sẵn trong $REPO/dist"
else
  if ! command -v npm >/dev/null || ! node -e 'const [a,b]=process.versions.node.split(".").map(Number); process.exit(a>22||(a===22&&b>=12)||(a===20&&b>=19)?0:1)'; then
    echo "LỖI: cần Node 20.19+ hoặc 22.12+ (đang có: $(node -v 2>/dev/null || echo không có)). Chưa thay đổi gì trên máy chủ." >&2
    exit 1
  fi
  # Chạy bằng tài khoản thường để node_modules/ và dist/ không thuộc root; chỉ cài gói cần để dựng
  sudo -u "$OWNER" -H bash -c 'set -e; cd "$1"; npm ci --omit=dev --no-audit --no-fund; npm run build' _ "$REPO"
fi
if [ ! -f "$REPO/dist/index.html" ] || ! ls "$REPO"/dist/assets/*.js >/dev/null 2>&1; then
  echo "LỖI: không thấy bản dựng trong $REPO/dist. Chưa thay đổi gì trên máy chủ." >&2
  exit 1
fi

echo "== 1. Sao lưu =="
[ -d "$WEB" ] && [ ! -d "$WEB.bak" ] && cp -a "$WEB" "$WEB.bak" || true
[ -f /etc/nginx/sites-available/studytask ] && [ ! -f /etc/nginx/sites-available/studytask.bak ] && \
  cp /etc/nginx/sites-available/studytask /etc/nginx/sites-available/studytask.bak || true

echo "== 2. Thư mục dữ liệu (không nằm trong web root) =="
install -d -o "$OWNER" -g "$OWNER" -m 750 /var/lib/studytask /var/lib/studytask/uploads
chmod 755 /var/lib/studytask          # nginx cần đi qua để phục vụ /uploads
chmod 755 /var/lib/studytask/uploads  # nginx (www-data) phải đọc được thư mục này, nếu để 750 thì mọi tệp /uploads/ trả 403 (12/11/2026); bài nộp vẫn do API kiểm soát
# Kho sách điện tử: PDF ở library/books (không công khai, chỉ nginx nội bộ + API), ảnh bìa ở uploads/library; nginx phải đọc được
install -d -o "$OWNER" -g "$OWNER" -m 755 /var/lib/studytask/library /var/lib/studytask/library/books /var/lib/studytask/uploads/library

echo "== 3. API =="
install -d -m 755 /opt/studytask
python3 -c "import ast,sys;[ast.parse(open(f,encoding='utf-8').read()) for f in sys.argv[1:]]" "$REPO/server/studytask_api.py" "$REPO/server/webpush.py"
install -m 644 "$REPO/server/studytask_api.py" /opt/studytask/studytask_api.py
install -m 644 "$REPO/server/webpush.py" /opt/studytask/webpush.py   # Web Push (chỉ thư viện chuẩn), cùng thư mục với studytask_api.py
install -m 644 "$REPO/deploy/studytask-api.service" /etc/systemd/system/studytask-api.service
systemctl daemon-reload
systemctl enable studytask-api
systemctl restart studytask-api        # lần chạy đầu tự chuyển cơ sở dữ liệu (nếu còn lược đồ cũ) và sao lưu trước

echo "== 4. Giao diện (chỉ bản dựng trong dist/; mã nguồn, docs/, tests/, server/ không công khai) =="
# Chép sang thư mục mới rồi đổi tên: không để lẫn tệp của bản trước, và còn bản trước ở $WEB.prev để lùi
rm -rf "$WEB.new"
install -d -m 755 "$WEB.new"
cp -a "$REPO/dist/." "$WEB.new/"
chmod -R u+rwX,go+rX "$WEB.new"
chown -R "$OWNER:$OWNER" "$WEB.new"
if [ -d "$WEB" ]; then rm -rf "$WEB.prev"; mv "$WEB" "$WEB.prev"; fi
mv "$WEB.new" "$WEB"

echo "== 5. nginx =="
install -m 644 "$REPO/deploy/nginx-studytask.conf" /etc/nginx/sites-available/studytask
ln -sfn /etc/nginx/sites-available/studytask /etc/nginx/sites-enabled/studytask
nginx -t
systemctl reload nginx

sleep 1
echo "API: $(systemctl is-active studytask-api)"
curl -s http://127.0.0.1:8787/api/auth/me; echo
echo "XONG – giao diện: $(cd "$WEB" && ls assets/*.js)"
echo "Lùi giao diện về bản trước: sudo mv $WEB $WEB.loi && sudo mv $WEB.prev $WEB"
