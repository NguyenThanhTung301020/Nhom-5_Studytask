#!/bin/bash
# Chuyen he thong sang o moi ST500LT012 qua SSH, khong can USB hay man hinh
# (ke hoach docs/van-hanh/17, buoc 2). Chi DOC o cu; moi thao tac chia, dinh dang, ghi deu tren o moi.
#   bash chuyen-o.sh kiem        nhan dien hai o, khong ghi gi (co sudo thi kiem them LVM)
#   sudo bash chuyen-o.sh tao    chia phan vung + dinh dang o moi (XOA SACH O MOI)
#   sudo bash chuyen-o.sh chep   chep he thong sang o moi va cau hinh khoi dong (chay lai duoc)
#   sudo bash chuyen-o.sh thu    khoi dong thu o moi trong may ao, khong mang, khong ghi xuong o
#   sudo bash chuyen-o.sh chot   dung web, sao luu, chep lan cuoi, doi chieu; sau do tat may doi o
set -Eeuo pipefail
export LVM_SUPPRESS_FD_WARNINGS=1   # lenh LVM khong in canh bao ve tep khoa va nhat ky dang mo

MODEL_MOI=ST500LT012
MODEL_CU="WDC WD5000BPVT"
VG=studytask-vg
VG_CU=ubuntu-vg
ROOT_MOI=/dev/mapper/studytask--vg-ubuntu--lv
T=/mnt/o-moi
LOGS=/home/studytask/health-logs
THAY=/home/studytask/chuyen-o-thay-the
DV_DUNG="apt-daily.timer apt-daily-upgrade.timer unattended-upgrades studytask-backup.timer studytask-api"
L=""
DA_DUNG_DV=0

dung() { echo "DUNG: $*" >&2; exit 1; }
can_root() { [ "$(id -u)" = 0 ] || dung "chay bang: sudo bash $0 $PHA"; }
dia_cua() { lsblk -nslo NAME,TYPE "$1" | awk '$2=="disk"{print $1}' | sort -u; }

nhan_o() {
  local c=() p m src
  shopt -s nullglob
  for p in /dev/disk/by-id/ata-${MODEL_MOI}*; do
    case "$p" in *-part*) ;; *) c+=("$p") ;; esac
  done
  shopt -u nullglob
  [ "${#c[@]}" = 1 ] || dung "can thay dung 1 o $MODEL_MOI, dang thay ${#c[@]}"
  MOI="${c[0]}"
  MOI_DEV="$(readlink -f "$MOI")"
  MOI_B="$(basename "$MOI_DEV")"
  CU_B="$(dia_cua "$(findmnt -no SOURCE /)")"
  [ "$(wc -w <<<"$CU_B")" = 1 ] || dung "he thong goc khong nam tron tren mot o"
  CU_DEV="/dev/$CU_B"
  case "$(lsblk -dno MODEL "$CU_DEV")" in
    "$MODEL_CU"*) ;;
    *) dung "he thong khong chay tren o cu $MODEL_CU (da chuyen o roi?)" ;;
  esac
  case "$(lsblk -dno MODEL "$MOI_DEV")" in
    "$MODEL_MOI"*) ;;
    *) dung "o dich khong phai $MODEL_MOI" ;;
  esac
  [ "$MOI_B" != "$CU_B" ] || dung "o moi trung o cu"
  for m in / /boot /mnt/backup; do
    src="$(findmnt -no SOURCE "$m")" || dung "khong doc duoc nguon cua $m"
    [ "$(dia_cua "$src")" = "$CU_B" ] || dung "$m khong nam tren o cu $CU_DEV"
  done
}

# Bo cuc o cu: dung 3 phan vung; o moi phai chua vua.
bo_cuc() {
  local n i cuoi tong
  n="$(lsblk -nlo NAME,TYPE "$CU_DEV" | awk '$2=="part"' | wc -l)"
  [ "$n" = 3 ] || dung "o cu co $n phan vung, script chi viet cho 3 (BIOS boot, /boot, LVM)"
  [ "$(findmnt -no SOURCE /boot)" = "${CU_DEV}2" ] || dung "/boot khong phai phan vung 2 cua o cu"
  for i in 1 2 3; do
    BD[$i]="$(cat "/sys/class/block/${CU_B}$i/start")"
    SL[$i]="$(cat "/sys/class/block/${CU_B}$i/size")"
    KT[$i]=$(( BD[i] + SL[i] - 1 ))
  done
  [ "$(cat "/sys/class/block/$CU_B/queue/logical_block_size")" = 512 ] || dung "o cu khong dung sector 512"
  [ "$(cat "/sys/class/block/$MOI_B/queue/logical_block_size")" = 512 ] || dung "o moi khong dung sector 512"
  tong="$(cat "/sys/class/block/$MOI_B/size")"
  cuoi=$(( tong - 34 ))
  [ "${KT[3]}" -le "$cuoi" ] || dung "o moi nho hon: can toi sector ${KT[3]}, chi co $cuoi"
}

thu_o_dat() {
  local d
  d="$(ls -d "$LOGS"/o-moi-* 2>/dev/null | sort | tail -1 || true)"
  [ -n "$d" ] && grep -q '^KET LUAN: DAT' "$d/5-ket-luan.txt" 2>/dev/null
}

khong_gan() { [ -z "$(lsblk -nlo MOUNTPOINTS "$MOI_DEV" | tr -d '[:space:]')" ] || dung "o moi dang co phan vung duoc gan"; }

vg_tren_o_moi() {
  local pv
  vgs "$VG" >/dev/null 2>&1 || dung "chua co nhom o $VG (chay 'tao' truoc)"
  pv="$(pvs --noheadings -o pv_name -S vg_name="$VG" | tr -d ' ')"
  [ "$pv" = "${MOI_DEV}3" ] || dung "$VG khong nam rieng tren ${MOI_DEV}3 (dang: $pv)"
}

khong_cai_goi() {
  if pgrep -x 'apt|apt-get|dpkg' >/dev/null; then dung "dang co tien trinh cai goi (apt/dpkg), doi xong roi chay lai"; fi
}

mo_nhat_ky() {
  L="$LOGS/chuyen-o-$PHA-$(date -u +%F-%H%M%S)"
  mkdir -p "$L"
  exec > >(tee -a "$L/nhat-ky.txt") 2>&1
  echo "# $PHA, bat dau $(date -u '+%F %T') UTC"
}

# Cac diem gan nay la ban "slave" cua he thong dang chay: thao khong lan nguoc ra ngoai.
thao_chroot() {
  local m
  for m in "$T/run" "$T/sys" "$T/proc" "$T/dev"; do
    if mountpoint -q "$m"; then umount -R "$m" 2>/dev/null || umount -R -l "$m" || echo "CANH BAO: khong thao duoc $m"; fi
  done
}

thao() {
  local m
  thao_chroot
  for m in "$T/mnt/backup" "$T/boot" "$T"; do
    if mountpoint -q "$m"; then umount "$m" || echo "CANH BAO: khong thao duoc $m"; fi
  done
}

ket_thuc() {
  local rc=$?
  trap - EXIT ERR
  set +e
  thao
  if [ "$DA_DUNG_DV" = 1 ]; then
    echo "Chua xong: bat lai cac dich vu tren o cu."
    systemctl start $DV_DUNG
    echo "studytask-api: $(systemctl is-active studytask-api)"
  fi
  [ -n "$L" ] && chown -R studytask:studytask "$L"
  [ "$rc" = 0 ] || echo "THAT BAI (ma $rc). Gui ket qua nay de xem lai."
  exit "$rc"
}

# Dich vu co khong gian gan rieng nhan ban sao cac diem gan duoi $T va co the giu lai sau khi thao,
# lam nhom o moi khong tat duoc. Go chung trong tung khong gian do; dat private truoc de khong lan ra ngoai.
go_gan_sot() {
  local p ns minh
  declare -A da=()
  minh="$(stat -L -c %i /proc/self/ns/mnt)"
  for p in /proc/[0-9]*; do
    grep -qsF -e " $T " -e " $T/" "$p/mountinfo" || continue
    ns="$(stat -L -c %i "$p/ns/mnt" 2>/dev/null)" || continue
    if [ "$ns" = "$minh" ] || [ -n "${da[$ns]:-}" ]; then continue; fi
    da[$ns]=1
    echo "go diem gan con sot trong khong gian rieng cua tien trinh ${p##*/}"
    nsenter --mount="$p/ns/mnt" sh -c 'mount --make-rprivate "$1" && umount -R -l "$1"' sh "$T" \
      || echo "CANH BAO: khong go duoc o tien trinh ${p##*/}"
  done
}

kiem_dich() {
  local m src
  for m in "$T" "$T/boot" "$T/mnt/backup"; do
    mountpoint -q "$m" || dung "$m chua duoc gan"
    src="$(findmnt -no SOURCE "$m")"
    [ "$(dia_cua "$src")" = "$MOI_B" ] || dung "$m khong nam tren o moi"
  done
}

gan_dich() {
  khong_gan
  if mountpoint -q "$T"; then dung "$T dang duoc gan san"; fi
  vgchange -ay "$VG" >/dev/null
  udevadm settle
  mkdir -p "$T"
  mount "$ROOT_MOI" "$T"
  mkdir -p "$T/boot" "$T/mnt/backup"
  mount "${MOI}-part2" "$T/boot"
  mount "/dev/$VG/backup" "$T/mnt/backup"
  kiem_dich
}

dong_bo() {
  local ten="$1" rc=0
  shift
  echo "-- chep $ten"
  rsync -aHAXSx --numeric-ids --delete --info=progress2 "$@" 2>"$L/rsync-$ten.loi" || rc=$?
  echo
  if grep -q "Input/output error" "$L/rsync-$ten.loi"; then
    grep "Input/output error" "$L/rsync-$ten.loi"
    dung "co tep doc loi tren o cu (danh sach o tren)"
  fi
  case "$rc" in
    0) ;;
    24) echo "ghi chu: vai tep tam bien mat trong luc chep (binh thuong khi may dang chay)" ;;
    *) head -20 "$L/rsync-$ten.loi"; dung "rsync $ten loi, ma $rc" ;;
  esac
}

# Tep khong doc duoc tren o cu: dat ban tot (da doi chieu) vao $THAY theo dung duong dan goc.
# Vi du $THAY/var/lib/x thay cho /var/lib/x. rsync khong doc tep goc va moi lien ket cung cua no.
doc_thay_the() {
  local f goc p
  LOAI_TRU=()
  THAY_DS=()
  [ -d "$THAY" ] || return 0
  while IFS= read -r -d '' f; do
    goc="${f#"$THAY"}"
    [ -f "$goc" ] || dung "tep thay the khong ung voi tep nao tren o cu: ${f#"$THAY"}"
    [ "$(stat -c %d "$goc")" = "$(stat -c %d /)" ] || dung "chi thay duoc tep tren phan vung goc: ${f#"$THAY"}"
    [ "$(stat -c %s "$f")" = "$(stat -c %s "$goc")" ] || dung "tep thay the khac kich thuoc tep goc: ${f#"$THAY"}"
    while IFS= read -r p; do
      LOAI_TRU+=("--exclude=$p")
      THAY_DS+=("$f|$goc|$p")
      echo "dung ban thay the cho: $p"
    done < <(find / -xdev -samefile "$goc")
  done < <(find "$THAY" -type f -print0)
}

dat_thay_the() {
  local muc f goc p con truoc="" dau=""
  for muc in "${THAY_DS[@]}"; do
    f="${muc%%|*}"; con="${muc#*|}"; goc="${con%%|*}"; p="${con#*|}"
    rm -f "$T$p"
    if [ "$f" != "$truoc" ]; then
      cp "$f" "$T$p"
      chown --reference="$goc" "$T$p"
      chmod --reference="$goc" "$T$p"
      touch --reference="$goc" "$T$p"
      cmp -s "$f" "$T$p" || dung "chep ban thay the khong khop: $p"
      truoc="$f"; dau="$T$p"
    else
      ln "$dau" "$T$p"
    fi
  done
}

chep_tep() {
  local d
  kiem_dich
  doc_thay_the
  dong_bo goc "${LOAI_TRU[@]}" \
    --exclude='/proc/*' --exclude='/sys/*' --exclude='/dev/*' --exclude='/run/*' --exclude='/tmp/*' \
    --exclude='/boot/*' --exclude='/mnt/backup/*' --exclude="$T" --exclude='/swap.img' --exclude='/lost+found' \
    / "$T/"
  dong_bo boot --exclude='/lost+found' /boot/ "$T/boot/"
  dong_bo backup --exclude='/lost+found' /mnt/backup/ "$T/mnt/backup/"
  for d in proc sys dev run tmp; do mkdir -p "$T/$d"; done
  chmod 1777 "$T/tmp"
  dat_thay_the
}

trong_o_moi() {
  chroot "$T" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LANG=C.UTF-8 \
    GRUB_DISABLE_OS_PROBER=true LVM_SUPPRESS_FD_WARNINGS=1 "$@"
}

cau_hinh() {
  local sz boot_moi backup_moi boot_cu backup_cu f k ver cfg
  kiem_dich
  echo "-- tep hoan doi"
  sz="$(stat -c %s /swap.img)"
  if [ ! -f "$T/swap.img" ] || [ "$(stat -c %s "$T/swap.img")" != "$sz" ]; then
    rm -f "$T/swap.img"
    fallocate -l "$sz" "$T/swap.img"
    chmod 600 "$T/swap.img"
    mkswap "$T/swap.img" >/dev/null
  fi

  echo "-- fstab"
  boot_moi="$(blkid -s UUID -o value "${MOI}-part2")"
  backup_moi="$(blkid -s UUID -o value "/dev/$VG/backup")"
  boot_cu="$(findmnt -no UUID /boot)"
  backup_cu="$(findmnt -no UUID /mnt/backup)"
  [ -n "$boot_moi" ] && [ -n "$backup_moi" ] && [ -n "$boot_cu" ] && [ -n "$backup_cu" ] || dung "khong doc duoc UUID"
  awk -v r="$ROOT_MOI" -v b="/dev/disk/by-uuid/$boot_moi" -v k="UUID=$backup_moi" '
    /^[[:space:]]*#/ || NF < 2 { print; next }
    $2 == "/" { $1 = r }
    $2 == "/boot" { $1 = b }
    $2 == "/mnt/backup" { $1 = k }
    { print }' /etc/fstab > "$T/etc/fstab"
  grep -v '^[[:space:]]*#' "$T/etc/fstab" > "$L/fstab-moi.txt"
  cat "$L/fstab-moi.txt"
  if grep -qE "dm-uuid-LVM|$boot_cu|$backup_cu" "$L/fstab-moi.txt"; then dung "fstab moi con tro ve o cu"; fi
  [ "$(awk -v r="$ROOT_MOI" -v b="/dev/disk/by-uuid/$boot_moi" -v k="UUID=$backup_moi" \
      '($1==r && $2=="/") || ($1==b && $2=="/boot") || ($1==k && $2=="/mnt/backup")' "$L/fstab-moi.txt" | wc -l)" = 3 ] \
    || dung "fstab moi thieu mot trong ba dong /, /boot, /mnt/backup"

  f="$T/etc/udev/rules.d/ubuntu--vg-ubuntu--lv.rules"
  if [ -f "$f" ]; then sed -i 's/ubuntu--vg-ubuntu--lv/studytask--vg-ubuntu--lv/g' "$f"; fi

  echo "-- cai bo khoi dong len o moi"
  mount --rbind /dev "$T/dev"; mount --make-rslave "$T/dev"
  mount -t proc proc "$T/proc"
  mount --rbind /sys "$T/sys"; mount --make-rslave "$T/sys"
  mount --bind /run "$T/run"; mount --make-slave "$T/run"
  echo "grub-pc grub-pc/install_devices multiselect $MOI" | trong_o_moi debconf-set-selections
  trong_o_moi grub-install --target=i386-pc "$MOI"
  for k in "$T"/boot/vmlinuz-*; do
    ver="${k##*/vmlinuz-}"
    [ -d "$T/usr/lib/modules/$ver" ] || dung "thieu module cua nhan $ver"
    echo "-- tao initramfs $ver (vai phut)"
    trong_o_moi dracut --force --no-hostonly --no-hostonly-cmdline "/boot/initrd.img-$ver" "$ver"
    trong_o_moi lsinitrd -m "/boot/initrd.img-$ver" > "$L/initramfs-$ver.txt"
    grep -qE '(^|[[:space:]])lvm([[:space:]]|$)' "$L/initramfs-$ver.txt" || dung "initramfs $ver thieu ho tro LVM"
  done
  trong_o_moi update-grub

  echo "-- kiem tra cau hinh khoi dong"
  cfg="$T/boot/grub/grub.cfg"
  trong_o_moi grub-script-check /boot/grub/grub.cfg || dung "grub.cfg sai cu phap"
  grep -q "root=$ROOT_MOI" "$cfg" || dung "grub.cfg khong tro toi $ROOT_MOI"
  grep -q "$boot_moi" "$cfg" || dung "grub.cfg khong co UUID /boot moi"
  if grep -qE "ubuntu--vg|$boot_cu" "$cfg"; then dung "grub.cfg con tro ve o cu"; fi
  [ "$(head -c 440 "$MOI_DEV" | tr -d '\0' | wc -c)" -gt 0 ] || dung "o moi chua co ma khoi dong"
  grep -A3 '^Name: grub-pc/install_devices$' "$T/var/cache/debconf/config.dat" > "$L/grub-thiet-bi.txt" || true
  grep -qF "$MOI" "$L/grub-thiet-bi.txt" || dung "chua ghi duoc thiet bi cai GRUB moi"
  thao_chroot
  echo "cau hinh khoi dong: DAT"
}

pha_kiem() {
  nhan_o; bo_cuc
  echo "O cu (nguon, chi doc): $CU_DEV | $(lsblk -dno MODEL "$CU_DEV")"
  echo "O moi (dich)         : $MOI_DEV | $(lsblk -dno MODEL "$MOI_DEV")"
  local i
  for i in 1 2 3; do echo "  phan vung $i se tao: sector ${BD[$i]} - ${KT[$i]}"; done
  lsblk -o NAME,MODEL,SIZE,FSTYPE,MOUNTPOINTS "$MOI_DEV"
  if thu_o_dat; then echo "Bai thu o moi: DAT"; else echo "Bai thu o moi: CHUA co ket luan DAT"; fi
  if [ "$(id -u)" = 0 ]; then
    lvs --units g -o vg_name,lv_name,lv_size
  else
    echo "(khong co sudo: bo qua phan LVM)"
  fi
  echo "KIEM TRA NHAN DIEN: DAT (chua ghi gi)."
}

pha_tao() {
  local ans sz_goc sz_bk i pv
  can_root; nhan_o; bo_cuc
  thu_o_dat || dung "chua co ket luan DAT cua bai thu o moi"
  if pgrep -x badblocks >/dev/null; then dung "dang chay badblocks"; fi
  khong_gan
  [ "$(lvs --noheadings -o lv_name "$VG_CU" | tr -d ' ' | sort | tr '\n' ' ')" = "backup ubuntu-lv " ] \
    || dung "$VG_CU khong dung hai o logic ubuntu-lv, backup"
  sz_goc="$(lvs --noheadings --nosuffix --units b -o lv_size "$VG_CU/ubuntu-lv" | tr -d ' ')"
  sz_bk="$(lvs --noheadings --nosuffix --units b -o lv_size "$VG_CU/backup" | tr -d ' ')"
  if vgs "$VG" >/dev/null 2>&1; then vg_tren_o_moi; fi
  echo "Se XOA SACH va chia lai: $MOI_DEV ($(lsblk -dno MODEL "$MOI_DEV"))"
  lsblk -o NAME,MODEL,SIZE,FSTYPE "$MOI_DEV"
  echo "O cu $CU_DEV khong bi dung toi."
  read -r -p "Go dung chu XOA roi Enter de tiep tuc: " ans < /dev/tty
  [ "$ans" = XOA ] || dung "khong xac nhan, chua ghi gi"
  mo_nhat_ky
  if vgs "$VG" >/dev/null 2>&1; then vgremove -y -f "$VG"; fi
  if pvs "${MOI_DEV}3" >/dev/null 2>&1; then pvremove -y -ff "${MOI_DEV}3"; fi
  sgdisk --zap-all "$MOI"
  sgdisk -n "1:${BD[1]}:${KT[1]}" -t 1:ef02 -n "2:${BD[2]}:${KT[2]}" -t 2:8300 \
         -n "3:${BD[3]}:${KT[3]}" -t 3:8300 "$MOI"
  if grep -q pmbr_boot <<<"$(parted -ms "$CU_DEV" print)"; then parted -s "$MOI" disk_set pmbr_boot on; fi
  partprobe "$MOI_DEV"; udevadm settle
  for i in 1 2 3; do
    [ -b "${MOI}-part$i" ] || dung "khong thay phan vung $i cua o moi"
    [ "$(cat "/sys/class/block/${MOI_B}$i/start")" = "${BD[$i]}" ] \
      && [ "$(cat "/sys/class/block/${MOI_B}$i/size")" = "${SL[$i]}" ] || dung "phan vung $i khong khop o cu"
    wipefs -a "${MOI}-part$i" >/dev/null
  done
  mkfs.ext4 -q -F "${MOI}-part2"
  pvcreate -y "${MOI_DEV}3"
  vgcreate "$VG" "${MOI_DEV}3"
  lvcreate -y -L "${sz_goc}b" -n ubuntu-lv "$VG"
  lvcreate -y -L "${sz_bk}b" -n backup "$VG"
  udevadm settle
  vg_tren_o_moi
  mkfs.ext4 -q -F "/dev/$VG/ubuntu-lv"
  mkfs.ext4 -q -F "/dev/$VG/backup"
  lsblk -o NAME,SIZE,FSTYPE "$MOI_DEV"
  echo "TAO XONG. Buoc tiep: sudo bash $0 chep"
}

pha_chep() {
  can_root; nhan_o; bo_cuc; vg_tren_o_moi; khong_cai_goi
  mo_nhat_ky
  gan_dich
  chep_tep
  cau_hinh
  df -h "$T" "$T/boot" "$T/mnt/backup"
  thao
  sync
  echo "CHEP XONG. Web van chay tren o cu. Buoc tiep: sudo bash $0 thu"
}

anh_png() {
  python3 - "$1" <<'PY'
import struct, sys, zlib
p = sys.argv[1]
with open(p, 'rb') as f:
    assert f.readline().strip() == b'P6'
    line = f.readline()
    while line.startswith(b'#'):
        line = f.readline()
    w, h = map(int, line.split())
    f.readline()
    data = f.read(w * h * 3)
raw = b''.join(b'\x00' + data[y * w * 3:(y + 1) * w * 3] for y in range(h))
def chunk(t, d):
    return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))
open(p[:-4] + '.png', 'wb').write(png)
PY
}

pha_thu() {
  local rc=0 s
  can_root; nhan_o; vg_tren_o_moi; khong_gan
  command -v qemu-system-x86_64 >/dev/null \
    || dung "chua co may ao. Cai: sudo apt-get install --no-install-recommends qemu-system-x86 seabios"
  [ -c /dev/kvm ] || dung "khong co /dev/kvm"
  mo_nhat_ky
  vgchange -an "$VG"
  echo "Khoi dong thu o moi trong may ao (khong mang, moi ghi deu bo di). Khoang 5 phut."
  { sleep 60; echo "screendump $L/man-hinh-060s.ppm"
    sleep 120; echo "screendump $L/man-hinh-180s.ppm"
    sleep 120; echo "screendump $L/man-hinh-300s.ppm"
    sleep 5; echo quit; } \
  | timeout 420 qemu-system-x86_64 -machine q35,accel=kvm -cpu host -smp 2 -m 2048 \
      -nic none -display none -vga std -serial none -monitor stdio \
      -drive "file=$MOI,if=none,id=d0,format=raw,snapshot=on" -device ide-hd,drive=d0,bus=ide.0 \
      > "$L/qemu.txt" 2>&1 || rc=$?
  echo "may ao ket thuc, ma $rc"
  for s in 060 180 300; do
    [ -s "$L/man-hinh-${s}s.ppm" ] || { tail -20 "$L/qemu.txt"; dung "khong chup duoc man hinh luc ${s}s"; }
    anh_png "$L/man-hinh-${s}s.ppm"
    rm -f "$L/man-hinh-${s}s.ppm"
  done
  echo "Da chup 3 anh trong $L. Gui lai de xem: anh cuoi phai co dong 'studytask login:'."
}

pha_chot() {
  local ans khac d moc db
  can_root; nhan_o; bo_cuc; vg_tren_o_moi; khong_cai_goi; khong_gan
  if ! ls "$LOGS"/chuyen-o-thu-*/man-hinh-300s.png >/dev/null 2>&1 && [ "${BO_QUA_THU:-0}" != 1 ]; then
    dung "chua chay thu trong may ao (sudo bash $0 thu)"
  fi
  echo "Se DUNG WEB, chep lan cuoi sang $MOI_DEV. Chi tiep tuc khi nguoi doi o dang o canh may."
  read -r -p "Go dung chu CHUYEN roi Enter de tiep tuc: " ans < /dev/tty
  [ "$ans" = CHUYEN ] || dung "khong xac nhan, chua thay doi gi"
  mo_nhat_ky
  moc="$(date '+%F %T')"
  DA_DUNG_DV=1
  systemctl stop $DV_DUNG
  echo "-- sao luu lan cuoi"
  systemctl start studytask-backup.service
  [ "$(systemctl show -p Result --value studytask-backup.service)" = success ] || dung "sao luu that bai"
  tail -1 /mnt/backup/studytask/backup.log
  gan_dich
  chep_tep
  cau_hinh

  echo "-- doi chieu du lieu (doc lai tu dia)"
  sync; echo 3 > /proc/sys/vm/drop_caches
  : > "$L/doi-chieu.txt"
  for d in var/lib/studytask var/www home mnt/backup; do
    rsync -aHAXx --numeric-ids --delete --checksum --dry-run --itemize-changes \
      --exclude='/studytask/health-logs' --exclude='/lost+found' "/$d/" "$T/$d/" \
      | sed "s|^|$d |" >> "$L/doi-chieu.txt"
  done
  khac="$(awk '$2 ~ /^[<>c*]/' "$L/doi-chieu.txt")"
  [ -z "$khac" ] || { echo "$khac" | head -20; dung "du lieu hai o khac nhau"; }
  echo "du lieu khop: /var/lib/studytask, /var/www, /home, /mnt/backup"
  # Kiem tra tren ban chep tam, de khong tao tep thuoc root trong thu muc du lieu cua o moi.
  mkdir "$L/csdl-tam"
  cp -a "$T"/var/lib/studytask/studytask.db* "$L/csdl-tam/"
  db="$(python3 -c 'import sqlite3,sys; print(sqlite3.connect(sys.argv[1]).execute("pragma integrity_check").fetchone()[0])' "$L/csdl-tam/studytask.db")"
  rm -rf "$L/csdl-tam"
  echo "CSDL tren o moi: $db"
  [ "$db" = ok ] || dung "CSDL tren o moi khong dat"
  echo "-- loi dia trong luc chep"
  journalctl _TRANSPORT=kernel --since "$moc" --no-pager | grep -E "I/O error|Medium Error" || echo "khong co"
  thao
  sync
  go_gan_sot
  vgchange -an "$VG" || echo "CANH BAO: nhom o moi chua tat duoc; du lieu da ghi xong, tat may se dong no."
  DA_DUNG_DV=0
  echo
  echo "KET LUAN: DAT. Web dang dung. Lam ngay:"
  echo "  1) sudo poweroff"
  echo "  2) Tai may: rut o cu, cam o moi vao dung cong SATA cua o cu, bat may."
  echo "Neu hoan: sudo systemctl start $DV_DUNG"
}

PHA="${1:-}"
case "$PHA" in
  kiem|tao|chep|thu|chot) ;;
  *) echo "Dung: bash $0 kiem|tao|chep|thu|chot"; exit 2 ;;
esac
trap 'echo "LOI o dong $LINENO: $BASH_COMMAND" >&2' ERR
if [ "$PHA" != kiem ]; then
  can_root
  # Chay trong khong gian gan rieng: moi diem gan cua script khong hien ra voi dich vu khac
  # va tu bien mat khi script ket thuc.
  if [ -z "${CHUYEN_O_RIENG:-}" ]; then
    export CHUYEN_O_RIENG=1
    exec unshare --mount --propagation private -- bash "$0" "$@"
  fi
  exec 9>/run/chuyen-o.lock
  flock -n 9 || dung "dang co mot lan chay khac"
  trap ket_thuc EXIT
  go_gan_sot
fi
"pha_$PHA"
