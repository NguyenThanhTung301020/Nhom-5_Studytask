#!/bin/bash
# Kiểm thử luồng nộp bài trên một bản API tạm (cổng 8790, dữ liệu tạm) – không đụng dữ liệu thật
set -u
export STUDYTASK_DATA=$(mktemp -d) STUDYTASK_PORT=8790
cd "$(dirname "$0")/../../server"
python3 studytask_api.py create-user gv01 tpass12345 teacher "GV Test" >/dev/null
python3 studytask_api.py create-user sv01 spass12345 student "SV Test" >/dev/null
python3 studytask_api.py create-user sv02 opass12345 student "SV Khac" >/dev/null
python3 - <<PY
import sys; sys.path.insert(0, '.')
import studytask_api as a
a.doc_put('sharedData', 'global', {'homeworks': [
  {'id': 7, 'subjectId': 1, 'allowSubmit': True, 'allowedExts': ['pdf', 'docx']},
  {'id': 8, 'subjectId': 1, 'allowSubmit': False}], 'materials': []})
for em in ('sv01', 'sv02'):
    r = a.db().execute('select uid from accounts where username=?', (em,)).fetchone()
    p = a.doc_get('user', r[0]); p['subjectIds'] = [1] if em == 'sv01' else [2]; a.doc_put('user', r[0], p)
PY
python3 studytask_api.py serve >/tmp/api_test.log 2>&1 &
PID=$!
B=http://127.0.0.1:8790
# Chờ API trả lời thật thay vì sleep cố định; API chết hoặc không lên thì dừng ngay với lỗi rõ ràng
for i in $(seq 1 75); do
  curl -sf -o /dev/null "$B/api/auth/me" && break
  kill -0 $PID 2>/dev/null || { echo "FAIL API thoát ngay khi khởi động:"; tail -5 /tmp/api_test.log; rm -rf $STUDYTASK_DATA; exit 1; }
  sleep 0.2
done
curl -sf -o /dev/null "$B/api/auth/me" || { echo "FAIL API không sẵn sàng sau 15 giây"; kill $PID 2>/dev/null; rm -rf $STUDYTASK_DATA; exit 1; }
login() { curl -s -c /tmp/ck_$1 -H 'Content-Type: application/json' -d "{\"username\":\"$2\",\"password\":\"$3\"}" $B/api/auth/login >/dev/null; }
login s sv01 spass12345; login o sv02 opass12345; login t gv01 tpass12345
printf '%%PDF-1.4 test' > /tmp/ok.pdf
printf 'not a pdf' > /tmp/fake.pdf
printf 'hello' > /tmp/a.txt
printf 'MZ binary' > /tmp/a.exe
fail=0
# check "mô tả" MÃ_MONG_ĐỢI MÃ_THỰC_TẾ
check() { if [ "$2" = "$3" ]; then echo "PASS $1 ($3)"; else echo "FAIL $1: mong đợi $2, nhận $3 -> $(head -c 160 /tmp/resp)"; fail=1; fi; }
up() { code=$(curl -s -o /tmp/resp -w "%{http_code}" -b /tmp/ck_$1 -X POST --data-binary @$2 "$B/api/upload?filename=$3&hw=$4"); check "$6" "$5" "$code"; }
up s /tmp/ok.pdf bai.pdf 7 200 "SV nộp PDF hợp lệ"
up s /tmp/a.txt bai.txt 7 400 "SV nộp .txt khi bài chỉ nhận PDF/Word"
up s /tmp/a.exe bai.exe 7 400 "SV nộp .exe"
up s /tmp/fake.pdf gia.pdf 7 400 "SV nộp file đổi đuôi .pdf nhưng nội dung không phải PDF"
up s /tmp/ok.pdf bai.pdf 8 400 "bài tập không nhận bài nộp"
up o /tmp/ok.pdf bai.pdf 7 403 "SV môn khác nộp vào bài này"
up s /tmp/ok.pdf bai.pdf 999 400 "bài tập không tồn tại"
up t /tmp/ok.pdf bai.pdf 7 403 "giáo viên đi đường nộp bài của sinh viên"
code=$(curl -s -o /tmp/resp -w "%{http_code}" -b /tmp/ck_s -X POST --data-binary @/tmp/ok.pdf "$B/api/upload?filename=x.pdf"); check "SV tải file lên bằng đường thường" 403 "$code"
code=$(curl -s -o /tmp/resp -w "%{http_code}" -b /tmp/ck_t -X POST --data-binary @/tmp/ok.pdf "$B/api/upload?filename=x.pdf"); check "GV tải file lên bằng đường thường" 200 "$code"
# ── tải bài nộp về: chỉ người nộp và nhân viên (việc 11 tuần 6) ──
URL=$(curl -s -b /tmp/ck_s -X POST --data-binary @/tmp/ok.pdf "$B/api/upload?filename=rieng.pdf&hw=7" | python3 -c 'import sys,json; print(json.load(sys.stdin)["url"])')
case "$URL" in /uploads/submissions/*) ;; *) echo "FAIL không lấy được đường dẫn bài nộp: $URL"; fail=1;; esac
API_URL="$B/api/files/submissions/${URL##*/}"
get() { curl -s -D /tmp/hdr -o /tmp/resp -w "%{http_code}" ${2:+-b /tmp/ck_$2} "$API_URL"; }
check "người ngoài (chưa đăng nhập) mở bài nộp" 401 "$(get x '')"
check "SV khác (môn khác) mở bài nộp" 403 "$(get x o)"
check "chủ bài nộp mở lại bài của mình" 200 "$(get x s)"
grep -qi '^cache-control: private, no-store' /tmp/hdr && echo "PASS bài nộp trả Cache-Control private, no-store" || { echo "FAIL bài nộp thiếu Cache-Control private, no-store"; fail=1; }
grep -qi '^x-content-type-options: nosniff' /tmp/hdr && echo "PASS bài nộp trả nosniff" || { echo "FAIL bài nộp thiếu nosniff"; fail=1; }
check "giáo viên mở bài nộp" 200 "$(get x t)"
code=$(curl -s -o /tmp/resp -w "%{http_code}" -b /tmp/ck_s "$B/api/files/submissions/..%2F..%2Fstudytask.db"); check "đường dẫn thoát thư mục (../) bị từ chối" 404 "$code"
code=$(curl -s -o /tmp/resp -w "%{http_code}" -b /tmp/ck_t "$B/api/files/submissions/0000000000000000_khong_co.pdf"); check "tên hợp lệ nhưng không có tệp" 404 "$code"

# ── hủy nộp và cập nhật bài nộp (lỗi thử tay T1–T7 ngày 01/12: hủy nộp xong tải lại trang thì bài nộp quay lại) ──
# req NGƯỜI PHƯƠNG_THỨC ĐƯỜNG_DẪN [JSON] → in mã HTTP, thân trả về ở /tmp/resp
req() { curl -s -o /tmp/resp -w "%{http_code}" -b /tmp/ck_$1 -X $2 ${4:+-H 'Content-Type: application/json' -d "$4"} "$B/api$3"; }
SV1=$(curl -s -b /tmp/ck_s "$B/api/auth/me" | python3 -c 'import sys,json; print(json.load(sys.stdin)["user"]["uid"])')
# json_of BIỂU_THỨC: chạy biểu thức Python trên d = JSON trong /tmp/resp
json_of() { python3 -c "import sys,json; d=json.load(sys.stdin); print($1)" < /tmp/resp; }
subs_has() { req s GET "/doc/userData/$SV1" >/dev/null; json_of "'$1' in ((d.get('data') or {}).get('homeworkSubs') or {})"; }
hw_events() { req s GET "/doc/activities/$SV1" >/dev/null; json_of "sum(1 for e in (d.get('data') or {}).get('events') or [] if e.get('type')=='homework' and str(e.get('refId'))=='$1')"; }
files_left() { ls "$STUDYTASK_DATA/uploads/submissions" 2>/dev/null | wc -l | tr -d ' '; }
# Giao diện nộp bài = tải tệp lên + ghi homeworkSubs (merge) + thêm sự kiện homework vào nhật ký
submit() {   # submit MÃ_BÀI URL
  req s PUT "/doc/userData/$SV1" "{\"data\":{\"homeworkSubs\":{\"$1\":{\"status\":\"completed\",\"url\":\"$2\",\"fileName\":\"bai.pdf\",\"note\":\"\",\"at\":\"2026-12-01\"}}},\"merge\":true}" >/dev/null
  req s POST "/doc/activities/$SV1/append" "{\"field\":\"events\",\"value\":{\"type\":\"homework\",\"at\":\"2026-12-01\",\"subjectId\":1,\"refId\":$1,\"refTitle\":\"BT $1\",\"url\":\"$2\",\"fileName\":\"bai.pdf\",\"note\":\"\"},\"set\":{\"uid\":\"$SV1\",\"name\":\"SV Test\",\"username\":\"sv01\"}}"
}
check "SV ghi nộp bài 7 (homeworkSubs + nhật ký)" 200 "$(submit 7 "$URL")"
check "sau khi nộp, userData có khóa homeworkSubs[7]" True "$(subs_has 7)"
check "sau khi nộp, nhật ký có sự kiện homework của bài 7" 1 "$(hw_events 7)"
# Cập nhật bài nộp bằng tệp mới: chỉ dọn tệp KHÁC của chính sinh viên cho bài này, giữ tệp đang nộp
URL2=$(curl -s -b /tmp/ck_s -X POST --data-binary @/tmp/ok.pdf "$B/api/upload?filename=moi.pdf&hw=7" | python3 -c 'import sys,json; print(json.load(sys.stdin)["url"])')
check "dọn tệp cũ với keep sai (không phải tệp của mình) bị từ chối" 400 "$(req s POST /homework/7/submission/prune '{"keep":"/uploads/submissions/0000000000000000_khong_co.pdf"}')"
check "keep sai thì không xóa tệp nào (còn 3 tệp: bai, rieng, moi)" 3 "$(files_left)"
check "SV môn khác dọn tệp bài 7" 403 "$(req o POST /homework/7/submission/prune "{\"keep\":\"$URL2\"}")"
check "SV cập nhật bài nộp → dọn tệp cũ" 200 "$(req s POST /homework/7/submission/prune "{\"keep\":\"$URL2\"}")"
check "dọn xong chỉ còn tệp vừa nộp" 1 "$(files_left)"
check "tệp cũ sau khi cập nhật: chủ bài mở" 404 "$(get x s)"
check "tệp cũ sau khi cập nhật: giáo viên mở" 404 "$(get x t)"
API_URL="$B/api/files/submissions/${URL2##*/}"
check "tệp mới sau khi cập nhật: chủ bài mở" 200 "$(get x s)"
check "SV cập nhật bài 7 sang tệp mới" 200 "$(submit 7 "$URL2")"
# Hủy nộp: chỉ sinh viên, chỉ dữ liệu của chính mình
check "SV khác (môn khác) hủy nộp bài 7" 403 "$(req o DELETE /homework/7/submission)"
check "giáo viên gọi hủy nộp" 403 "$(req t DELETE /homework/7/submission)"
check "chưa đăng nhập gọi hủy nộp" 401 "$(curl -s -o /tmp/resp -w "%{http_code}" -X DELETE "$B/api/homework/7/submission")"
check "sau khi người khác thử hủy, bài nộp vẫn còn" True "$(subs_has 7)"
check "sau khi người khác thử hủy, tệp vẫn mở được" 200 "$(get x s)"
check "SV hủy nộp bài 7" 200 "$(req s DELETE /homework/7/submission)"
check "hủy nộp báo đã xóa khóa, 2 sự kiện, 1 tệp" "True 2 1" "$(json_of "d['removed']['homeworkSubs'], d['removed']['events'], d['removed']['files']")"
check "GET userData sau khi hủy không còn khóa 7" False "$(subs_has 7)"
check "nhật ký không còn sự kiện homework của bài 7 (Bảng điểm, Báo cáo lớp)" 0 "$(hw_events 7)"
check "liên kết bài nộp cũ: chủ bài mở" 404 "$(get x s)"
check "liên kết bài nộp cũ: giáo viên mở" 404 "$(get x t)"
check "tệp bài nộp đã bị xóa khỏi đĩa" 0 "$(files_left)"
# Giao diện vẫn lưu homeworkSubs bằng merge sau khi hủy: không được làm bài nộp quay lại
check "lưu merge homeworkSubs còn lại sau khi hủy" 200 "$(req s PUT "/doc/userData/$SV1" '{"data":{"homeworkSubs":{}},"merge":true}')"
check "sau lần lưu merge, khóa 7 vẫn không quay lại" False "$(subs_has 7)"
check "hủy lần nữa (không còn gì) vẫn trả 200" 200 "$(req s DELETE /homework/7/submission)"
# Bỏ đánh dấu hoàn thành ở bài không nộp tệp (bài 8)
check "SV đánh dấu hoàn thành bài 8" 200 "$(req s PUT "/doc/userData/$SV1" '{"data":{"homeworkSubs":{"8":{"status":"completed","url":"","fileName":"","note":"","at":"2026-12-01"}}},"merge":true}')"
check "SV bỏ đánh dấu bài 8" 200 "$(req s DELETE /homework/8/submission)"
check "GET userData sau khi bỏ đánh dấu không còn khóa 8" False "$(subs_has 8)"
kill $PID; wait $PID 2>/dev/null; rm -rf /tmp/hdr $STUDYTASK_DATA /tmp/ck_* /tmp/ok.pdf /tmp/fake.pdf /tmp/a.txt /tmp/a.exe /tmp/resp
[ $fail = 0 ] && echo "KẾT QUẢ: ĐẠT" || echo "KẾT QUẢ: CÓ LỖI"
exit $fail
