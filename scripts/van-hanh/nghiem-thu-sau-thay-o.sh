#!/bin/bash
# Phan nghiem thu can sudo sau khi thay o (docs/van-hanh/17, buoc 3).
#   sudo bash nghiem-thu-sau-thay-o.sh
# Khong doi cau hinh. Chi tao mot ban sao luu moi (dich vu sao luu co san) va ghi ket qua.
set -uo pipefail
[ "$(id -u)" = 0 ] || { echo "Chay bang: sudo bash $0"; exit 1; }
H=/home/studytask
OUT="$H/health-logs/nghiem-thu-sudo-$(date -u +%F-%H%M).txt"

{
  echo "# $(date -u '+%F %T') UTC, khoi dong luc $(uptime -s)"

  echo "== 1. SMART o dang dung (moc moi)"
  for d in /dev/disk/by-id/ata-ST500LT012*; do
    case "$d" in *-part*) continue ;; esac
    smartctl -H -A "$d"
  done

  echo "== 2. Sao luu moi tren o moi"
  systemctl start studytask-backup.service
  echo "ket qua dich vu: $(systemctl show -p Result --value studytask-backup.service)"
  tail -1 /mnt/backup/studytask/backup.log

  echo "== 3. Thu khoi phuc ban vua tao"
  runuser -l studytask -c 'bash ~/setup/studytask-restore-test.sh' 2>&1 | grep -vE ': OK$'

  echo "== 4. Tuong lua"
  ufw status numbered

  echo "== 5. dpkg --verify, so voi moc truoc khi chuyen"
  dpkg --verify > /root/dpkg-sau.txt 2>&1
  echo "so dong truoc: $(wc -l < "$H/dpkg-truoc.txt") | sau: $(wc -l < /root/dpkg-sau.txt)"
  echo "dong moi phat sinh:"
  comm -13 <(sort "$H/dpkg-truoc.txt") <(sort /root/dpkg-sau.txt)
  echo "(het)"

  echo "== 6. kdump"
  kdump-config show

  echo "== 7. LVM"
  pvs; vgs; lvs

  echo "== 8. Loi dia tu luc khoi dong"
  journalctl -b _TRANSPORT=kernel --no-pager | grep -cE "I/O error|Medium Error|failed command|EXT4-fs error"
} 2>&1 | tee "$OUT"
chown studytask:studytask "$OUT"
echo "Da luu: $OUT"
