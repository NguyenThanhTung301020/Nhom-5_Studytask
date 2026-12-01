# Kế hoạch và biên bản thay ổ cứng máy chủ StudyTask

- Lập ngày 30/11/2026. Người phụ trách: Trương Thanh Vui. Soạn cùng Claude Code (AI, model Claude Sonnet 5.5).
- Trạng thái (01/12, 01:20 UTC): **đã chuyển xong và nghiệm thu đạt**: máy chủ chạy trên ổ Seagate từ 30/11 09:21:36, ổ cũ đã tháo; Trương Thanh Vui báo web chạy tốt; tự kiểm tra dài sau khi chuyển xong không lỗi, số liệu đọc lại ngày 01/12 không có chỉ số lỗi tăng (mục 6). Còn các việc ở mục 7, trong đó theo dõi chỉ số 193. Sự đồng ý của nhóm chưa được ghi ở đây.
- Đổi cách chuyển (30/11): máy chủ đã dời chỗ, không có màn hình, bàn phím, USB; chỉ điều khiển qua SSH. Trương Thanh Vui đồng ý chuyển sang cách chép qua SSH.
- Lý do: ổ hiện tại xấu thêm ([báo cáo 01](01-bao-cao-suc-khoe-may-chu.md) mục 8.4f: sector chờ 0 → 2, sector đã thay 2 → 3, chỉ số 187 1.651 → 1.657).
- Ổ thay thế: ổ ngoài sẵn có của nhóm (hiện chia hai phân vùng F và G trên máy cá nhân), không phải mua mới.

## 1. Kết quả kiểm tra (30/11, chỉ đọc)

| Hạng mục | Ổ đang dùng | Ổ dự kiến thay |
|---|---|---|
| Model | WDC WD5000BPVT (2,5") | Seagate ST500LT012-1DG142 (2,5", 5.400 vòng/phút) |
| Dung lượng | 500.107.862.016 byte | 500.107.862.016 byte (đọc qua USB): **bằng nhau** |
| Sector logic | 512 byte | 512 byte |
| Giờ chạy / số lần bật | 5.264 giờ / 4.356 | 1.302 giờ / 1.730 |
| 05 sector đã thay | 3 | 0 |
| BB (187) lỗi không sửa được | 1.657 | 0 |
| C5 sector chờ / C6 / C7 lỗi truyền (CRC) | 2 / 0 / 0 | **0 / 0 / 7** |
| C4 số lần thay sector | 3 | 0 |
| BC (188) lệnh quá thời gian | tăng theo thời gian | Giá trị thô `0099009C00AF` (ba bộ đếm 153 / 156 / 175), **khác 0** |
| BF va đập / C1 số lần hạ đầu đọc | 3.692 / 382.447 | 140 / 30.915 |
| Nhiệt độ cao nhất từng ghi | | 52 °C (hiện 33 °C) |
| Đánh giá của công cụ | `PASSED` | CrystalDiskInfo: "Good" |

Nguồn số liệu ổ mới: hai ảnh chụp CrystalDiskInfo do Trương Thanh Vui cung cấp và `Get-StorageReliabilityCounter` (lỗi đọc: 0).

**Nhận xét:** ổ mới là ứng viên tốt (ít giờ chạy, không có sector thay thế, sector chờ hay lỗi không sửa được). **Chưa đủ để kết luận đạt:** nhãn "Good"/`PASSED` không bảo đảm (ổ cũ cũng đang `PASSED`), chưa quét bề mặt, và hai bộ đếm khác 0 là 188 (lệnh quá thời gian) và C7 = 7 (lỗi truyền dữ liệu). Hai loại này thường liên quan đến cáp, hộp USB hoặc nguồn cấp hơn là bề mặt đĩa, nhưng chưa xác minh; cần theo dõi khi gắn SATA. Đây là ổ đã qua sử dụng.

**Cập nhật 30/11:** đã quét bề mặt và tự kiểm tra dài qua cổng SATA của máy chủ, **đạt**; 188 và C7 không tăng trong lúc thử (mục 5). Bài thử một lần không bảo đảm ổ bền, vẫn cần đọc SMART định kỳ.

### Máy chủ

| Hạng mục | Kết quả |
|---|---|
| Bo mạch | Gigabyte H310M DS2 2.0, máy để bàn; BIOS kiểu cũ (không UEFI) |
| Cổng SATA | 4 cổng theo hệ thống, mới dùng 1: **gắn được ổ thứ hai** |
| Hệ điều hành | Ubuntu 26.04.1 LTS |
| Phân vùng | GPT: phân vùng khởi động BIOS 1 MB, `/boot` 2 GB, LVM (`/` 300 GB, `backup` 100 GB) |
| Dữ liệu thật | `/` 9,9 GB (gồm swap 4 GB), `/boot` 183 MB, `backup` 1,9 GB: **khoảng 12 GB** |

### Dữ liệu đang có trên ổ mới (sẽ bị xóa hết)

| Phân vùng | Đã dùng | Ghi chú |
|---|---|---|
| F | 32,6 GB, trong đó 10 GB trong thùng rác | Tệp cá nhân/công việc, không thuộc đề tài: **chủ ổ phải xác nhận** |
| (không có ký tự) | phân vùng 600 MB, loại `0x27` (thường là phân vùng cứu hộ) | Hỏi chủ ổ có cần không |
| G | khoảng 5,4 GB | **Các bản sao lưu ngoài của đề tài** (11/11, 17/11, 26/11, 30/11) |

## 2. Cách chuyển: chép qua SSH sang ổ mới

| Cách | Ưu | Nhược | Chọn |
|---|---|---|---|
| **Chép tệp sang ổ mới khi đang chạy** (`chuyen-o.sh`) | Chỉ cần SSH; chỉ đọc tệp đang dùng (khoảng 12 GB); không đổi phân vùng và bộ khởi động của ổ cũ nên quay lại được; thử khởi động trước trong máy ảo | Phải sửa `fstab`, GRUB, initramfs của bản sao (script làm); nhóm ổ LVM đổi tên thành `studytask-vg`; script mới thử bằng lệnh giả | **Chọn** |
| Clonezilla ổ sang ổ | Giữ nguyên UUID, tên nhóm ổ | Cần USB khởi động, màn hình, bàn phím: hiện không có | Không dùng được |
| Cài Ubuntu mới rồi khôi phục từ bản sao lưu | Không mang theo tệp hỏng | Cũng cần ngồi tại máy; phải dựng lại tunnel, `ufw`, SSH, sao lưu... | Không |
| `pvmove` khi đang chạy | Không phải chép tệp | Phải đọc cả 400 GB đã cấp cho LVM, kể cả vùng lỗi; làm thay đổi ổ cũ nên mất đường quay lại | Không |

## 3. Các bước

Thời gian đề xuất đặt sao cho vẫn kịp việc 3, 4 (hạn 02/12) và mốc T+30 (khoảng 04/12).

### Bước 0: trước khi đụng tới ổ (30/11)

- [ ] Nhóm đồng ý thay ổ; chủ ổ đồng ý xóa toàn bộ ổ ngoài.
- [x] Xem C5, C6, C7 trong CrystalDiskInfo (30/11): C5 = 0, C6 = 0, C7 = 7. Đạt điều kiện đi tiếp (C5, C6 bằng 0).
- [x] Dữ liệu trên ổ ngoài đã được chép đi và bản sao lưu đã tải đầy đủ lên Google Drive (Trương Thanh Vui báo ngày 30/11; chưa kiểm tra trong phiên làm việc). Ổ được phép xóa.
- [ ] Ghi link, ngày và SHA256 của bản mới trên Drive vào [tài liệu 15](15-ban-sao-luu-ngoai-google-drive.md) (việc 7); bản có mật khẩu email và dữ liệu tài khoản nên phải nén có mật khẩu và để quyền Hạn chế.
- [x] 1 cáp SATA, 1 đầu cấp nguồn SATA cho ổ thứ hai (đã lắp ở bước 1).
- [x] Lúc đổi ổ (bước 2, mục 7) phải có người ở cạnh máy để rút, cắm ổ và bấm nguồn; không cần màn hình.

### Bước 1: lắp và thử ổ mới trên máy chủ (bắt đầu 30/11; máy chủ chỉ dừng khoảng 10 phút để lắp)

Trước khi tắt máy, chạy [truoc-khi-tat-may.sh](../../scripts/van-hanh/truoc-khi-tat-may.sh) (`sudo`): sao lưu mới, đọc lại `/boot` từ đĩa, kiểm tra `grub.cfg`; chỉ tắt máy khi báo ĐẠT. Các lệnh ở mục 3 và 4 dưới đây được gộp trong [thu-o-moi.sh](../../scripts/van-hanh/thu-o-moi.sh): `bash thu-o-moi.sh --kiem` chỉ nhận diện ổ, `sudo bash thu-o-moi.sh` thử và ghi kết luận vào `~/health-logs/o-moi-*/`.

1. Tháo ổ khỏi hộp USB. Nếu ổ không có cổng SATA tiêu chuẩn thì thử qua USB, và dừng để tính lại.
2. Tắt máy chủ, rút điện, gắn ổ mới vào cổng SATA trống, **giữ ổ cũ ở cổng cũ**, cố định ổ chắc chắn. Bật máy, kiểm tra vẫn khởi động từ ổ cũ.
3. Tìm đúng ổ theo model và số sê-ri; **mọi lệnh dùng đường dẫn `by-id`, không dùng `sda`/`sdb`** vì tên có thể đổi:

```bash
ls -l /dev/disk/by-id/ | grep ST500LT012
D=/dev/disk/by-id/ata-ST500LT012-1DG142_<số sê-ri>
lsblk -o NAME,MODEL,SIZE,MOUNTPOINTS "$D"     # phải đúng ổ Seagate, không có phân vùng nào đang gắn
sudo blockdev --getsize64 "$D"                # phải >= 500107862016
sudo smartctl -H -A "$D"                      # ghi lại làm mốc trước khi thử
```

4. Ghi và đọc toàn bộ bề mặt, rồi tự kiểm tra dài. **Lệnh `badblocks -w` xóa sạch ổ được chỉ định**, chỉ chạy sau khi bước 0 xong. Ước chừng tổng 5–6 giờ, chạy trong `tmux` để không mất khi đứt SSH:

```bash
tmux new -s thu-o
sudo badblocks -wsv -b 4096 -t 0x00 -o ~/badblocks-o-moi.txt "$D"
sudo smartctl -t long "$D"                    # đợi theo thời gian lệnh báo
sudo smartctl -l selftest -l error -A "$D"
```

**Đạt khi tất cả đúng:** `badblocks` báo 0 khối lỗi; tự kiểm tra `Completed without error`; 5, 187, 197, 198 đều bằng 0; 188 và 199 (C7, hiện 7) không tăng so với mốc ở bước 3. Nếu 199 tăng: đổi cáp SATA rồi thử lại. Một điều kiện không đạt thì **không chuyển**, giữ nguyên ổ cũ và báo nhóm.

### Bước 2: chuyển hệ thống qua SSH

Dùng [chuyen-o.sh](../../scripts/van-hanh/chuyen-o.sh), chép lên máy chủ thành `~/chuyen-o.sh`. Chạy trong `tmux` (`tmux new -A -s chuyen-o`). Chỉ bắt đầu khi bước 1 có `KET LUAN: DAT`; báo nhóm trước khi chạy mục 6.

| # | Lệnh trên máy chủ | Làm gì | Web | Đi tiếp khi |
|---|---|---|---|---|
| 1 | `bash ~/chuyen-o.sh kiem` | Nhận diện hai ổ, không ghi gì | Chạy | `KIEM TRA NHAN DIEN: DAT` và bài thử ổ `DAT` |
| 2 | `sudo bash ~/chuyen-o.sh tao` | **Xóa sạch ổ mới**, chia phân vùng như ổ cũ, tạo `studytask-vg` (phải gõ `XOA`) | Chạy | `TAO XONG` |
| 3 | `sudo bash ~/chuyen-o.sh chep` | `rsync` hệ thống; sửa `fstab`; cài GRUB, tạo initramfs cho ổ mới. Chạy lại được | Chạy | `CHEP XONG` |
| 4 | `sudo apt-get update`, rồi `sudo apt-get install --no-install-recommends qemu-system-x86 seabios` | Cài máy ảo | Chạy | Cài xong |
| 5 | `sudo bash ~/chuyen-o.sh thu` | Khởi động ổ mới trong máy ảo khoảng 5 phút (không mạng, không ghi xuống ổ), chụp 3 ảnh | Chạy | Ảnh cuối có `studytask login:` |
| 6 | `sudo dpkg --verify > ~/dpkg-truoc.txt`, rồi `sudo bash ~/chuyen-o.sh chot` | Dừng API, sao lưu, chép lần cuối, đối chiếu dữ liệu và CSDL (phải gõ `CHUYEN`) | **Dừng** | `KET LUAN: DAT` |
| 7 | `sudo poweroff` | Tại máy: **rút ổ cũ**, cắm ổ mới vào cổng SATA của ổ cũ, bấm nguồn | Dừng | SSH được trong khoảng 5 phút |

- Mục nào báo `DUNG`, `LOI` hay `THAT BAI` thì dừng, gửi kết quả để xem lại; không chạy mục sau.
- Mục 2–5 không dừng web. Nếu mục 6 thất bại, script tự bật lại dịch vụ trên ổ cũ. Nếu mục 6 đạt mà hoãn đổi ổ, bật lại dịch vụ bằng lệnh script in ra.
- Máy ảo không kiểm tra được BIOS của bo mạch, nên mục 7 vẫn có thể không khởi động.
- Nhật ký mỗi lần chạy nằm ở `~/health-logs/chuyen-o-*/` (có số sê-ri ổ, không đưa nguyên vào repo).
- Tệp không đọc được trên ổ cũ: đặt bản tốt, **đã đối chiếu checksum**, vào `~/chuyen-o-thay-the/` theo đúng đường dẫn gốc; script không đọc tệp gốc mà chép bản này sang ổ mới. Không bấm `Ctrl+C` khi lệnh đứng lâu, đợi script tự báo.

### Bước 3: nghiệm thu (ngay sau khi chuyển)

| # | Kiểm tra | Đạt khi |
|---|---|---|
| 1 | `lsblk -o NAME,MODEL,SIZE,MOUNTPOINTS` | Hệ thống chạy trên ST500LT012, nhóm `studytask-vg`; đủ `/`, `/boot`, `/mnt/backup` |
| 2 | `systemctl --failed` | Không có dịch vụ lỗi mới |
| 3 | `sudo dpkg --verify` so với `~/dpkg-truoc.txt` | Không thêm dòng mới, trừ tệp script đã sửa |
| 4 | `systemctl is-active studytask-api nginx cloudflared` | Cả ba `active` |
| 5 | `bash ~/kiem-chung-master.sh` | ĐẠT |
| 6 | `sudo systemctl start studytask-backup.service`, rồi `bash ~/setup/studytask-restore-test.sh` | THÀNH CÔNG |
| 7 | Web từ mạng ngoài; đăng nhập; mở một cuốn sách; tải một tệp đã nộp | Chạy đúng |
| 8 | `sudo ufw status numbered` | 3 quy tắc như trước |
| 9 | `bash ~/health-check.sh "-7 days" --save` và `sudo smartctl -H -A /dev/sda` | Không lỗi đọc; ghi làm **mốc SMART mới** |
| 10 | `sudo debconf-show grub-pc` | `install_devices` ghi ổ ST500LT012 (script đã đặt) |
| 11 | `sudo kdump-config show` | Ghi lại trạng thái; không sẵn sàng thì ghi nhận để xử lý sau |

Cấu hình phụ thuộc ổ cũ (kiểm tra 30/11): `fstab`, tên nhóm ổ trong GRUB và initramfs, một quy tắc `udev` đặt tên, thiết bị cài GRUB. Script sửa cả bốn trên bản sao. LVM không dùng tệp danh sách thiết bị; `smartd` tự dò ổ (`DEVICESCAN`).

### Quay lại ổ cũ

Nếu sau khoảng 5 phút không SSH được, hoặc nghiệm thu không đạt: bấm nút nguồn một lần để tắt (không tắt được thì giữ nút), rút ổ mới, cắm ổ cũ vào cổng cũ, bật máy. API tự chạy lại. Quyết định **trong cùng buổi**: dữ liệu ghi vào ổ mới sau khi chuyển sẽ không có trên ổ cũ (nếu đã có người dùng thì sao lưu ổ mới trước).

### Bước 4: sau khi chuyển (02–04/12)

- [x] Ghi biên bản (ngày giờ, kết quả từng bước, SMART mới); cập nhật báo cáo 01 (mục 8.4f, 8.4g). Làm ngày 30/11.
- [ ] **Giữ ổ cũ nguyên trạng, dán nhãn, cất ít nhất đến hết đề tài**; không dùng làm nơi sao lưu. Hủy dữ liệu trên đó khi không còn cần.
- [ ] Chọn nơi sao lưu ngoài mới, vì ổ G không còn: máy cá nhân (ổ D, nén mã hóa) và Google Drive, theo lịch 2 tuần (quy ước 02, B3).
- [ ] Sửa việc cảnh báo `smartd` không gửi được (thiếu `/usr/bin/mail`) hoặc chọn cách cảnh báo khác.
- [ ] Đọc lại SMART sau 1 ngày và ở mốc T+30; ghi rõ ở T+30 là ổ đã thay, lần khởi động lại có kế hoạch.

## 4. Rủi ro

| Rủi ro | Giảm bằng |
|---|---|
| Ổ cũ hỏng hẳn trước khi chuyển | Bản sao lưu 29/11 đang ở ổ ngoài: chuyển sang máy cá nhân và kiểm tra xong rồi mới xóa ổ (bước 0); chuyển sớm |
| Tệp đang dùng nằm trên vùng đĩa lỗi | `rsync` dừng và nêu tên tệp; lấy lại từ bản sao lưu hoặc cài lại gói |
| Ghi nhầm ổ | Script chỉ ghi ổ `ST500LT012`, từ chối nếu hệ thống không chạy trên ổ `WDC WD5000BPVT` |
| Script lỗi trên ổ thật (lúc soạn mới thử bằng lệnh giả) | Dừng ngay khi lỗi; tới hết mục 5 web trên ổ cũ không bị dừng; chạy thử trong máy ảo trước khi đổi |
| Đổi ổ xong không SSH được, không có màn hình để xem lỗi | Cắm lại ổ cũ |
| Ổ mới (đã dùng) hỏng sớm | Bước thử đầy đủ; giữ ổ cũ; sao lưu ngoài đều; đọc SMART hằng tuần |
| Mất tệp cá nhân trên ổ ngoài | Chép và đối chiếu trước; chủ ổ xác nhận bằng lời trước khi xóa |

## 5. Nhật ký thực hiện

| Giờ (UTC; ngày 30/11 nếu không ghi) | Việc | Kết quả |
|---|---|---|
| 03:28 | `truoc-khi-tat-may.sh` (Trương Thanh Vui chạy) | **ĐẠT**: sao lưu mới `2026-11-30_032824`; đọc lại 323 tệp `/boot` không lỗi; `grub.cfg` hợp lệ; SMART ổ cũ không đổi so với 02:39 (5 = 3, 187 = 1.657, 197 = 2) ([kết quả](bang-chung/2026-11-30/thay-o/truoc-tat-may-0328.txt)) |
| 03:29–03:30 | Tắt máy, gắn ổ Seagate vào cổng SATA, bật lại | Tắt lúc 03:29:09, khởi động lại lúc 03:30:27; vẫn khởi động từ ổ cũ |
| 03:32 | Kiểm tra sau khi bật (Claude Code, chỉ đọc) | Hai ổ nhận đủ (WD cổng 1, 3 Gbps; Seagate cổng 2, 6 Gbps), cùng 976.773.168 sector; 3 dịch vụ `active`, web 200, không lỗi đĩa mới; CSDL `ok`; mã khớp `master` `f53949b`; `thu-o-moi.sh --kiem` đạt ([kết quả](bang-chung/2026-11-30/thay-o/sau-khi-lap-o.txt)) |
| 03:34–08:19 | Thử ổ mới (`sudo bash thu-o-moi.sh`, Trương Thanh Vui chạy trong `tmux`) | **ĐẠT** ([kết luận](bang-chung/2026-11-30/thay-o/o-moi-5-ket-luan.txt)): ghi và đọc toàn bộ bề mặt 03:34–06:42 0 khối lỗi; tự kiểm tra dài `Completed without error` (giờ chạy 1307); 5, 187, 197, 198 = 0; 188 và 199 không đổi; nhân hệ thống không báo lỗi đĩa ([SMART trước](bang-chung/2026-11-30/thay-o/o-moi-1-smart-truoc.txt), [sau](bang-chung/2026-11-30/thay-o/o-moi-4-smart-sau.txt)). Nhiệt độ cao nhất trong lần bật này 41 °C |
| 08:06 | Soạn `chuyen-o.sh` (Claude Code) | 98/98 phép thử đạt trên môi trường lệnh giả (bộ thử không lưu trong repo); trên máy chủ chỉ chạy `kiem` không `sudo`: nhận đúng hai ổ, chưa ghi gì |
| ~08:20 | `chuyen-o.sh tao` (Trương Thanh Vui chạy) | `TAO XONG`: ổ mới có 3 phân vùng, `studytask-vg` (300 GB + 100 GB) |
| 08:21–08:42 | `chuyen-o.sh chep`, hai lần | **Không đạt**, dừng đúng chỗ (lần 1 bị bấm `Ctrl+C` khi đang chờ đọc): `snapd_27710.snap` trên ổ cũ không đọc được (`Input/output error`). Thêm sector lỗi mới 6886936, 6888944 (lần đầu 08:25) cạnh 6860568, 6884936 (đã lỗi từ 26/11 18:43). Web vẫn chạy |
| 08:45 | Tìm hiểu và sửa script (Claude Code) | Tệp lỗi thuộc **snapd bản 27710 đã tắt** (đang dùng 28332), một tệp có hai liên kết cứng ở `snaps/` và `seed/snaps/`. Script thêm cách đặt bản tốt thay thế (`~/chuyen-o-thay-the/`); 113/113 phép thử lệnh giả đạt |
| 08:51 | Tải bản thay thế (Claude Code, Trương Thanh Vui đồng ý tải): `snap download snapd --revision=27710` từ Snap Store | 52.535.296 byte; SHA3-384 `Re6Gw4Hx3f66MeEkKfEw4fGHczvx-cQywHKjepaHKdgN-Z8G4RuPbsQSjNYp3c7m` **khớp** bản ghi do Canonical cấp đã có trên máy từ 26/08 và bản ghi tải kèm. Đã đặt vào `~/chuyen-o-thay-the/` |
| 08:52–08:56 | `chuyen-o.sh chep` lần 3 (Trương Thanh Vui chạy) | **`CHEP XONG`**: ba lần `rsync` không báo lỗi; nhân hệ thống không có lỗi đĩa mới; dùng bản thay thế cho cả hai đường dẫn; `fstab`, GRUB, initramfs (có `lvm`) của ổ mới đạt kiểm tra; `/` 10 GB, `/boot` 278 MB (initramfs bản đầy đủ lớn hơn), `backup` 1,9 GB. Web vẫn chạy trên ổ cũ. Cảnh báo `File descriptor 9 ... leaked on vgs` vô hại |
| 08:59 | `chuyen-o.sh thu` lần 1 | **Không đạt**: không tắt được `studytask-vg` (`filesystem in use`). Nguyên nhân (lỗi script): các dịch vụ có không gian gắn riêng giữ lại bản sao điểm gắn `/mnt/o-moi` từ lần chép (13 tiến trình) |
| 09:00–09:05 | Sửa script (Claude Code) | Mỗi mục có ghi chạy trong không gian gắn riêng (`unshare`); gỡ điểm gắn còn sót (`nsenter`); `chot` không báo thất bại chỉ vì chưa tắt được nhóm ổ. 122/122 phép thử lệnh giả đạt |
| 09:05–09:10 | `chuyen-o.sh thu` lần 2 (Trương Thanh Vui chạy) | **ĐẠT**: gỡ được điểm gắn sót ở 11 không gian; ổ mới **tự khởi động trong máy ảo khi không có ổ cũ**, tới `studytask login:` ở giây 60 và giữ nguyên tới giây 300 ([ảnh 60](bang-chung/2026-11-30/thay-o/may-ao-man-hinh-060s.png), [ảnh 300](bang-chung/2026-11-30/thay-o/may-ao-man-hinh-300s.png), [nhật ký chép](bang-chung/2026-11-30/thay-o/chep-nhat-ky-rut-gon.txt)). Sau đó không còn tiến trình giữ ổ mới, `studytask-vg` đã tắt, web 200. Ảnh không cho biết `/mnt/backup`, dịch vụ hay `snap` có chạy đúng: kiểm ở bước 3 |
| 09:12 | `sudo dpkg --verify` (Trương Thanh Vui chạy) | Không có dòng nào (mốc trước khi chuyển) |
| 09:14 | `chuyen-o.sh chot` (Trương Thanh Vui chạy) | API dừng; sao lưu `2026-11-30_091415` `OK` lúc 09:14:27; chép lần cuối. Nhật ký đọc được trên ổ mới dừng ở dòng `-- chep goc` vì chính nó đang được chép ([bản đọc được](bang-chung/2026-11-30/thay-o/chot-nhat-ky-tren-o-moi.txt)); **dòng kết luận cuối nằm trên ổ cũ, không có bản lưu ở đây**. Kiểm tra thay thế ở mục 6 |
| 09:14–09:21 | Tắt máy, tháo ổ WD, cắm lại ổ Seagate, bật (Trương Thanh Vui) | Không có giờ tắt chính xác |
| 09:21:36 | Khởi động từ ổ Seagate | Lần khởi động thật đầu tiên đạt; API chạy lại lúc 09:22:00. **Web ngừng khoảng 8 phút** (09:14–09:22 UTC, 16:14–16:22 giờ Việt Nam) |
| 09:32 | `sudo bash ~/nghiem-thu.sh` (Trương Thanh Vui chạy) | Các mục cần `sudo` đạt, xem mục 6 ([kết quả](bang-chung/2026-11-30/thay-o/nghiem-thu-sudo-0932.txt)) |
| ~09:55 | Thử trên web (Trương Thanh Vui) | Báo **"Web chạy tốt"** |
| 10:41–10:44 | Kiểm tra chuyên sâu lần hai (Trương Thanh Vui chạy từ PowerShell) | SMART, hệ tệp, sao lưu, tường lửa, `dpkg` đạt; bắt đầu tự kiểm tra dài lúc khoảng 10:41 (mục 6) |
| 12:22 | `smartd` đọc ổ theo chu kỳ | Tự kiểm tra dài **xong, không lỗi** ([nhật ký](bang-chung/2026-11-30/thay-o/ktra3-smartd-0112.txt)) |
| 01/12 00:52–01:20 | Đọc lại qua SSH, không dùng `sudo` (Claude Code) | Chỉ số lỗi không tăng; sao lưu đêm và kiểm tra sức khỏe đạt; 193 tăng nhanh (mục 6) |

## 6. Kết quả nghiệm thu (30/11, 09:25–09:32 UTC)

Claude Code đọc qua SSH các mục không cần `sudo`; các mục cần `sudo` do Trương Thanh Vui chạy lúc 09:32 ([kết quả](bang-chung/2026-11-30/thay-o/nghiem-thu-sudo-0932.txt)). Minh chứng khác: [trạng thái](bang-chung/2026-11-30/thay-o/sau-chuyen-trang-thai.txt), [đối chiếu mã](bang-chung/2026-11-30/thay-o/sau-chuyen-kiem-chung-master.txt), [thử khôi phục](bang-chung/2026-11-30/thay-o/sau-chuyen-thu-khoi-phuc.txt), [sức khỏe](bang-chung/2026-11-30/thay-o/sau-chuyen-health-check.txt).

| # (bước 3) | Mục | Kết quả |
|---|---|---|
| 1 | Ổ và điểm gắn | **Đạt**: một ổ ST500LT012 (`sda`, cổng `ata1`, 6 Gbps); `/`, `/boot`, `/mnt/backup` đúng; `studytask-vg`; swap 4 GB; `/` dùng 11 GB (4%) |
| 2 | Dịch vụ lỗi | **Đạt**: 0 đơn vị lỗi |
| 3 | `dpkg --verify` sau chuyển | **Đạt**: trước 0 dòng, sau 0 dòng |
| 4 | `studytask-api`, `nginx`, `cloudflared` | **Đạt**: cả ba `active`; `ssh`, `smartd`, `snapd`, hẹn giờ sao lưu và cập nhật cũng `active` |
| 5 | `kiem-chung-master.sh` | **Đạt**: chạy đúng mã `master` `f53949b` |
| 6 | Sao lưu và thử khôi phục | **Đạt**: bản `2026-11-30_093205` tạo trên ổ mới `OK` lúc 09:32:13; thử khôi phục bản này thành công (`integrity_check` ok, số bản ghi khớp, 262 PDF, 1.445 tệp tải lên) |
| 7 | Web | **Đạt**: trang chủ và API trả 200; Trương Thanh Vui được hỏi thử đăng nhập, mở sách, tải bài nộp và trả lời "Web chạy tốt" (không kèm ảnh). Nhật ký API 09:22–09:56 có đăng nhập, đọc, lưu dữ liệu và tải tệp đều 200, không mã 5xx ([số đếm](bang-chung/2026-11-30/thay-o/sau-chuyen-nhat-ky-web.txt)); số đếm không cho biết tệp nào được mở |
| 8 | Tường lửa | **Đạt**: `ufw` `active`, 3 quy tắc như trước (chặn `192.168.2.197` vào 22; 22 và 80 chỉ từ `192.168.2.0/24`) |
| 9 | Sức khỏe và SMART mới | **Đạt**: từ lúc khởi động không lỗi đĩa hay `ext4` (đếm lại lúc 09:32: 0); `PASSED`; mốc mới ở bảng dưới |
| 10 | Thiết bị cài GRUB | **Đạt**: ghi ổ ST500LT012 |
| 11 | `kdump` | `ready to kdump`. **Lưu ý:** tệp initrd của `kdump` tạo ngày 23/11 trên ổ cũ (còn chứa tệp LVM của nhóm ổ cũ); chưa kiểm chứng ghi được bản kết xuất. Chỉ liên quan khi nhân hệ thống sập |

**SMART mốc mới của ổ đang dùng** (09:32 UTC, tự đánh giá `PASSED`):

| Chỉ số (giá trị thô) | Lúc thử xong (08:19) | Sau khi chuyển (09:32) |
|---|---|---|
| 5 sector đã thay / 196 số lần thay | 0 / 0 | 0 / 0 |
| 187 lỗi không sửa được | 0 | 0 |
| 188 lệnh quá thời gian | 657140220079 | 657140220079 (không đổi) |
| 197 sector chờ / 198 | 0 / 0 | 0 / 0 |
| 199 lỗi truyền (CRC) | 7 | 7 (không đổi) |
| 193 số lần hạ đầu đọc | 30.922 | 30.980 |
| 9 giờ chạy / 194 nhiệt độ | 1.307 / 35 °C | 1.309 / 34 °C |

Dữ liệu so với bản sao lưu tạo trong bước chốt:

| Hạng mục | Kết quả |
|---|---|
| CSDL | `integrity_check` ok ở cả hai; `accounts` 1.031, `docs` 12.316, `chat` 6, `contact_email` 3: khớp |
| Kho sách | 262 PDF đang chạy khớp checksum bản sao lưu; 263/263 checksum trong bản sao lưu đúng |
| Tệp tải lên | 1.445 tệp, không tệp nào khác nội dung |
| `snap` | Đủ 6 bản đã cài, gồm snapd 27710 dùng bản tải lại |
| Nhật ký mức lỗi lần khởi động này | 7 dòng ACPI, SGX, `nouveau` của phần cứng/BIOS; lần khởi động trước cũng có loại này. `nginx` không ghi lỗi từ 09:21 |

Các mục cần `sudo` được gộp trong [nghiem-thu-sau-thay-o.sh](../../scripts/van-hanh/nghiem-thu-sau-thay-o.sh) (trên máy chủ: `~/nghiem-thu.sh`).

### Kiểm tra chuyên sâu lần hai (10:41–10:44 UTC)

| Mục | Kết quả | Minh chứng |
|---|---|---|
| SMART đầy đủ (`smartctl -x`) | `PASSED`; 5, 187, 196, 197, 198 bằng 0; 188 và 199 **không đổi** so mốc 09:32; 193 = 31.061 (+81); 32–36 °C; nhật ký lỗi ATA `No Errors Logged` | [đầy đủ](bang-chung/2026-11-30/thay-o/ktra2-smart-day-du-1041.txt) (đã che số sê-ri), [rút gọn](bang-chung/2026-11-30/thay-o/ktra2-smart-1041.txt) |
| Đường truyền SATA | Bộ đếm lỗi ICRC và `R_ERR` bằng 0 | như trên |
| Nhiệt độ suốt đời ổ | Từng ghi 21–53 °C, 3 lần vượt giới hạn; không rõ thời điểm | như trên |
| Hệ thống tệp `/` (`e2fsck -fn` trên bản chụp LVM) | Qua 5 lượt, **không báo lỗi**; 160.370 tệp. Bản chụp đã xóa | [kết quả](bang-chung/2026-11-30/thay-o/ktra2-e2fsck-1042.txt) |
| Sao lưu mới và thử khôi phục | `2026-11-30_104423` `OK`; khôi phục thử thành công | [kết quả](bang-chung/2026-11-30/thay-o/ktra2-nghiem-thu-sudo-1044.txt) |
| Tường lửa, `dpkg --verify`, `kdump`, lỗi đĩa | Như lần 09:32: 3 quy tắc, 0 dòng, `ready to kdump` (lưu ý ở mục 11 vẫn còn), 0 lỗi | như trên |
| Sức khỏe 1 ngày (`health-check.sh`) | 0 đơn vị lỗi, 0 mã 5xx, 0 `Traceback`, không lỗi OOM, I/O, hệ tệp ở lần chạy hiện tại; `integrity_check` ok | [kết quả](bang-chung/2026-11-30/thay-o/ktra2-health-check-1043.txt) |
| Tự kiểm tra dài | **Đạt**: còn 90% lúc 10:52, 20% lúc 11:52; 12:22:02 `smartd` ghi `previous self-test completed without error`. Bảng nhật ký tự kiểm tra (`smartctl -l selftest`, cần `sudo`) chưa đọc lại | [nhật ký smartd](bang-chung/2026-11-30/thay-o/ktra3-smartd-0112.txt) (đã che số sê-ri) |

### Đọc lại ngày 01/12 (00:52–01:20 UTC)

Claude Code đọc qua SSH, không dùng `sudo`. Số liệu SMART lấy từ tệp `smartd` tự ghi mỗi 30 phút, không phải lần chạy `smartctl` mới, nên không có dòng tự đánh giá `PASSED`.

| Mục | Kết quả | Minh chứng |
|---|---|---|
| 5, 187, 196, 197, 198 | Bằng 0 ở mọi lần ghi từ 30/11 03:30 đến 01/12 00:52 | [thuộc tính](bang-chung/2026-11-30/thay-o/ktra3-smart-thuoc-tinh-0112.txt) |
| 188, 199 | 657140220079 và 7, **không đổi** trong cùng khoảng | như trên |
| Nhiệt độ (194) | 34 °C lúc 00:52; cao nhất sau khi chuyển 42 °C (lúc tự kiểm tra dài, theo các lần ghi) | như trên |
| 193 số lần hạ đầu đọc | **31.675**: tăng 715 từ 30/11 09:22 (khoảng 46 lần/giờ); riêng 12 giờ từ 30/11 12:52 tăng 586 (khoảng 49 lần/giờ) | như trên |
| Sao lưu đêm 30/11 20:02 | `2026-11-30_200206` `OK`; đối chiếu 263/263 checksum khớp | [kết quả](bang-chung/2026-11-30/thay-o/ktra3-sao-luu-0112.txt) |
| Sức khỏe (`health-check.sh`, cửa sổ 1 ngày) | 3 dịch vụ `active`, 0 đơn vị lỗi, 0 mã 5xx, 0 `Traceback`, không lỗi OOM, I/O, hệ tệp; `integrity_check` ok; web 200 | [kết quả](bang-chung/2026-11-30/thay-o/ktra3-health-check-0112.txt) |
| Mã trên `master` | Từ `f53949b` đến `f2cd5ce`, ngoài `docs/` chỉ thêm 4 script trong `scripts/van-hanh/`: web không cần cập nhật | `git diff` |

**Về chỉ số 193:** tờ thông số dòng ổ này do nhà phân phối đăng ([Distrelec](https://media.distrelec.com/Web/Downloads/_t/ds/laptop-thin-ds1_eng_tds.pdf)) ghi trên 600.000 lần (lấy qua kết quả tìm kiếm, chưa đối chiếu tệp gốc của hãng). Nếu giữ khoảng 1.100–1.200 lần/ngày thì chạm 600.000 sau chừng 16–17 tháng. Đây là ước tính từ chưa đầy một ngày chạy; đo lại ở mốc T+30 rồi quyết định.

## 7. Việc còn lại

- Đọc lại SMART ở mốc T+30; theo dõi 188, 199 và 193.
- Chỉ số 193 tăng nhanh (mục 6): cân nhắc chỉnh chế độ tiết kiệm điện của ổ (APM, ví dụ `hdparm -B 254`). Cần `sudo` và nhóm đồng ý; chưa đổi gì, chưa kiểm chứng ổ này có làm theo.
- Tạo lại initrd của `kdump` cho đúng ổ mới và kiểm tra (hoặc xác nhận không cần).
- Báo nhóm; dán nhãn và cất ổ cũ.
- Sao lưu ngoài máy chủ: bản mới nhất **đã ghi trong repo và đã kiểm tra** là bản dữ liệu 17/11 trên Google Drive ([tài liệu 15](15-ban-sao-luu-ngoai-google-drive.md), không có PDF kho sách). Bản mới hơn Trương Thanh Vui cho biết đã tải lên, chưa ghi và chưa kiểm tra; các bản trên ổ G đã bị xóa ([biên bản 09](09-bien-ban-sao-luu-ra-o-ngoai-2026-11-11.md) mục 8; việc 7 tuần 9).
- `deploy/backup/setup-tools-and-backup.sh` còn ghi cứng `VG=ubuntu-vg`: sửa trước khi dùng lại trên máy này (nhóm ổ nay là `studytask-vg`).
- Dọn khi đã ổn định: `~/tai-snap`, `~/chuyen-o-thay-the`, gói máy ảo `qemu-system-x86`.
- 3 gói chờ cập nhật (trong đó 1 bản vá bảo mật), chưa cài trong đợt này.
