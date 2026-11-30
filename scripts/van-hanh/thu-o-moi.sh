#!/bin/bash
# Thu o thay the ST500LT012 (ke hoach docs/van-hanh/17, buoc 1).
#   bash thu-o-moi.sh --kiem     chi nhan dien o va kiem tra an toan, KHONG ghi gi (khong can sudo)
#   sudo bash thu-o-moi.sh       doc SMART, GHI + DOC toan bo be mat (XOA SACH O), tu kiem tra dai, ket luan
# Chi lam viec voi dung mot o co model ST500LT012, chon qua /dev/disk/by-id.
set -uo pipefail
MODEL_CAN=ST500LT012
SIZE_CAN=500107862016

dung() { echo "DUNG: $*"; exit 1; }

shopt -s nullglob
C=()
for p in /dev/disk/by-id/ata-${MODEL_CAN}*; do case "$p" in *-part*) ;; *) C+=("$p") ;; esac; done
[ "${#C[@]}" = 1 ] || dung "can thay dung 1 o $MODEL_CAN, dang thay ${#C[@]}. Kiem tra cap SATA va cap nguon."
D="${C[0]}"
K="$(readlink -f "$D")"
B="$(basename "$K")"
MODEL="$(lsblk -dno MODEL "$K")"
SIZE="$(lsblk -bdno SIZE "$K")"
case "$MODEL" in ${MODEL_CAN}*) ;; *) dung "model '$MODEL' khong phai $MODEL_CAN" ;; esac
[ "$SIZE" -ge "$SIZE_CAN" ] || dung "dung luong $SIZE nho hon o dang dung ($SIZE_CAN)"
for m in / /boot /mnt/backup; do
  src="$(findmnt -no SOURCE "$m")" || dung "khong doc duoc nguon cua $m"
  lsblk -nslo NAME "$src" | grep -qx "$B" && dung "$K dang chua $m (o he thong)"
done
[ -z "$(lsblk -nlo MOUNTPOINTS "$K" | tr -d '[:space:]')" ] || dung "o dang co phan vung duoc gan"
lsblk -nlo TYPE,FSTYPE "$K" | grep -qE "lvm|raid|crypt|LVM2_member|swap" && dung "o co LVM/RAID/swap, khong dung"

echo "O se thu : $D"
echo "Thiet bi : $K | model $MODEL | $SIZE byte"
lsblk -o NAME,MODEL,SIZE,FSTYPE,MOUNTPOINTS "$K"
if [ "${1:-}" = "--kiem" ]; then echo "KIEM TRA AN TOAN: DAT (chua ghi gi)."; exit 0; fi

[ "$(id -u)" = 0 ] || dung "chay bang: sudo bash $0"
echo
echo "CANH BAO: TOAN BO DU LIEU tren o $MODEL ($K) se bi XOA, khong khoi phuc duoc."
read -r -p "Go dung chu XOA roi Enter de tiep tuc: " ans < /dev/tty
[ "$ans" = XOA ] || dung "khong xac nhan, chua ghi gi"

L=/home/studytask/health-logs/o-moi-$(date -u +%F-%H%M)
mkdir -p "$L"
trap 'chown -R studytask:studytask "$L"' EXIT
BATDAU="$(date '+%F %T')"
raw() { awk -v id="$1" '$1==id && NF>=10 { s=$10; for (i=11;i<=NF;i++) s=s" "$i; print s; exit }' "$2"; }

echo "== 1/4 SMART truoc khi thu"
smartctl -H -A "$D" | tee "$L/1-smart-truoc.txt"
[ -n "$(raw 5 "$L/1-smart-truoc.txt")" ] || dung "khong doc duoc SMART"

echo "== 2/4 Ghi va doc toan bo be mat (vai gio). Khong tat may."
date -u '+bat dau %F %T UTC' | tee "$L/2-badblocks.txt"
badblocks -wsv -b 4096 -t 0x00 -o "$L/2-khoi-loi.txt" "$D"
BB=$?
{ date -u '+ket thuc %F %T UTC'; echo "ma_thoat=$BB"; echo "so_khoi_loi=$(wc -l < "$L/2-khoi-loi.txt")"; } | tee -a "$L/2-badblocks.txt"

echo "== 3/4 Tu kiem tra dai (khoang 2 gio)"
smartctl -t long "$D" | tee "$L/3-bat-dau.txt"
ST=${PIPESTATUS[0]}
sleep 120
while smartctl -c "$D" | grep -q "in progress"; do
  echo "$(date '+%H:%M') $(smartctl -c "$D" | grep -oE '[0-9]+% of test remaining')"
  sleep 300
done

echo "== 4/4 SMART sau khi thu"
smartctl -H -A -l error -l selftest "$D" | tee "$L/4-smart-sau.txt"
journalctl _TRANSPORT=kernel --since "$BATDAU" --no-pager | grep -E "I/O error|Medium Error|failed command" > "$L/4-loi-nhan.txt"

{
  fail=0
  chk() { if [ "$2" = 0 ]; then echo "DAT      $1"; else echo "KHONG DAT $1"; fail=1; fi; }
  echo "# Ket luan thu o moi, $(date -u '+%F %T') UTC"
  [ "$BB" = 0 ] && [ ! -s "$L/2-khoi-loi.txt" ]; chk "badblocks: khong co khoi loi" $?
  moc="$(raw 9 "$L/1-smart-truoc.txt" | grep -oE '^[0-9]+')"
  dong="$(grep -E '^# *1 +Extended' "$L/4-smart-sau.txt" | grep "Completed without error")"
  gio="$(echo "$dong" | awk '{print $(NF-1)}')"
  [ "$ST" = 0 ] && [ -n "$dong" ] && [ -n "$moc" ] && [ "${gio:-0}" -ge "$moc" ]; chk "tu kiem tra dai MOI: Completed without error" $?
  for id in 5 187 197 198; do
    v="$(raw $id "$L/4-smart-sau.txt")"; [ "$v" = 0 ]; chk "chi so $id = 0 (doc duoc: ${v:-khong co})" $?
  done
  for id in 188 199; do
    a="$(raw $id "$L/1-smart-truoc.txt")"; b="$(raw $id "$L/4-smart-sau.txt")"
    [ -n "$b" ] && [ "$a" = "$b" ]; chk "chi so $id khong tang (truoc: $a | sau: $b)" $?
  done
  [ ! -s "$L/4-loi-nhan.txt" ]; chk "nhan he thong khong bao loi dia trong luc thu" $?
  echo
  if [ "$fail" = 0 ]; then echo "KET LUAN: DAT. Co the chuyen sang buoc 2."
  else echo "KET LUAN: KHONG DAT. Giu nguyen o cu, khong chuyen."; fi
} | tee "$L/5-ket-luan.txt"
echo "Ket qua luu tai: $L"
