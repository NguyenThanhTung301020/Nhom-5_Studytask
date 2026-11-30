#!/bin/bash
# Kiem tra truoc khi tat may de lap o moi. Khong sua du lieu cua he thong:
# chi tao mot ban sao luu moi (dich vu sao luu san co) va xoa bo nho dem doc de doc that tu dia.
set -uo pipefail
[ "$(id -u)" = 0 ] || { echo "Chay bang: sudo bash $0"; exit 1; }
mkdir -p /home/studytask/health-logs
OUT=/home/studytask/health-logs/truoc-tat-may-$(date -u +%F-%H%M).txt

run() {
  local fail=0 n=0 f d
  echo "# $(date -u '+%F %T') UTC  may: $(hostname)"
  echo "== 1. Sao luu moi"
  if systemctl start studytask-backup.service && [ "$(systemctl show -p Result --value studytask-backup.service)" = success ]; then
    echo "DAT: $(tail -1 /mnt/backup/studytask/backup.log)"
  else echo "LOI: sao luu khong thanh cong"; fail=1; fi

  echo "== 2. Doc lai toan bo /boot tu dia"
  local since; since="$(date '+%F %T')"
  sync; echo 3 > /proc/sys/vm/drop_caches
  while IFS= read -r -d '' f; do
    n=$((n+1)); cat "$f" > /dev/null || { echo "LOI doc: $f"; fail=1; }
  done < <(find /boot -xdev -type f -print0)
  echo "da doc $n tep"
  [ "$n" -gt 0 ] || fail=1

  echo "== 3. Loi dia phat sinh khi doc"
  if journalctl _TRANSPORT=kernel --since "$since" --no-pager | grep -E "I/O error|Medium Error"; then fail=1; else echo "khong co"; fi

  echo "== 4. Cau hinh khoi dong"
  if grub-script-check /boot/grub/grub.cfg; then echo "grub.cfg hop le"; else echo "LOI grub.cfg"; fail=1; fi

  echo "== 5. SMART o dang dung (de so sau)"
  for d in /dev/disk/by-id/ata-WDC_WD5000BPVT-*; do
    case "$d" in *-part*) continue ;; esac
    smartctl -H -A "$d"
  done

  echo
  if [ "$fail" = 0 ]; then echo "KET LUAN: DAT. Co the tat may bang: sudo poweroff"
  else echo "KET LUAN: CHUA DAT. KHONG tat may; gui ket qua nay de xem lai."; fi
  return "$fail"
}

run 2>&1 | tee "$OUT"
rc=${PIPESTATUS[0]}
chown studytask:studytask "$OUT"
echo "Da luu: $OUT"
exit "$rc"
