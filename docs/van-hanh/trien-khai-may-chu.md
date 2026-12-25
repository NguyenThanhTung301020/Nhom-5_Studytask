# Triển khai và đối chiếu máy chủ

Gộp từ 4 tài liệu; nội dung giữ nguyên, bản riêng lẻ xem trong lịch sử git.

## Mục lục

- [Biên bản đối chiếu máy chủ ngày 17/11/2026 (việc của tuần 7)](#12-doi-chieu-may-chu-2026-11-17)
- [Báo cáo cập nhật máy chủ theo phân công tuần 7](#13-bao-cao-cap-nhat-may-chu-tuan-7)
- [Biên bản việc 1 tuần 9: cập nhật máy chủ và xóa sách đã gỡ (30/11/2026)](#16-bien-ban-viec-1-tuan-9)
- [Biên bản triển khai `master` `5d1208c` lên máy chủ (03/12/2026)](#18-bien-ban-trien-khai-5d1208c-03-12)

---

<a id="12-doi-chieu-may-chu-2026-11-17"></a>

## Biên bản đối chiếu máy chủ ngày 17/11/2026 (việc của tuần 7)

Thuộc kế hoạch **tuần 7** (16/11 – 21/11/2026) nêu ở Phần 6 của [báo cáo tuần 6](../bao-cao-tuan/tuan-06.md): các việc 1, 3, 5, 14 của nhóm A/B, liên quan đến máy chủ.

- Mục đích: ghi lại hiện trạng thật của máy chủ để bổ sung minh chứng cho các việc của kế hoạch tuần 7 đã làm nhưng chưa được ghi (việc 1 triển khai lại từ `master`, việc 5 cập nhật gói hệ điều hành, việc 14 điều tra mã 403, việc 3 chép sao lưu ra ổ ngoài) và để xác định việc còn lại.
- Thời điểm đo: 17/11/2026 04:11 UTC (11:11 giờ Việt Nam). **Mục 2 phản ánh máy chủ lúc 04:11 UTC, trước lần triển khai cuối ngày 17/11**; mục 2b đo lại sau triển khai (09:17 UTC) và thay cho các kết luận "chưa có PR58" và "ảnh đại diện chưa có trên GitHub" của mục 2.
- Cách đo: Claude Code (AI) chạy các lệnh **chỉ đọc** qua SSH (`studytask@192.168.2.187`) theo yêu cầu và với địa chỉ do Trương Thanh Vui cung cấp. Không dùng `sudo`, không sửa tệp hay dịch vụ nào. Hash so với `master` bằng `git show <commit>:<tệp> | sha256sum`.
- **Cần Trương Thanh Vui xác nhận:** ai đã triển khai, bằng cách nào, vào lúc nào (mục 2). Biên bản chỉ ghi những gì đọc được từ máy chủ, không suy đoán thao tác.

### 1. Dịch vụ

| Mục | Kết quả |
|---|---|
| `studytask-api`, `nginx`, `cloudflared` | Cả ba `active` |
| Thời gian chạy liên tục | 4 ngày 2 giờ (từ lần khởi động 13/11/2026 01:49 UTC) |
| Script cài đặt cũ `~/migration/install-api.sh` | **Không còn** |
| Cơ sở dữ liệu (chỉ đọc) | `accounts` 2.051, `docs` 4.314, `sessions` 16; `studytask.db` 4,1 MB + WAL 5,2 MB |

### 2. Phiên bản đang chạy so với GitHub (việc 1 tuần 7)

| Tệp trên máy chủ | Hash (16 ký tự đầu) | Trùng với |
|---|---|---|
| `/opt/studytask/studytask_api.py` | `f6dc8933d4a0942f` | `master` tại `b9e2663` (gộp [PR56], 13/11 21:13) |
| `app.js` | `970b226f8c99afdc` | `b9e2663` |
| `components/GradeBook.js` | `1c868eca2fcd3993` | `b9e2663` |
| `utils/firebase.js` | `4e6f6316175f801d` | `b9e2663` |
| `pages/Quiz.js` | `ace7cbdd20b84676` | `b9e2663` |
| `pages/Reports.js`, `pages/Admin.js`, `pages/Directory.js`, `components/AccountManager.js` | `dc6e113d…`, `6454d5fc…`, `48f94f1d…`, `9bb5c3ec…` | **Không trùng `b9e2663`**; trùng với bản đang sửa chưa commit trên máy cá nhân (thêm ảnh đại diện `UserAvatar`) |

Thời điểm cài, đọc từ máy chủ: API khởi động lúc **14/11/2026 02:51:03 UTC** (tệp `studytask_api.py` ghi 02:51); `app.js` ghi 14/11 01:44 UTC, `pages/Reports.js` ghi 14/11 02:38 UTC.

**Kết luận:**
- Việc 1 của kế hoạch tuần 7 ("triển khai lại từ `master`, gồm [PR50], [PR51], [PR52], [PR54], [PR56]"; kế hoạch ghi Nguyễn Thanh Tùng phụ trách) **đã được thực hiện** vào khoảng 14/11: API và các tệp giao diện chính khớp `b9e2663`. Báo cáo tuần 6 (số liệu đến 13/11) và mục 8.4a của báo cáo vận hành còn ghi "máy chủ không chạy đúng `master`"; mục đó đúng ở thời điểm đo 13/11, không còn đúng từ 14/11. Người thực hiện cần Trương Thanh Vui xác nhận (đầu biên bản).
- **Vẫn chưa khớp hoàn toàn với `master` hiện tại (`cd2ab09`)** vì hai lý do:
  1. Thiếu [PR58] (gộp 16/11): endpoint `GET /api/quiz/results`, giao diện Bảng điểm đọc điểm từ `quizResults` và sửa `GradeBook.js` thiếu tham số `user`. Máy chủ vẫn chạy bản `GradeBook.js` cũ; bản này gây `ReferenceError: user is not defined` khi dựng (đã tái hiện: chạy hàm component với bản `b9e2663` báo lỗi, với bản của [PR58] không lỗi). **Nên triển khai lại để sửa lỗi này.**
  2. Bốn tệp giao diện về ảnh đại diện đang chạy trên máy chủ nhưng **chưa có trên GitHub**. Cần đưa lên bằng PR (kèm `scripts/assign_avatars.py`, `scripts/prepare_avatars.ps1`, `tests/server/test_assign_avatars.py`) để bản đang chạy có thể dựng lại từ repo.
- `~/deploy-log.txt` chỉ có 5 dòng, dòng cuối ngày 10/11 05:32 UTC; các lần triển khai 12/11 và 14/11 **không được ghi vào đây**. Cần Thanh Vui bổ sung một dòng cho mỗi lần (commit, nhánh, thời điểm).

#### 2b. Đo lại sau triển khai ngày 17/11 (09:17 UTC)

Trong ngày 17/11, sau khi chạy `smartctl -t long` và quét chọn lọc, Trương Thanh Vui đã nạp lại dữ liệu và cài lại API, giao diện từ nhánh `feat/ngoai-ke-hoach-hoc-phan-mo-tkb-tuan` (commit `68e0d47`, [PR61], **đang mở, chưa gộp vào `master`**). Chi tiết thao tác ở [biên bản 08 của phần ngoài kế hoạch](../ngoai-ke-hoach/du-lieu-lop-hoc/du-lieu-lop-hoc.md#08-bien-ban-trien-khai-14-11-va-17-11). Đo lại bằng SSH chỉ đọc, so hash với `git show 68e0d47:<tệp>`:

| Tệp trên máy chủ | Hash (16 ký tự đầu) | Trùng với `68e0d47` |
|---|---|---|
| `/opt/studytask/studytask_api.py` | `e347e9426b5395ba` | Trùng |
| `components/GradeBook.js` | `a538e9e311a46167` | Trùng |
| `app.js` | `5661161ce94f85df` | Trùng |
| `pages/Reports.js` | `c6e712927565d85f` | Trùng |
| `pages/Admin.js` | `03909cab34853150` | Trùng |
| `pages/Directory.js` | `d184682f86629e33` | Trùng |
| `components/AccountManager.js` | `9bb5c3ecce7a7388` | Trùng |

Kết luận sau triển khai:
- **Lỗi `GradeBook.js` thiếu tham số `user` đã được sửa trên web thật:** nhánh `68e0d47` chứa commit `25bc2bc` của [PR58] (kiểm tra bằng `git merge-base --is-ancestor`), và hash `GradeBook.js` trên máy chủ trùng nhánh này. Chưa thử tay Bảng điểm trên web thật.
- **Bốn tệp ảnh đại diện đã có trên GitHub, nhưng chỉ ở nhánh của [PR61]**, chưa có trên `master`. Máy chủ chạy bản chưa gộp: nếu triển khai lại từ `master` trước khi gộp [PR61] thì mất các thay đổi này (biên bản 08 mục 5 cũng nêu).
- Dữ liệu trên máy chủ đã đổi so với đo ban đầu của biên bản này (mục 1 ghi 2.051 tài khoản): theo biên bản 08, sau khi nạp lại còn 982 sinh viên, 44 giáo viên, 148 học phần mở. Chưa đo lại bằng script sức khỏe ở mốc này.
- **`~/deploy-log.txt` vẫn dừng ở 10/11 05:32 UTC**, nghĩa là cả các lần 12/11, 14/11 và 17/11 đều chưa được ghi vào đây.
- Bản sao lưu trên ổ G (chép 17/11 06:12 UTC, [biên bản 09](09-bien-ban-sao-luu-ra-o-ngoai-2026-11-11.md) mục 6) là **trước lần nạp lại dữ liệu**. Bản trước khi nạp còn ở `~/loadtest/backup-truoc-nap-tiet-tuan-2026-11-17.db` trên chính ổ máy chủ.

### 3. Cập nhật gói hệ điều hành và khởi động lại (việc 5 tuần 7)

| Mục | Kết quả |
|---|---|
| `apt upgrade -y` | Chạy ngày 13/11/2026 01:43:45 UTC (`/var/log/apt/history.log`); trước đó 06/11 07:14 UTC và `unattended-upgrade` 10/11 06:06 UTC |
| Khởi động lại | 13/11/2026 01:49:23 UTC (`journalctl --list-boots`); lần khởi động trước kéo dài từ 04/11 06:19 UTC đến 13/11 01:49 UTC |
| Gói còn chờ | 5 (`distro-info`, `python3-distro-info`, `python3-software-properties`, `snapd`, `software-properties-common`), trước đó 18 |
| Cần khởi động lại | Không (`/var/run/reboot-required` không tồn tại) |

**Kiểm tra lại ngày 17/11 06:29 UTC (chỉ đọc, SSH):**

| Mục | Kết quả |
|---|---|
| Hệ điều hành / nhân | Ubuntu 26.04.1 LTS; nhân đang chạy `7.0.0-43-generic`, trùng nhân mới nhất đã cài (`/boot/vmlinuz-7.0.0-43-generic`) |
| Danh sách gói làm mới lần cuối | 16/11/2026 06:55 UTC (`update-success-stamp`) |
| 5 gói còn chờ | Đều thuộc kênh `resolute-updates` (không phải `resolute-security`): `distro-info` 1.15 → 1.15ubuntu0.1, `python3-distro-info` (cùng bản), `python3-software-properties` và `software-properties-common` 0.120.1 → 0.120.2, `snapd` 2.77.1 → 2.78 |
| Cập nhật bảo mật tự động | `unattended-upgrades` bật và đang chạy; lần chạy 17/11 06:01 UTC ghi "No packages found that can be upgraded unattended": **không còn gói bảo mật chờ** |
| Mô phỏng `apt-get -s upgrade` | `0 upgraded … 5 not upgraded`: lệnh `apt upgrade` thông thường chưa nâng cấp 5 gói này. **Lý do đã xác nhận (xem bên dưới): Ubuntu đang phát hành các bản này theo đợt (phased updates)** |
| Cần khởi động lại | Không |
| Phiên bản thành phần | Python 3.14.4, nginx 1.28.3, cloudflared 2026.11.0 (bản dựng 12/11/2026) |

Kết luận về bảo mật: **không còn bản vá bảo mật nào chưa cài**; 5 gói còn lại là cập nhật thường, không ảnh hưởng ba dịch vụ của StudyTask.

**Chạy `sudo apt upgrade` ngày 17/11/2026 (Trương Thanh Vui chạy trên máy chủ; ghi lại từ `/var/log/apt/history.log`, kiểm tra lại lúc 06:32 UTC):**

| Mục | Kết quả |
|---|---|
| Lần chạy | 17/11/2026 06:31:13–06:31:23 UTC, lệnh `apt upgrade` |
| Gói đã nâng | 1: `sos` 4.11.2-0ubuntu0.1 → 4.11.2-0ubuntu0.2 (xuất hiện sau khi làm mới danh sách lúc 06:30:53 UTC) |
| Gói còn chờ | 5, vẫn như trên |
| Nguyên nhân 5 gói chưa nâng | `apt-cache policy` ghi **"phased 30%"** cho `snapd` 2.78 và **"phased 40%"** cho `distro-info` 1.15ubuntu0.1 và `software-properties-common` 0.120.2 (`python3-distro-info`, `python3-software-properties` đi cùng bản). Ubuntu chỉ đưa các bản này tới một phần máy mỗi đợt; máy này chưa nằm trong phần đó, nên `apt upgrade` bỏ qua. Không phải lỗi, sẽ tự được nâng khi tỷ lệ tăng |
| Cần khởi động lại | Không (`/var/run/reboot-required` không tồn tại); nhân đang chạy `7.0.0-43` |
| Dịch vụ sau khi nâng cấp | `studytask-api`, `nginx`, `cloudflared` đều `active`; API vẫn chạy từ 14/11 02:51:03 UTC (không bị khởi động lại); `https://sutdytask.io.vn/` trả HTTP 200 trong 0,22 giây; `/api/auth/me` nội bộ trả `{"user": null}`; không có lỗi mức `err` của nhân trong 1 giờ qua |

Kết luận: việc "cập nhật 18 gói và khởi động lại" **đã làm** ngày 13/11, sau khi đo T+7 (01:19 UTC) không lâu. Ghi chú: lần khởi động lại này xảy ra sau mốc đo T+7 nên không nằm trong số liệu T+7.


**Cập nhật ngày 23/11/2026 (việc 11 tuần 8; Trương Thanh Vui chạy trên máy chủ, kiểm tra lại lúc 03:24 UTC bằng SSH chỉ đọc):**

| Mục | Kết quả |
|---|---|
| Trước khi cập nhật (23/11 02:44 UTC) | 16 gói chờ: nhân `7.0.0-44` (`linux-generic`, `linux-image-generic`, `linux-headers-generic` bị "kept back" nên `apt upgrade` thường không cài), `cloudflared` 2026.11.0 → 2026.11.1, `fwupd`, `snapd` và các gói khác. 5 gói phát hành theo đợt từ 17/11 **không còn ghi "phased"** trong `apt-cache policy`, tức đã phát hành đủ |
| Lần chạy | `apt full-upgrade` 23/11/2026 03:18:08–03:21:09 UTC (`/var/log/apt/history.log`) |
| Khởi động lại có kế hoạch | Tắt đúng quy trình 03:22:02 UTC (`systemd-shutdown`), máy lên 03:22:13 UTC; site gián đoạn khoảng 15 giây |
| Sau khi cập nhật | **0 gói chờ** (`apt list --upgradable`); không có `/var/run/reboot-required`; nhân đang chạy `7.0.0-44-generic`; `cloudflared` 2026.11.1, `snapd` 2.78, `distro-info` 1.15ubuntu0.1 |
| Dịch vụ | `studytask-api`, `nginx`, `cloudflared` đều `active`, `NRestarts` 0/0/0; không có unit lỗi; `https://sutdytask.io.vn` trả HTTP 200 trong 0,35 giây |

Kết luận việc 11 tuần 8: **đạt** (0 gói chờ, có ghi thời điểm cài và khởi động lại).
### 4. Sao lưu tự động

- 12 bản (06/11 06:34 UTC đến **16/11 20:05 UTC**); `backup.log` đều `OK` ngày 14, 15, 16/11.
- Bản mới nhất: `csdl_bytes: 4268032`, 2.366 tệp tải lên, 157 MB. Ổ `/mnt/backup`: 177 MB / 98 GB.
- Bản sao lưu nằm cùng ổ vật lý với máy chủ. Lúc đo (04:11 UTC) chưa chép ra ổ ngoài; **đã chép ra ổ G lúc 06:12 UTC cùng ngày**, 12 bản, trùng SHA256 8.362/8.362 tệp (xem [biên bản 09](09-bien-ban-sao-luu-ra-o-ngoai-2026-11-11.md) mục 6).

### 5. Điều tra mã 403 (việc 14 tuần 7)

Nguồn: `journalctl -u studytask-api` và `/var/log/nginx/access.log*` (cả tệp nén), lọc mã 403.

**17 mã 403 ở API trong cửa sổ T+7 (06–13/11):**

| Ngày | Số lượng | Nguồn (cột User-Agent trong nginx) | Giải thích |
|---|---|---|---|
| 09/11 12:12 UTC | 3 `GET sharedData/global` + 11 `PUT userData/<id>` | Trình duyệt Windows, referer `sutdytask.io.vn` | Ba đợt trong 28 giây (12:12:00, :17, :28), mỗi đợt 1 `GET` và 3–4 `PUT` trong cùng một giây: đúng dạng một **tab trình duyệt không còn phiên hợp lệ** tải dữ liệu rồi tự lưu |
| 10/11 | 3 `GET sharedData/global` | `curl`, `StudyTask-smoke/1.0` | Script kiểm thử động `smoke_live.py` kiểm tra người chưa đăng nhập bị từ chối: **đúng thiết kế** |
| 13/11 13:51 UTC | 1 `GET sharedData/global` | `StudyTask-smoke/1.0` | Như trên (sau mốc đo T+7) |

Vì sao là 403 mà không phải 401: tuyến `/api/doc/*` không bắt đăng nhập trước; khi không có phiên, hàm `can()` trả "không được phép" nên kết quả là `403`. Kết luận: 17 mã 403 **không phải dò quét**: 14 (3 `GET` và 11 `PUT`) là một tab trình duyệt mất phiên ngày 09/11, 3 `GET` là kiểm thử của nhóm ngày 10/11. Không có tác động tới dữ liệu.

**Chưa xác định:** tab nào, tài khoản nào, và vì sao phiên mất ngày 09/11 12:12 UTC (nhật ký không ghi người dùng). Khuyến nghị (chưa làm): đổi tuyến `/api/doc/*` trả `401` khi chưa đăng nhập để dễ phân biệt hết phiên với thiếu quyền.

**403 của nginx ở `/uploads/`:**

| Thời điểm | Yêu cầu | Giải thích |
|---|---|---|
| 03–04/11 | `curl` và trình duyệt vào `/uploads/…` | Thư mục `uploads` quyền 750 (xem [V-17](../ngoai-ke-hoach/du-lieu-lop-hoc/03-van-de-logic-phat-sinh.md)) |
| 09/11 19:42 UTC và 12/11 04:43 UTC | `GET /uploads/.env` từ Linux (Chrome, X11) | **Dò quét từ bên ngoài**, không phải của nhóm. Lúc đó trả 403 vì lỗi quyền 750, không phải do chặn chủ động |
| 12/11 07:08 UTC | `curl` vào tệp PDF, ảnh trong `/uploads/` | Phát hiện lỗi quyền 750, sửa bằng `chmod 755` cùng ngày; `deploy/deploy.sh` đã có lệnh này |

Sau khi sửa quyền, `/uploads/.env` trả 404 (tệp không tồn tại): quy tắc `location ^~ /uploads/` ưu tiên hơn quy tắc chặn tệp ẩn, nhưng tên tệp tải lên luôn bắt đầu bằng chuỗi ngẫu nhiên (`server/studytask_api.py`: `secrets.token_hex`), nên không có tệp ẩn nào trong thư mục này để lộ.

**403 ngày 16–17/11 (sau mốc T+7), ghi nhận để theo dõi:** 16/11 (4 `PUT userData`, 8 `GET userData/<id>`, 1 `GET sharedData/global`, 2 `PUT sharedData/global`, 1 `GET quiz/<n>/archive`) và 17/11 03:48–04:08 UTC (`GET quizKeys`, `PUT quizResults/<n>_x`, `POST quiz/<n>/submit`, `GET quiz/<n>/results`). Cụm ngày 17/11 là các thao tác thử quyền lên khóa đáp án và kết quả trắc nghiệm (tên `…_x` không phải mã thật) bị từ chối đúng; **cần người thực hiện xác nhận đó là kiểm thử của nhóm**.

### 6. Đính chính số liệu báo cáo T+7

Mục 8.4a của báo cáo vận hành ghi "CSDL 126 MB, bản sao lưu 120 MB". Đo lại: dòng `dung_luong_du_lieu: 126M` trong [health-check-T7.txt](bang-chung/2026-11-13/health-check-T7.txt) là **cả thư mục dữ liệu** (phần lớn là `uploads`, nay 153 MB); riêng cơ sở dữ liệu cùng WAL là 9.975 KB (cùng tệp, dòng `db+wal`), nay `studytask.db` 4,1 MB. Bản sao lưu 16/11 có `csdl_bytes` 4,27 MB. Số "126 MB" không phải kích thước CSDL.

### 7. Việc còn lại sau biên bản này

| Việc | Người | Ghi chú |
|---|---|---|
| Bổ sung `~/deploy-log.txt` cho các lần triển khai 12/11, 14/11 và 17/11 (commit, nhánh, thời điểm) | Trương Thanh Vui | Mục 2b |
| ~~Đưa phần ảnh đại diện lên GitHub qua PR~~ **Đã có ở [PR61]** (mở, chưa Approve, chưa gộp); cần review rồi gộp | Trương Thanh Vui, người review | Mục 2b |
| ~~Triển khai lại để sửa `GradeBook.js`~~ **Đã triển khai 17/11 từ nhánh [PR61]** (có [PR58]); cần thử tay Bảng điểm trên web thật | Trương Thanh Vui | Mục 2b |
| ~~Chạy `sudo smartctl -t long /dev/sda`~~ **Đã chạy 17/11**: dừng sớm, `read failure` tại LBA 705216; quét chọn lọc lỗi tại 705217 ([báo cáo 01](01-bao-cao-suc-khoe-may-chu.md) mục 8.4c) | Trương Thanh Vui | Nhóm cần ghi quyết định về ổ |
| ~~Chép bản sao lưu mới nhất ra ổ ngoài~~ **Đã chép 17/11 06:12 UTC**; còn rút ổ, đặt lịch chép tiếp, Thanh Tùng xác nhận ([biên bản 09](09-bien-ban-sao-luu-ra-o-ngoai-2026-11-11.md) mục 6) | Trương Thanh Vui | Ngày rút ổ và lịch chép còn để trống trong biên bản 09 |
| Mốc T+15 (21/11): `scripts/van-hanh/thu-bang-chung.ps1 -Moc T15` | Trương Thanh Vui | [Hướng dẫn](03-huong-dan-kiem-tra-may-chu.md) |

[PR50]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/50
[PR51]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/51
[PR52]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/52
[PR54]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/54
[PR56]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/56
[PR58]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/58
[PR61]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/61

---

<a id="13-bao-cao-cap-nhat-may-chu-tuan-7"></a>

## Báo cáo cập nhật máy chủ theo phân công tuần 7

- Kế hoạch: **tuần 7** (16/11 – 21/11/2026), Phần 6 của [báo cáo tuần 6](../bao-cao-tuan/tuan-06.md). Các việc dưới đây được nêu trong bảng kế hoạch đó và thực hiện từ 13/11, nên ghi nhận là việc của tuần 7.
- Người phụ trách phần máy chủ: Trương Thanh Vui. Nguyễn Thanh Tùng xác nhận các việc ghi "Tùng xác nhận".
- Số liệu đo ngày 17/11/2026 (SSH chỉ đọc, chi tiết ở [biên bản 12](#12-doi-chieu-may-chu-2026-11-17)) và chép sao lưu ra ổ G cùng ngày ([biên bản 09](09-bien-ban-sao-luu-ra-o-ngoai-2026-11-11.md) mục 6). Claude Code (AI) chạy các lệnh theo yêu cầu của Trương Thanh Vui.
- Phạm vi: các việc liên quan đến **máy chủ** (triển khai, cập nhật hệ điều hành, sao lưu, sức khỏe, nhật ký) trong kế hoạch tuần 7.

### 1. Tóm tắt

- **Đã làm và có minh chứng:** triển khai lại `master` (14/11), cập nhật gói và khởi động lại (13/11), chép bản sao lưu ra ổ ngoài G (17/11), điều tra 17 mã 403.
- **Cập nhật cuối ngày 17/11:** máy chủ đã được cài lại từ nhánh của [PR61] (có [PR58], nên lỗi `GradeBook.js` đã được sửa trên máy chủ; bốn tệp ảnh đại diện đã có trên GitHub nhưng chỉ ở nhánh này). Hash các tệp chính trùng `68e0d47`; **máy chủ không trùng `master`** cho đến khi [PR61] được review và gộp.
- **Chưa đạt hoặc chưa làm:** [PR61] chưa có Approve nên chưa gộp; `~/deploy-log.txt` chưa ghi các lần 12/11, 14/11, 17/11; `smartctl -t long` đã chạy nhưng dừng sớm do lỗi đọc tại LBA 705216 (chưa biết phạm vi lỗi, nhóm cần quyết định về ổ); 5 gói chờ cập nhật đang được Ubuntu phát hành theo đợt (không phải lỗi, không phải bản vá bảo mật); mốc T+15 (21/11) chưa đến; chưa rút ổ G, chưa đặt lịch chép tiếp, chưa có xác nhận mã hóa ổ.

### 2. Đối chiếu với kế hoạch tuần 7

Số việc theo bảng ở Phần 6 báo cáo tuần 6.

| Việc | Nội dung kế hoạch | Người ghi trong kế hoạch | Tình trạng | Minh chứng |
|---|---|---|---|---|
| 1 | Triển khai lại từ `master` (gồm [PR50], [PR51], [PR52], [PR54], [PR56]), so hash, xử lý script cũ | Nguyễn Thanh Tùng | **Đã thực hiện khoảng 14/11** (API khởi động 14/11 02:51 UTC; hash khớp `master` tại `b9e2663`); script cũ không còn. Người thực hiện cần Thanh Vui xác nhận. **Sau đó `master` có thêm [PR58]**, và ngày 17/11 máy chủ được cài lại từ nhánh của [PR61] (chưa gộp): hash các tệp chính trùng `68e0d47`, **không trùng `master`**, nên kết quả cần đạt "trùng hash với `master`" chưa đạt cho đến khi gộp [PR61] và triển khai lại. Có biên bản triển khai 14/11 và 17/11 trong phần ngoài kế hoạch (biên bản 08, nhánh [PR61]); `deploy-log.txt` vẫn thiếu các lần 12/11, 14/11, 17/11 | [Biên bản 12](#12-doi-chieu-may-chu-2026-11-17) mục 2 và 2b |
| 3 | `smartctl -t long`; chép bản sao lưu mới ra ổ ngoài | Trương Thanh Vui | Sao lưu: **đạt 17/11** (12 bản, 8.362 tệp trùng SHA256, `integrity_check` 12/12 ok, dựng API tạm 200). `smartctl -t long`: **đã chạy 17/11 nhưng kết quả chưa đạt:** `Completed: read failure` tại LBA 705216 (cùng sector với lần kiểm tra ngắn 13/11), dừng sớm, còn 90% ổ chưa quét. Quét chọn lọc từ LBA 705217 cũng dừng ngay với lỗi đọc tại **705217**, nên vùng lỗi dài ít nhất 2 sector liên tiếp; phần ổ từ khoảng LBA 770753 trở đi chưa được kiểm tra. 5, 187, 188, 197, 198 không xấu thêm so với 13/11 (đọc lại sau lần quét chọn lọc, ổ chạy 4.965 giờ); riêng `Multi_Zone_Error_Rate` (200) lần đầu khác 0 (= 1, chưa chạm ngưỡng). Nhóm cần quyết định tiếp tục dùng ổ có điều kiện hay thay ổ | [Biên bản 09](09-bien-ban-sao-luu-ra-o-ngoai-2026-11-11.md) mục 6; [báo cáo 01](01-bao-cao-suc-khoe-may-chu.md) mục 8.4c; [ảnh](bang-chung/2026-11-17/) |
| 4 | Bảo vệ bản sao lưu ngoài: mã hóa hoặc ghi chấp nhận rủi ro | Nguyễn Thanh Tùng | **Chưa có xác nhận.** Thanh Vui đã quyết định không mã hóa (biên bản 09 mục 3); chờ Tùng xác nhận | Biên bản 09 mục 3, 6 |
| 5 | Cập nhật 18 gói, khởi động lại có kế hoạch, ghi thời điểm | Trương Thanh Vui | **Đã làm 13/11 và 17/11; còn 5 gói chờ do phát hành theo đợt:** `apt upgrade` 01:43 UTC, khởi động lại 01:49 UTC; còn 5 gói (`distro-info`, `python3-distro-info`, `python3-software-properties`, `snapd`, `software-properties-common`), không cần khởi động lại. **Kiểm tra lại 17/11:** 5 gói thuộc kênh `resolute-updates`, không có gói bảo mật chờ (`unattended-upgrades` chạy 17/11 06:01 UTC không có gì để cài); nhân đang chạy là nhân mới nhất. Thanh Vui chạy thêm `apt upgrade` ngày 17/11 06:31 UTC: nâng 1 gói (`sos`); 5 gói còn lại **đang được Ubuntu phát hành theo đợt** (`apt-cache policy`: phased 30% và 40%), nên không phải lỗi và sẽ tự được nâng sau. **Đọc lại 17/11 09:17 UTC:** vẫn đúng 5 gói đó (phased 30–40%); kết quả cần đạt "0 gói chờ" **chưa đạt**; muốn nâng ngay có thể chạy `sudo apt -o APT::Get::Always-Include-Phased-Updates=true upgrade`. Dịch vụ vẫn `active`, web trả 200, không cần khởi động lại | Biên bản 12 mục 3 |
| 6 | Sức khỏe máy chủ T+15 (21/11), theo dõi RSS API | Trương Thanh Vui | **Đã đo 20/11 08:34 UTC** (sớm 1 ngày so với lịch 21/11); cột T+15 bảng 8.4 và kết luận 8.6 đã điền. Kết quả: 2/5 điều kiện đạt (không khởi động lại ngoài kế hoạch; sao lưu và thử khôi phục), 2 chưa đạt (25 mã 500 do `BrokenPipeError`; RSS API 73 MB, đĩa +5,6 GB do kho sách), 1 chưa đo (uptime từ ngoài). SMART không xấu thêm so với 17/11 | [Báo cáo 01](01-bao-cao-suc-khoe-may-chu.md) mục 8.4d, 8.6; [minh chứng](bang-chung/2026-11-20/) |
| 14 (nhóm B) | Điều tra 17 mã 403 | Trương Thanh Vui | **Đạt:** 14 mã do một tab mất phiên (09/11), 3 mã do script kiểm thử; 403 ở `/uploads/` do quyền thư mục 750 (đã sửa) và dò quét `/uploads/.env`. Không phải sự cố | Biên bản 12 mục 5 |

Việc tồn từ tuần 6 liên quan máy chủ (1b: chép sao lưu ra ổ ngoài) được hoàn tất phần chép ở việc 3 ở trên; mục 6 biên bản 09 ghi cả hai lần chép (11/11 và 17/11).

### 3. Những điểm cần xử lý ngay

1. **Bảng điểm: lỗi `GradeBook.js` đã được sửa trên máy chủ (17/11)** nhờ bản cài từ nhánh [PR61] có [PR58]. Chưa thử tay Bảng điểm trên web thật; cần thử bằng tài khoản giáo viên và ghi kết quả.
2. **Máy chủ chạy mã chưa gộp vào `master`:** [PR61] (mở, chưa có review) chứa ảnh đại diện, học phần mở theo khóa, thời khóa biểu theo tuần. Cần review và gộp; nếu triển khai lại từ `master` trước khi gộp thì mất các thay đổi này.
3. **`~/deploy-log.txt` thiếu các lần triển khai 12/11, 14/11 và 17/11** (dòng cuối ngày 10/11). Bổ sung để biên bản khớp nhật ký trên máy chủ.
4. **Bản sao lưu trên ổ G là trước lần nạp lại dữ liệu ngày 17/11** (982 sinh viên thay cho 2.051 tài khoản). Nên chép lại sau khi bản sao lưu tự động đêm 17/11 có mặt.
5. **Ổ cứng: tự kiểm tra dài báo `read failure` tại LBA 705216** (17/11), lặp lại lỗi của lần kiểm tra ngắn 13/11. Nhóm cần ghi quyết định: tiếp tục dùng có điều kiện (theo dõi chỉ số, chép sao lưu ngoài hằng tuần) hoặc thay ổ. Thư báo lỗi của `smartd` tới root đang gửi không được, nên cần tự đọc SMART định kỳ.

### 4. Thứ tự làm tiếp

| Thứ tự | Việc | Ai làm | Cần gì |
|---|---|---|---|
| 1 | ~~Commit phần ảnh đại diện, mở PR~~ **Đã mở [PR61]**; xin review và Approve, rồi gộp | Thanh Vui, người review | CI trên nhánh PR chưa điền vào biên bản 08 |
| 2 | Sau khi gộp [PR61]: so hash máy chủ với `master`, bổ sung `deploy-log.txt` (12/11, 14/11, 17/11); thử tay Bảng điểm | Thanh Vui | Sau khi gộp [PR61] |
| 3 | ~~`smartctl -t long`~~ **đã chạy 17/11** (dừng sớm, `read failure`). Còn lại: xác định LBA 705216 thuộc phân vùng nào (`sudo fdisk -l /dev/sda`); nhóm quyết định về ổ; nếu cần biết toàn bộ phạm vi lỗi thì đọc quét chỉ đọc `sudo badblocks -sv -b 4096 /dev/sda` vào giờ ít người dùng | Nhóm, Thanh Vui | `sudo` trên máy chủ |
| 4 | Rút ổ G, ghi ngày rút; đặt lịch chép tiếp và ghi vào biên bản 09 mục 6 | Thanh Vui | |
| 5 | Mốc T+15 ngày 21/11, điền cột T+15 của bảng 8.4 và kết luận mục 8.6 | Thanh Vui | |
| 6 | Xác nhận việc 1b/việc 4 và quyết định mã hóa ổ ngoài | Thanh Tùng | |

[PR50]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/50
[PR51]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/51
[PR52]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/52
[PR54]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/54
[PR56]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/56
[PR58]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/58
[PR61]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/61

---

<a id="16-bien-ban-viec-1-tuan-9"></a>

## Biên bản việc 1 tuần 9: cập nhật máy chủ và xóa sách đã gỡ (30/11/2026)

- Người phụ trách: **Trương Thanh Vui** (24TX810021). Claude Code (AI, model Claude Sonnet 5.5) chạy lệnh qua SSH theo yêu cầu của Trương Thanh Vui.
- Việc: việc 1, [báo cáo tuần 8](../bao-cao-tuan/tuan-08.md) Phần 5: "Cập nhật GitHub vào server và xóa 28 GB sách đã gỡ trong `library/removed`".
- Vì sao có biên bản: kế hoạch ghi việc 1 không cần PR hay biên bản, nhưng [quy ước 02](../quy-uoc/quy-uoc.md#02-quy-uoc-viec-dinh-ky-khong-bao-cao-tuan) (việc D2) coi lần có **xóa dữ liệu thật** là điều kiện phải báo; Trương Thanh Vui yêu cầu ghi nhận.

### 1. Cập nhật GitHub vào máy chủ

Chạy `deploy/kiem-chung-master.sh` lúc **30/11 02:16:01 UTC** (09:16 giờ Việt Nam), so với `master` `f53949b`: **ĐẠT** ([kết quả](bang-chung/2026-11-30/kiem-chung-master-20261130-021601.txt)).

| Mục | Kết quả |
|---|---|
| API `studytask_api.py` | Khớp repo (`605e51f6…`), tiến trình đang chạy đúng tệp |
| Cấu hình `studytask-api.service`, nginx | Khớp repo |
| Giao diện | 67/67 tệp khớp, không có tệp thừa |
| Dịch vụ và web | 3 dịch vụ `active`; site và `app.js` qua Internet trả 200, trùng repo |

Máy chủ đã chạy đúng `master` nên **không cài lại, không khởi động lại dịch vụ**. Hai script sao lưu và thử khôi phục trên máy chủ cũng khớp repo (`667a6edf…`, `15fa7f07…`).

### 2. Xóa sách đã gỡ trong `library/removed`

- Thời điểm xóa: **30/11 02:17 UTC** (09:17 giờ Việt Nam).
- Người đồng ý: Trương Thanh Vui, trả lời "Đồng ý xóa" trong phiên làm việc sau khi xem số liệu kiểm tra.

#### 2.1. Đã xóa

| Thư mục (đặt tên theo giờ UTC lúc gỡ) | Dung lượng (`du -h`) | Số PDF |
|---|---|---|
| `library/removed/20261121-032114` | 904 MB | 33 |
| `library/removed/20261121-121443` | 3,8 GB | 134 |
| `library/removed/20261121-144042` | 24 GB | 231 |
| **Tổng** | **29.705.863.175 byte** (khoảng 28 GB) | **398** |

Mỗi thư mục gồm PDF, ảnh bìa và tệp `danh-muc-da-go.json`.

#### 2.2. Kiểm tra trước khi xóa (chỉ đọc)

- Web đang có 262 sách, đủ 262 PDF trong `library/books`.
- 398 mã sách đã gỡ: không mã nào trùng sách đang hiện; không bản ghi nào trỏ tới `library/removed`.
- Không tiến trình nào đang mở tệp trong `removed`; không có liên kết tượng trưng hay liên kết cứng.
- nginx chỉ phục vụ `library/books`; bản sao lưu trên `/mnt/backup` không chứa `removed`.

#### 2.3. Các bước

1. Đối chiếu lại tên 3 thư mục, tổng số byte và số PDF; khác lúc kiểm tra thì dừng.
2. Chép 3 tệp danh mục sang `~/library-da-go-danh-muc/`, so từng byte và ghi `SHA256SUMS`.
3. `rm -rf --one-file-system` đúng 3 thư mục trên.
4. Ghi một dòng vào `~/deploy-log.txt`.

Số liệu ở 2.1 và 2.2 lấy từ kết quả lệnh trong phiên làm việc trước và lúc xóa (không lưu thành tệp riêng). Trạng thái **sau** khi xóa được lưu ở [viec1-xoa-library-removed.txt](bang-chung/2026-11-30/viec1-xoa-library-removed.txt).

#### 2.4. Kết quả sau khi xóa

| Mục | Trước | Sau |
|---|---|---|
| Ổ gốc đã dùng | 38 GB (14%) | **9,9 GB (4%)** |
| Ổ gốc còn trống | 245 GB | **272 GB** |
| `library/removed` | 3 thư mục, 398 PDF | trống |
| Sách đang hiện (bản ghi / PDF) | 262 / 262 | 262 / 262 |

262 PDF đang hiện khớp checksum của bản sao lưu `2026-11-29_200130`; 3 dịch vụ `active`; site trả 200. Chưa đăng nhập web để mở thử một cuốn.

#### 2.5. Khả năng khôi phục

**Không khôi phục được từ máy chủ hay từ bản sao lưu trên `/mnt/backup`.** Chưa kiểm tra bản gốc còn ở máy cá nhân hay ổ ngoài không. Danh sách sách đã gỡ (33 + 134 + 231 = 398) được giữ trên máy chủ:

| Tệp trong `~/library-da-go-danh-muc/` | SHA256 |
|---|---|
| `20261121-032114-danh-muc-da-go.json` | `f3ab276e16855ac1d289e68c76a39fc02aca7d6ea589aa08b8379e6e147abe1e` |
| `20261121-121443-danh-muc-da-go.json` | `b74e5a7c1f72b08d3418e09681ae71bf3d2a9204351945049a8cd10f11e01607` |
| `20261121-144042-danh-muc-da-go.json` | `d2a174f90f9fc679051d1679fdb047e6f7594951ed40b96ab3b35ffdca262042` |

### 3. Kiểm tra sức khỏe cùng ngày

Kết quả ghi ở [báo cáo 01 mục 8.4f](01-bao-cao-suc-khoe-may-chu.md). Có một phát hiện phải xử lý: **ổ cứng xấu thêm** so với lần đo 20/11: 2 sector chờ và lỗi đọc mới từ 26/11, sector đã thay thế (chỉ số 5) từ 2 lên 3, chỉ số 187 từ 1.651 lên 1.657.

### 4. Minh chứng

Thư mục [bang-chung/2026-11-30](bang-chung/2026-11-30/), checksum trong `SHA256SUMS`.

---

<a id="18-bien-ban-trien-khai-5d1208c-03-12"></a>

## Biên bản triển khai `master` `5d1208c` lên máy chủ (03/12/2026)

- Người thực hiện: **Trương Thanh Vui** (24TX810021). Claude Code (AI, model Claude Sonnet 5.5) dựng giao diện, gửi gói và so hash qua SSH; lệnh `sudo bash deploy/deploy.sh --prebuilt` do Trương Thanh Vui chạy (cần mật khẩu `sudo`).
- Việc: phần "dọn bài nộp thử T1" của việc 4 tuần 9 ([báo cáo tuần 8](../bao-cao-tuan/tuan-08.md) Phần 5). Nguyễn Thanh Tùng không kết nối được máy chủ nên Trương Thanh Vui làm thay. Máy chủ cần có mã sửa lỗi "Hủy nộp" ([PR119]) mới dọn được từ giao diện, xem [biên bản T1–T7](../kiem-thu/ra-soat-d3-muc-15-16-tuan-8.md).
- Chỉ cài mã đã gộp vào `master`: `5d1208c` là merge commit của PR119 (gộp 03/12 04:10 UTC). Bản trước trên máy chủ là `cbb35db` (nhánh logo, cài 03/12 02:21 UTC), nên lần cài này còn đưa lên [PR118] (bỏ nhãn trạng thái, đổi thứ tự Tab trang đăng nhập) và bản `master` của [PR117] (logo).

### 1. Cách làm

1. Dựng giao diện từ `origin/master` `5d1208c` trên máy cá nhân (`npm ci`, `npm run build`), vì máy chủ không có Node.
2. Đóng gói `server/`, `deploy/`, `dist/` bằng `git archive` và `dist/`, gửi `scp` lên `~/studytask-deploy-5d1208c.tar.gz`. SHA256 gói `c09d1184…` khớp ở hai đầu.
3. Giải nén vào `~/studytask-deploy-5d1208c`, đổi CRLF thành LF cho tệp văn bản như script `trien-khai-tu-may-ca-nhan.ps1`.
4. Trương Thanh Vui chạy `sudo bash deploy/deploy.sh --prebuilt` trong thư mục đó lúc khoảng **04:17:48 UTC** (11:17 giờ Việt Nam; API khởi động lại lúc này).
5. So hash và kiểm tra dịch vụ ([kết quả](bang-chung/2026-12-03/so-hash-sau-cai-5d1208c.txt)); chạy `smoke_live.py` của `master` ([kết quả](bang-chung/2026-12-03/smoke-live-sau-cai-5d1208c.txt)); ghi một dòng vào `~/deploy-log.txt`.

### 2. Kết quả

| Mục | Kết quả |
|---|---|
| API `studytask_api.py` | **Khớp** `master` (`9ddac62c…`); trước khi cài là `db9bc1bc…` (bản `cbb35db`) |
| Giao diện | **5/5 tệp khớp** bản dựng (`index.html`, 2 tệp trong `assets/`, 2 ảnh logo) |
| `studytask-api.service`, nginx | Khớp tệp trong repo, không đổi so với lần trước |
| Dịch vụ | `studytask-api`, `nginx`, `cloudflared` đều `active`; API trả lời; nginx và web qua Internet trả 200 |
| `smoke_live.py` | **ĐẠT** 18/18 |
| Nhật ký API từ 04:17 UTC | 0 dòng mã 500 hoặc Traceback |
| Đường lùi | Giao diện trước ở `/var/www/studytask.prev` |

### 3. Chưa đo

- **`deploy/kiem-chung-master.sh`** chưa chạy. Với commit dùng Vite, script dựng lại giao diện trên máy chủ và cần Node, mà máy chủ không có. Phần này thay bằng so hash tệp với bản dựng trên máy cá nhân (mục 2): chứng minh máy chủ đúng bản đóng gói từ `5d1208c`, nhưng không độc lập với máy cá nhân như script. Hai bản dựng từ cùng commit trên hai máy có thể khác byte nếu phiên bản Node hoặc gói khác nhau.

### 4. Kiểm tra trên web thật sau khi cài

Trương Thanh Vui đăng nhập từng tài khoản trong khung trình duyệt của ứng dụng Claude Code (AI chạy thao tác trên trang). Chi tiết ở [biên bản T1–T7](../kiem-thu/ra-soat-d3-muc-15-16-tuan-8.md) mục 4.

| Mục | Kết quả |
|---|---|
| Dọn bài nộp thử T1 (01/12) bằng "Hủy nộp" | **Đạt.** Bài nộp không quay lại sau khi tải lại; tệp cũ 404; trang giáo viên không còn dòng "Tải bài" |
| Thử lại T1–T7 trên mã mới | **7/7 đạt** |
| Dọn bài nộp thử lần hai | **Đạt.** Không còn khóa `homeworkSubs`, không còn sự kiện nộp, hai tệp thử đều 404, tiến độ 14/22 |

Lỗi "Hủy nộp" không còn tái hiện trên máy chủ chạy `5d1208c`.

[PR117]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/117
[PR118]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/118
[PR119]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/119
