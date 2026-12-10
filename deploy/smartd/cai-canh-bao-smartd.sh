#!/bin/bash
# Cài cách nhận cảnh báo smartd qua email (việc "chọn và cài cách nhận cảnh báo smartd", tuần 10) và đọc SMART.
# Chạy:  sudo bash cai-canh-bao-smartd.sh [địa-chỉ-nhận]   (cần 05studytask-mail cùng thư mục)
# Làm: (1) chép 05studytask-mail vào /etc/smartmontools/run.d/; (2) ghi địa chỉ nhận nếu có tham số;
#      (3) gửi thử một thư; (4) lưu `smartctl -H -A` vào ~/health-logs để đọc chỉ số 193.
set -u
[ "$(id -u)" = 0 ] || { echo "Cần chạy bằng sudo"; exit 1; }
HERE="$(cd "$(dirname "$0")" && pwd)"
RUND=/etc/smartmontools/run.d
install -m 755 -o root -g root "$HERE/05studytask-mail" "$RUND/05studytask-mail" || exit 1
if [ -n "${1:-}" ]; then
  printf '%s\n' "$1" > /etc/studytask-smart-alert.to; chmod 644 /etc/studytask-smart-alert.to
fi
echo "Đã cài $RUND/05studytask-mail; người nhận: $(cat /etc/studytask-smart-alert.to 2>/dev/null || echo 'tài khoản gửi trong mail.json')"
echo "--- Gửi thử qua run-parts (đúng đường smartd dùng)"
SMARTD_SUBJECT='THU NGHIEM canh bao smartd' \
SMARTD_FULLMESSAGE="Day la thu thu nghiem tu $(hostname) luc $(date -u '+%F %T') UTC. Neu nhan duoc thu nay thi smartd da co duong gui canh bao." \
SMARTD_ADDRESS=root run-parts --report --regex '^05' -- "$RUND"; echo "ma_thoat_gui_thu: $?"
OWNER="$(stat -c %U /home/studytask 2>/dev/null || echo studytask)"
OUT="/home/studytask/health-logs/smart-193-$(date -u +%F-%H%M).txt"
DEV="$(lsblk -dno NAME,TYPE | awk '$2=="disk"{print "/dev/"$1; exit}')"
{ echo "thoi_diem_utc: $(date -u '+%F %T')"; echo "thiet_bi: $DEV"; smartctl -H -A "$DEV" | sed -E 's/(Serial Number:).*/\1 (da che)/'; } > "$OUT" 2>&1
chown "$OWNER": "$OUT"
echo "Đã lưu $OUT"; grep -E 'PASSED|FAILED|Load_Cycle|Power_On_Hours|Reallocated|Pending|Offline_Unc|Temperature' "$OUT"
