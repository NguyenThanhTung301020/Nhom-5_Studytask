# Báo cáo vận hành: sức khỏe và độ ổn định của máy chủ StudyTask

- Thời điểm đo: **06/11/2026, 02:36–02:38 UTC** (09:36 giờ Việt Nam)
- Khoảng theo dõi: từ **03/11/2026 07:19 UTC** (bản ghi nhật ký hệ thống đầu tiên còn lưu) đến thời điểm đo, khoảng **2 ngày 19 giờ**
- Đối tượng: máy chủ chạy https://sutdytask.io.vn (nginx + API Python + SQLite, ra Internet qua Cloudflare Tunnel). Bối cảnh chuyển từ Firebase sang máy chủ riêng xem [06-chuyen-firebase-sang-may-chu-rieng.md](../thiet-ke/06-chuyen-firebase-sang-may-chu-rieng.md)
- Người thực hiện: **Trương Thanh Vui** (24TX810021)

## 1. Kết luận tóm tắt

> **Trạng thái mới nhất (14/12/2026):** bảng dưới đây là kết quả lần đo đầu (06/11). Kết quả đo RSS và tải ở [mục 8.4j](#84j-rss-của-api-có-rò-rỉ-bộ-nhớ-không-14122026-việc-5-tuần-11); các hạng mục chưa đạt và cách khắc phục ở [mục 8.7](#87-cách-khắc-phục-các-hạng-mục-chưa-đạt-cập-nhật-14122026).

Trong khoảng theo dõi, máy chủ **hoạt động ổn định**. Chưa ghi nhận sự cố làm gián đoạn dịch vụ.

| Hạng mục | Kết quả |
|---|---|
| Thời gian chạy liên tục (kể từ lần khởi động 04/11 06:19 UTC) | 1 ngày 20 giờ 16 phút |
| Tải hệ thống | 0,01 / 0,00 / 0,00 (4 luồng) |
| RAM đã dùng | 576 MiB trên 7,2 GiB; swap 0 B trên 4 GiB |
| Ổ đĩa gốc | 7,3 GB trên 295 GB (3%); inode 1% |
| Dịch vụ `studytask-api`, `nginx`, `cloudflared` | Cả ba `active`, 0 lần tự khởi động lại |
| Lỗi mức `err` trong nhật ký hệ thống (lần chạy hiện tại) | 1.655 dòng: 1.647 dòng do thao tác thử nghiệm của nhóm (mục 5.6) và 8 dòng thông báo phần cứng/BIOS khi khởi động (mục 5.3); không có lỗi OOM, I/O, hệ tệp |
| Lỗi 5xx của API | 1 (mã 501 do một yêu cầu `HEAD`, không phải lỗi dịch vụ); không có 500/502/503 |
| Toàn vẹn cơ sở dữ liệu (`PRAGMA integrity_check`) | `ok` |
| Truy cập từ Internet | HTTP 200 trong 0,21 giây |
| Mất gói tin ra ngoài (ping 1.1.1.1, 3 gói) | 0%, trễ trung bình 31,6 ms |

**Cập nhật 06/11/2026 (sau khi đo):** đã bật **sao lưu tự động** hằng ngày vào ổ `/mnt/backup` (LVM 98 GB, cùng ổ vật lý; bản đầu tiên lúc 06:34 UTC, thử khôi phục thành công) và đã đọc được **SMART**: ổ báo `PASSED` nhưng có một số chỉ số tích lũy đáng theo dõi (mục 4.4).

**Việc chưa đạt, cần làm:** theo dõi các chỉ số SMART đáng chú ý ở 4.4, chưa có bản sao lưu ngoài ổ vật lý, có 10 gói chờ cập nhật, chưa có băng thông theo ngày (`vnstat` mới cài). Kế hoạch kiểm tra lại sau 1 tuần và sau 15 ngày ở **mục 8**.

## 2. Phương pháp

- Các lệnh chỉ **đọc** (không thay đổi cấu hình) chạy qua SSH bằng tài khoản thường (không `sudo`). Danh sách lệnh ở phụ lục.
- Nguồn số liệu: `uptime`, `free`, `df`, `ps`, `systemctl`, `journalctl` (hệ thống, `studytask-api`, `cloudflared`, `ssh`), nhật ký nginx (`/var/log/nginx`), `ip`, `ping`, `/sys/class/thermal`, và truy vấn chỉ đọc vào SQLite.
- Giờ trong báo cáo là UTC, trừ khi ghi khác.

## 3. Cấu hình máy chủ

| Thành phần | Giá trị |
|---|---|
| CPU | Intel Core i3-9100F @ 3,60 GHz, 4 luồng |
| RAM / swap | 7,2 GiB / 4,0 GiB |
| Ổ cứng | 1 ổ 465,8 GB (ổ quay, `ROTA=1`); phân vùng LVM 463,8 GB, trong đó hệ thống tệp gốc hiện cấp 300 GB, phần còn lại chưa cấp phát |
| Hệ điều hành / nhân | Ubuntu 26.04.1 LTS / Linux 7.0.0-42-generic |
| nginx / Python / SQLite / cloudflared | 1.28.3 / 3.14.4 / 3.46.1 / 2026.10.7 |
| Địa chỉ mạng | `192.168.2.187/24` (cổng mặc định `192.168.2.1`, DHCP) |
| Đồng bộ giờ | Bật, `System clock synchronized: yes` |

Cổng đang mở: 22 (SSH), 80 (nginx), `127.0.0.1:8787` (API, chỉ nội bộ), `127.0.0.1:20241` (cloudflared, chỉ nội bộ), 53 (phân giải tên, nội bộ). API không mở ra ngoài trực tiếp.

## 4. Tài nguyên

### 4.1. CPU, RAM

| Chỉ số | Giá trị |
|---|---|
| Load average (1/5/15 phút) | 0,01 / 0,00 / 0,00 |
| RAM tổng / đã dùng / bộ nhớ đệm / khả dụng | 7,2 / 0,56 / 1,0 / 6,6 GiB |
| Swap đã dùng | 0 B |
| `studytask-api` (RSS) | 30 MB |
| `cloudflared` (RSS) | 41 MB |
| `nginx` (tổng RSS) | 29 MB |

Ba tiến trình chính của hệ thống tiêu tốn chưa tới 100 MB RAM. `cloudflared` là tiến trình dùng CPU nhiều nhất (10 phút CPU tích lũy sau gần 2 ngày), vẫn rất nhẹ.

### 4.2. Ổ đĩa và dữ liệu

| Hạng mục | Giá trị |
|---|---|
| Hệ tệp gốc | 7,3 GB / 295 GB (3%); inode 111.304 / 19.660.800 (1%) |
| `/var/lib/studytask` (dữ liệu) | 6,2 MB |
| `/var/www/studytask` (giao diện) | 3,3 MB |
| Cơ sở dữ liệu `studytask.db` | 116 KB (+ WAL 4,0 MB) |
| Tệp tải lên | 57 mục trong `uploads`, 1 ảnh đại diện |
| Bảng dữ liệu | `accounts` 5, `sessions` 3, `docs` 13, `chat` 6, `contact_email` 2, `codes` 0 |
| Toàn vẹn dữ liệu | `PRAGMA integrity_check` = `ok` |

Dung lượng còn dư rất lớn so với nhu cầu hiện tại.

### 4.3. Nhiệt độ

Đọc từ `/sys/class/thermal` (khi máy gần như nhàn rỗi):

| Cảm biến | Nhiệt độ |
|---|---|
| `x86_pkg_temp` (gói CPU) | **39–42 °C** (hai lần đo cách nhau vài phút) |
| 3 vùng `acpitz` (bo mạch) | 16,8 °C, 27,8 °C, 29,8 °C |

Nhật ký nhân không có dòng giảm xung nhiệt (throttling). Nhiệt độ ổ cứng xem ở 4.4.

### 4.4. Sức khỏe ổ cứng (SMART)

Đọc bằng `sudo smartctl -H -A /dev/sda` ngày **06/11/2026** (sau lần sao lưu đầu tiên lúc 06:34 UTC; smartctl 7.5). Kết luận tự đánh giá của ổ: **`PASSED`**. Ổ quay, đã dùng **4.699 giờ** (khoảng 196 ngày), 4.355 lần bật nguồn.

| Chỉ số | Giá trị thô | Giá trị chuẩn hóa / ngưỡng | Nhận xét |
|---|---|---|---|
| `Reallocated_Sector_Ct` (5) | **2** | 200 / 140 | Có 2 sector đã được thay thế; còn xa ngưỡng |
| `Reallocated_Event_Count` (196) | 2 | 198 / 000 | Khớp với trên |
| `Current_Pending_Sector` (197) | 0 | 200 / 000 | Tốt |
| `Offline_Uncorrectable` (198) | 0 | 100 / 000 | Tốt |
| `UDMA_CRC_Error_Count` (199) | 0 | 200 / 000 | Tốt (cáp dữ liệu không lỗi) |
| `Raw_Read_Error_Rate` (1) | 0 | 200 / 051 | Tốt |
| `Seek_Error_Rate` (7) | 176 | 191 / 051 | Bình thường |
| `Spin_Retry_Count` (10) | 0 | 100 / 051 | Tốt |
| `Reported_Uncorrect` (187) | **1.650** | **001** / 000 | **Đáng chú ý**: ổ từng báo 1.650 lỗi đọc không sửa được; giá trị chuẩn hóa đã chạm đáy (001) |
| `Command_Timeout` (188) | **1.624** | **001** / 000 | **Đáng chú ý**: 1.624 lệnh bị quá thời gian; giá trị chuẩn hóa đã chạm đáy |
| `G-Sense_Error_Rate` (191) | **3.682** | **001** / 000 | **Đáng chú ý**: cảm biến va đập ghi nhiều lần rung/va chạm (phù hợp ổ từng bị di chuyển hoặc dùng ở máy xách tay) |
| `Load_Cycle_Count` (193) | 322.437 | 093 / 000 | Cao (đầu đọc đỗ/nhả nhiều lần), thường gặp ở ổ tiết kiệm điện |
| `Power_On_Hours` (9) / `Power_Cycle_Count` (12) | 4.699 / 4.355 | 094 / 096 | Ổ đã qua sử dụng, bật tắt nhiều |
| Nhiệt độ (190, 194) | 33 °C (31–34) | | Tốt |

**Đánh giá thận trọng:**

- Không có dấu hiệu hỏng cấp tính: không có sector chờ xử lý, không có lỗi không sửa được ngoại tuyến, lỗi cáp bằng 0, nhiệt độ tốt, và ổ không báo ngưỡng vi phạm (các ngưỡng của 187/188/191 đặt là 000 nên ổ không bao giờ coi chúng là "failed").
- Ba chỉ số 187, 188, 191 có giá trị lớn và đã chạm đáy. Chỉ từ **một lần đọc** thì chưa biết các lỗi này xảy ra **trong quá khứ (trước khi nhóm dùng ổ)** hay **vẫn đang tăng**. Đây chính là điều mốc T+7 và T+15 phải xác định: nếu 187 và 188 **không tăng**, rủi ro thấp hơn; nếu **tăng**, coi ổ là không đáng tin.
- 2 sector đã thay thế ở mức này chưa đáng lo, nhưng cần theo dõi xem có tăng không.
- Với một ổ đã qua sử dụng và có các dấu hiệu trên, **sao lưu ra thiết bị vật lý khác là bắt buộc** khi triển khai thật (ổ `/mnt/backup` hiện tại nằm cùng ổ vật lý này nên không bảo vệ khi ổ hỏng).

## 5. Độ ổn định và các sự kiện bất thường

### 5.1. Khởi động lại

Nhật ký ghi 3 lần chạy trong khoảng theo dõi:

| Lần | Từ | Đến |
|---|---|---|
| −2 | 03/11 07:19:59 | 03/11 08:28:29 |
| −1 | 03/11 08:31:16 | 04/11 06:18:16 |
| 0 (hiện tại) | 04/11 06:19:51 | (đang chạy) |

- Lần khởi động **04/11 06:19 UTC** do **người vận hành chủ động**: sau khi cấu hình, người vận hành dời máy chủ đến nơi đặt ổn định hơn (theo xác nhận của người vận hành).
- Lần khởi động **03/11 ~08:30 UTC** xảy ra trong ngày cài đặt và cấu hình ban đầu; nhật ký không ghi nguyên nhân, cần người vận hành xác nhận thêm.
- Không có dấu hiệu khởi động lại do lỗi hệ thống (không có OOM, lỗi nhân hay lỗi phần cứng ngay trước các thời điểm trên). Giới hạn: nhật ký không cho biết một lần tắt máy là tắt bình thường hay mất điện đột ngột.

### 5.2. Dịch vụ

| Dịch vụ | Trạng thái | Thời điểm bắt đầu phiên chạy hiện tại | Tự khởi động lại |
|---|---|---|---|
| `studytask-api` | active | 04/11 07:47:02 (cài bản API mới) | 0 |
| `nginx` | active | 04/11 07:15:46 | 0 |
| `cloudflared` | active | 04/11 06:20:18 (ngay sau lần khởi động) | 0 |

`systemctl --failed` không có đơn vị lỗi. Các thời điểm khởi động lại dịch vụ ngày 04/11 trùng với lần triển khai và cập nhật do nhóm thực hiện.

### 5.3. Lỗi hệ thống

- Không có dòng OOM-killer, lỗi I/O ổ đĩa, lỗi hệ tệp (`EXT4-fs error`) hay `Call Trace` trong nhật ký nhân.
- Nhật ký mức `err` của lần chạy hiện tại có **1.655 dòng**, gồm:
  - **1.647 dòng** `sshd: connect_to 127.0.0.1 port 8800: failed`, từ 04/11 07:25:59 đến 08:46:39, do thao tác thử nghiệm của nhóm (mục 5.6).
  - **8 dòng khi khởi động (04/11 06:19–06:20)**: `ACPI BIOS Error ... _GTF ... AE_NOT_FOUND` (lỗi phương thức ACPI của bo mạch cho cổng SATA, 4 dòng), `ACPI Error: AE_NOT_FOUND` (1), `SGX disabled or unsupported by BIOS` (1), `KHO: Failed to reserve lowmem scratch buffer` (1), `nouveau ... MMIO read ... FAULT` (1, trình điều khiển card đồ họa không dùng đến). Đây là thông báo phần cứng/BIOS thường gặp, chỉ xuất hiện một lần lúc khởi động, hệ thống vẫn chạy bình thường. Nên theo dõi xem có lặp lại sau mỗi lần khởi động không.

### 5.4. Cloudflare Tunnel

- Trong 72 giờ gần nhất: **23 lần** kết nối lại (`Retrying connection in up to 2s`), **23 lần** đăng ký lại kết nối thành công.
- Nguyên nhân ghi trong log: `failed to accept QUIC stream: Application error 0x0 (remote)`. Đây là phía biên Cloudflare đóng và đổi kết nối, `cloudflared` tự kết nối lại trong khoảng 2 giây.
- Thời điểm gần nhất: 05/11 13:08. Tập trung nhiều nhất vào 04/11 lúc 15 giờ (7 lần, trùng khoảng thời gian nhóm thao tác nhiều).
- Kiểm tra từ máy chủ ra Internet: `https://sutdytask.io.vn` trả 200 trong 0,21 giây.
- Đánh giá: **không gây gián đoạn có thể nhận thấy**; chưa đo được thời gian mất kết nối thực tế (chưa có giám sát ngoài).

### 5.5. Lưu lượng và mã trạng thái của API

Số yêu cầu API theo ngày (nhật ký `studytask-api`):

| Ngày (UTC) | Số dòng nhật ký |
|---|---|
| 03/11 | 278 |
| 04/11 | 1.915 |
| 05/11 | 27 |
| 06/11 (đến 02:36) | 6 |

Ngày 04/11 cao do nhóm thử nghiệm và cấu hình; sau đó giảm hẳn. **Không có đợt tăng đột biến bất thường.** Chưa có người dùng thật sử dụng đáng kể, nên kết quả chưa chứng minh được khả năng chịu tải.

Phân bố mã HTTP (toàn bộ nhật ký, 2.178 yêu cầu):

| Mã | Số lượng | Tỷ lệ | Giải thích |
|---|---|---|---|
| 200 | 1.905 | 87,5% | Thành công |
| 403 | 182 | 8,4% | Máy chủ từ chối do không đủ quyền (xem dưới) |
| 401 | 46 | 2,1% | Chưa đăng nhập: 40 lần là `GET /api/chat/status` khi chưa có phiên; còn lại là tải tệp / đăng nhập sai |
| 404 | 43 | 2,0% | Đường dẫn không tồn tại |
| 501 | 1 | 0,05% | Một yêu cầu `HEAD /api/auth/me` (API chưa hỗ trợ phương thức HEAD) |
| 400 | 1 | 0,05% | Đặt lại mật khẩu với mã sai (đúng như thiết kế) |
| 5xx | 1 | 0,05% | Chính là mã 501 ở trên; **không có 500/502/503**, tức không có lỗi thực thi phía máy chủ |

**Về 182 lỗi 403:**

| Đường dẫn bị từ chối | Số lần |
|---|---|
| `PUT /api/doc/sharedData/global` | 140 |
| `PUT /api/doc/userData/<mã người dùng kiểu Firebase cũ>` | 28 |
| `GET /api/doc/sharedData/global` | 11 |
| `PUT /api/doc/userData/<id khác>` | 3 |

- Toàn bộ xảy ra ngày 03–04/11 (108 và 74 lần), **không còn lần nào từ 05/11**.
- Đây là hàm phân quyền `can()` hoạt động đúng: tài khoản không có quyền ghi dữ liệu chung hoặc ghi vào hồ sơ người khác thì bị từ chối. Không có yêu cầu nào trong nhóm này được chấp nhận.
- Nguyên nhân chính xác (tài khoản nào, trình duyệt nào) **chưa được xác minh**. Phỏng đoán hợp lý là phiên của tài khoản chuyển từ Firebase hoặc mã giao diện cũ còn lưu trong trình duyệt gửi thao tác ghi không được phép. Khuyến nghị theo dõi nếu 403 xuất hiện lại.
- Không có yêu cầu bị giới hạn tần suất (HTTP 429): cơ chế giới hạn đăng nhập sai chưa bị chạm.

### 5.6. Nhật ký lỗi do thao tác thử nghiệm của nhóm

Từ 07:25:59 đến 08:46:39 (04/11), nhật ký SSH ghi 1.647 dòng `connect_to 127.0.0.1 port 8800: failed`, cách nhau khoảng 3 giây. Đây là **hậu quả của việc thử giao diện**: một đường hầm SSH tạm chuyển cổng 8800 tới môi trường thử vẫn còn mở và được trình duyệt gọi liên tục sau khi môi trường thử trên máy chủ đã bị tắt. Từ 08:46:39 không còn dòng nào, và hiện không có cổng 8800 nào đang lắng nghe. Không phải sự cố của hệ thống thật, nhưng là bài học: dọn đường hầm tạm ngay sau khi thử.

### 5.7. nginx và hoạt động dò quét

- Nhật ký truy cập hiện hành (đã xoay vòng): 227 yêu cầu 200, 52 yêu cầu 404, 6 yêu cầu 405.
- Các 404 chủ yếu là **bot dò quét** tìm tệp cấu hình phổ biến: `/config.js`, `/main.js`, `/static/js/config.js`, `/src/config.js`, `/web/api/config.js`… Hoạt động này vẫn diễn ra ở thời điểm đo (02:14–02:17 ngày 06/11).
- Không có tệp nào bị lộ: các đường dẫn đó không tồn tại trong thư mục web. Mã nguồn công khai (`app.js`, `components/`…) vốn là tệp tĩnh, không chứa khóa bí mật. Cấu hình gửi email và mật khẩu nằm ngoài thư mục web (`/var/lib/studytask/mail.json`, quyền 600).
- Địa chỉ nguồn trong nhật ký nginx là `127.0.0.1` do đi qua Cloudflare Tunnel (địa chỉ thật nằm trong header của Cloudflare, nginx chưa ghi lại).

### 5.8. Bảo mật truy cập quản trị

- Đăng nhập SSH sai: **22 lần**, tất cả từ máy `192.168.2.175` (máy của thành viên nhóm) với tên `studtask` (gõ thiếu chữ `y`). **Không có nguồn lạ.**
- Đăng nhập SSH thành công: 201 lần, cũng **chỉ từ `192.168.2.175`** (gồm các phiên kiểm tra tự động của lần làm việc này).
- Không có phiên SSH nào đang mở ngoài phiên kiểm tra.
- SSH lắng nghe trên mọi giao diện (`0.0.0.0:22`) nhưng máy chủ nằm sau mạng nội bộ; **cần kiểm tra bộ định tuyến tại nơi đặt máy mới không chuyển tiếp cổng 22 hay 80 ra Internet** (mục 7).

### 5.9. Mạng và băng thông

| Chỉ số | Giá trị |
|---|---|
| Card mạng `enp5s0`: nhận / gửi (từ lần khởi động 04/11) | 72,5 MB / 71,9 MB |
| Ping 1.1.1.1 | 3/3 gói, 0% mất, trung bình 31,6 ms (30,3–32,4) |

Lưu lượng rất thấp. **Chưa có số liệu băng thông theo ngày** vì chưa cài `vnstat`.

### 5.10. Cập nhật hệ thống

10 gói đang chờ cập nhật; dịch vụ `unattended-upgrades` đang bật; không có thông báo cần khởi động lại để áp dụng cập nhật.

## 6. Đánh giá theo tiêu chí

| Tiêu chí | Đánh giá | Căn cứ |
|---|---|---|
| Sẵn sàng (availability) | Tốt, chưa đo tỷ lệ chính xác | Dịch vụ không tự khởi động lại; site trả 200; chưa có giám sát ngoài để tính % uptime |
| Hiệu năng | Tốt ở tải hiện tại | Load ≈ 0, RAM còn 6,6 GiB, phản hồi 0,21 giây |
| Độ tin cậy phần cứng | **Cần theo dõi** | SMART `PASSED`, nhiệt độ tốt, không có sector chờ; nhưng 187/188/191 rất cao (4.4) và ổ đã qua sử dụng; chưa biết các lỗi này còn tăng hay không |
| Toàn vẹn dữ liệu | Tốt | `integrity_check = ok` |
| Bảo mật vận hành | Chấp nhận được | API chỉ nội bộ; không có truy cập SSH lạ; còn việc kiểm tra router và cập nhật gói |
| Khả năng khôi phục | **Đạt một phần** | Đã có sao lưu tự động hằng ngày và thử khôi phục thành công (06/11); chưa có bản sao lưu ngoài ổ vật lý |

## 7. Rủi ro và khuyến nghị

Xếp theo mức ưu tiên.

| # | Rủi ro / việc cần làm | Khuyến nghị |
|---|---|---|
| 1 | **Sao lưu mới nằm cùng ổ vật lý** (đã bật 06/11: hằng ngày, giữ 14 bản + 8 bản Chủ nhật, thử khôi phục đạt). Hỏng ổ cứng duy nhất vẫn mất cả dữ liệu lẫn bản sao lưu | Khi triển khai thật gắn ổ di động vào `/mnt/backup` (script không cần sửa); trong lúc này chép tay bản mới nhất ra máy khác định kỳ |
| 2 | **Ổ cứng có chỉ số SMART đáng chú ý** (187 = 1.650, 188 = 1.624, 191 = 3.682, 2 sector đã thay thế; xem 4.4) | Đọc lại SMART ở mốc T+7 và T+15, chạy tự kiểm tra: `sudo smartctl -t short /dev/sda` rồi `sudo smartctl -l selftest -l error /dev/sda`; nếu 187/188 tăng hoặc có sector chờ thì thay ổ |
| 3 | Sau khi dời máy, chưa xác nhận cấu hình bộ định tuyến | Kiểm tra không mở/chuyển tiếp cổng 22, 80 ra Internet; chỉ để Cloudflare Tunnel là đường vào |
| 4 | 10 gói chờ cập nhật | `sudo apt update && sudo apt upgrade` vào khung giờ ít dùng |
| 5 | Chưa có giám sát từ bên ngoài và theo dõi băng thông theo ngày | Cài `vnstat`; dùng dịch vụ kiểm tra HTTP bên ngoài (ví dụ UptimeRobot) để đo uptime thật |
| 6 | Bot dò quét liên tục | Bật Bot Fight Mode / quy tắc WAF của Cloudflare; ghi lại địa chỉ thật của người truy cập trong nginx |
| 7 | 403 ngày 03–04/11 chưa rõ nguồn | Theo dõi; nếu tái diễn, ghi thêm tên người dùng vào nhật ký API để truy vết |
| 8 | Điểm lỗi duy nhất (một máy, một ổ, một đường mạng) | Chấp nhận ở quy mô đề tài; ghi rõ là hạn chế (đã nêu trong tài liệu 06) |
| 9 | **Cổng 80/443 của mạng nhà mở ra Internet tới một máy Windows** (HTTP.sys/IIS), do quy tắc trên modem của nhà mạng; nhóm không có quyền sửa modem. Máy chủ StudyTask không bị vào thẳng, nhưng máy Windows bị chiếm có thể thành bàn đạp vào LAN (việc tuần 7 làm trễ, ghi nhận 25/11/2026 trong tuần 8) | Ghi nhận, chấp nhận có điều kiện. Nhóm chỉ thao tác trên máy chủ, không can thiệp vào mạng. **Đã áp dụng 25/11/2026:** bật `ufw` trên máy chủ (mặc định chặn kết nối vào; SSH và nginx chỉ từ LAN; chặn máy Windows nhận cổng vào SSH), SSH chỉ đăng nhập bằng khóa; web và dịch vụ bình thường. Hướng dẫn gửi chủ máy Windows tự áp dụng: tường lửa mặc định chặn, chặn 80/443 và cổng quản trị Windows từ địa chỉ ngoài LAN, tắt dịch vụ web nếu không dùng. Đánh giá lại ở đợt kiểm tra bảo mật trước nghiệm thu. Chi tiết: [biên bản 08](08-kiem-tra-cong-mang-tu-ngoai.md) mục 6 |

Việc nhỏ về mã nguồn có thể làm sau: hỗ trợ `HEAD /api/auth/me` (hiện trả 501), và không gọi `/api/chat/status` khi chưa đăng nhập (đang gây 40 dòng 401 vô hại).

## 8. Kế hoạch kiểm tra lại

Mục đích: xác nhận máy chủ **tiếp tục ổn định theo thời gian** và phát hiện sớm các xu hướng xấu (rò rỉ bộ nhớ, đĩa đầy dần, kết nối chập chờn, tăng lỗi). Mốc gốc (T0) là báo cáo này, đo ngày **06/11/2026**.

### 8.1. Lịch

| Mốc | Ngày đề xuất | Cửa sổ nhật ký | Người thực hiện | Đầu ra |
|---|---|---|---|---|
| **T0** (báo cáo này) | Thứ Sáu 06/11/2026 | từ 03/11 | Thanh Vui | Tài liệu này + `~/health-logs/2026-11-06.txt` |
| **T+7 ngày** (hơn 1 tuần) | Thứ Sáu 13/11/2026 (làm trong 13–16/11) | `"-7 days"` | Thanh Vui | `~/health-logs/<ngày>.txt` + mục 8.4 |
| **T+15 ngày** | Thứ Bảy 21/11/2026 | `"-15 days"` | Thanh Vui | `~/health-logs/<ngày>.txt` + mục 8.4 + kết luận chung |
| **T+30 ngày** | Khoảng 04/12/2026 theo [quy ước 02](../quy-uoc/quy-uoc.md#02-quy-uoc-viec-dinh-ky-khong-bao-cao-tuan) (đo thực tế 03/12/2026) | `"-30 days"` | Thanh Vui | [bang-chung/2026-12-03-t30](bang-chung/2026-12-03-t30/) + mục 8.4, 8.4h + kết luận mốc T+30 ở 8.6 |

Nên đo vào **cùng khung giờ** (khoảng 09:30 giờ Việt Nam) để so sánh công bằng. Ngoài lịch cố định, đo thêm ngay sau mọi sự kiện: mất điện, khởi động lại, thay đổi router/mạng, cập nhật hệ điều hành, triển khai phiên bản mới.

### 8.2. Việc chuẩn bị trước T+7 (hoàn thành trước 13/11)

1. ✅ **Đã xong 06/11:** cài `smartmontools` và đọc SMART lần đầu (kết quả ở 4.4). Việc còn lại: chạy tự kiểm tra ổ (`sudo smartctl -t short /dev/sda`, đợi vài phút, rồi `sudo smartctl -l selftest -l error /dev/sda`) và lưu kết quả, đặc biệt nhật ký lỗi ATA để biết lỗi 187/188 xảy ra khi nào.
2. ✅ **Đã xong 06/11:** cài `vnstat` (cần vài ngày để có số liệu theo ngày; xem bằng `vnstat -d`).
3. ✅ **Đã xong 06/11:** thiết lập **sao lưu tự động** (ổ LVM 98 GB gắn tại `/mnt/backup`, chạy lúc 20:00 UTC mỗi ngày, bản đầu tiên 06:34 UTC). Script kiểm tra hiển thị tuổi bản sao lưu mới nhất; cần ghi thêm kết quả `bash ~/setup/studytask-restore-test.sh` ở mỗi mốc.
4. Áp dụng 10 gói cập nhật đang chờ trong khung giờ ít dùng, ghi nhận việc có khởi động lại hay không.
5. Kiểm tra bộ định tuyến nơi đặt máy mới không mở cổng 22/80 ra Internet.
6. (Khuyến nghị) Đăng ký giám sát HTTP bên ngoài (ví dụ UptimeRobot, kiểm tra mỗi 5 phút) để có **tỷ lệ uptime thật** cho mốc T+15.

### 8.3. Cách đo

Chạy trên máy chủ (không cần `sudo`, chỉ đọc), script nằm trong repo ở [deploy/health-check.sh](../../deploy/health-check.sh):

```bash
# nếu máy chủ chưa có repo, chép riêng script từ máy cá nhân:
#   scp deploy/health-check.sh studytask@192.168.2.187:~/health-check.sh
bash ~/health-check.sh "-7 days"  --save     # mốc T+7
bash ~/health-check.sh "-15 days" --save     # mốc T+15
```

`--save` ghi kết quả vào `~/health-logs/AAAA-MM-DD.txt`. Chép các số vào bảng 8.4 rồi cập nhật báo cáo (tạo tài liệu mới `docs/van-hanh/02-...md` cho mỗi mốc, hoặc thêm cột vào bảng này).

Kiểm tra thêm bằng tay ở mỗi mốc: đọc SMART (`sudo smartctl -H -A /dev/sda`), nhật ký nginx có `sudo` nếu cần (`sudo tail -50 /var/log/nginx/error.log`), tải trang https://sutdytask.io.vn từ điện thoại dùng mạng 4G (kiểm tra truy cập từ ngoài), đăng nhập thử một tài khoản và gửi một mã email thử (`mail-test`).

### 8.4. Bảng so sánh và ngưỡng cảnh báo

Điền vào cột T+7, T+15 và T+30. Cột "Ngưỡng" là điều kiện để coi là **bình thường**; vượt ngưỡng thì điều tra theo mục 8.5.

| Chỉ số | T0 (06/11) | T+7 | T+15 | T+30 (03/12) | Ngưỡng bình thường |
|---|---|---|---|---|---|
| Thời gian chạy liên tục / số lần khởi động lại ngoài kế hoạch | 1 ngày 20 giờ / 0 | 8 ngày 18 giờ / 0 | 7 ngày 6 giờ / 0 (khởi động lại có kế hoạch 13/11 01:49 UTC sau khi cập nhật gói) | 2 ngày 20 giờ (từ 30/11 09:21 UTC) / **0 từ 30/11**. Cả kỳ T+15→T+30 có **1** lần ngoài kế hoạch (cúp điện 22/11, 8.4e); 3 lần khởi động có kế hoạch (23/11, 30/11 hai lần) | Không có lần khởi động ngoài kế hoạch |
| Load trung bình 15 phút | 0,00 | 0,01 | 0,00 | 0,01 | < 1,0 (4 luồng) |
| RAM đã dùng (MiB) | 576 | 705 | 717 | 768 (tổng 7.368) | Không tăng liên tục; < 2.000 |
| Swap đã dùng (MiB) | 0 | 0 | 0 | 0 | ≈ 0 |
| RSS `studytask-api` / `cloudflared` / `nginx` (MB) | 30 / 41 / 29 | 67 / 41 / 33 (API khởi động lại 12/11 07:58 UTC, CSDL đã lớn hơn; API vượt mức 2 lần T0 = 60 MB) | **73** / 43 / 33 (API khởi động lại lần cuối 19/11 06:55 UTC, mới chạy 1 ngày; vẫn vượt 60 MB) | **127** / 43 / 32 (API chạy từ 03/12 04:17 UTC, mới khoảng 2 giờ; vượt 60 MB; đỉnh 157.716 kB; 3 lần đọc cách 20 giây đều 129.868 kB, không tăng trong lúc quan sát). Chuỗi API qua các mốc: 30 → 67 → 73 → 79 → 127 | Không tăng đều theo thời gian (rò rỉ); ≤ 2 lần T0 |
| Ổ đĩa gốc đã dùng | 3% (7,3 GB) | 3% (8,2 GB) | **5% (13,8 GB)**: +5,6 GB so với T+7, trong đó 5,0 GB là kho sách `library/` (ngoài kế hoạch, 19/11); phần còn lại +0,6 GB | 4% (10,1 GiB) | < 70%; tăng không quá ~1 GB/tuần nếu không có tệp tải lên mới |
| Inode đã dùng | 1% | 1% | 1% | 1% | < 50% |
| Nhiệt độ CPU `x86_pkg_temp` (nhàn rỗi) | 39–42 °C | 42 °C | 40 °C | 38 °C | < 60 °C khi nhàn rỗi |
| SMART: tình trạng tự đánh giá | `PASSED` | `PASSED` | `PASSED` | `PASSED` (ổ mới từ 30/11) | `PASSED` |
| SMART `Reallocated_Sector_Ct` (5) | 2 | 2 (không đổi) | 2 (không đổi) | 0 (ổ mới; ổ cũ đã là 3) | Không tăng so với T0 |
| SMART `Current_Pending_Sector` (197) / `Offline_Uncorrectable` (198) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| SMART `Reported_Uncorrect` (187) | 1.650 | **1.651 (+1 so với T0, vượt ngưỡng)** | 1.651 (không tăng thêm từ T+7; vẫn +1 so với T0) | 0 (ổ mới) | **Không tăng** so với T0 (tăng = ổ đang lỗi) |
| SMART `Command_Timeout` (188) | 1.624 | 1.624 (không đổi) | 1.624 (không đổi) | 657.140.220.079 (không đổi so với 30/11 09:32; đã khác 0 từ trước khi dùng cho máy chủ) | **Không tăng** so với T0 |
| SMART `G-Sense_Error_Rate` (191) | 3.682 | **3.692 (+10 so với T0, vượt ngưỡng)** | 3.692 (không tăng thêm từ T+7) | 140 (ổ mới, không so với T0) | Không tăng (máy đặt cố định, không bị rung) |
| SMART `UDMA_CRC_Error_Count` (199) | 0 | 0 | 0 | 7 (không đổi so với 30/11 09:32) | 0 |
| SMART nhiệt độ ổ (194) | 33 °C | 32 °C | 32 °C | 35 °C (nhiệt độ luồng khí min/max 32/42) | < 45 °C |
| SMART `Power_On_Hours` (9) | 4.699 | 4.862 (+163 so với T0) | 5.037 (+338 so với T0; 14 ngày ≈ 337 giờ, ổ chạy liên tục) | 1.377 giờ (ổ mới; +68 so với 30/11 09:32, ổ chạy liên tục) | Tăng đúng bằng số giờ trôi qua (≈ +168 sau 7 ngày, +360 sau 15 ngày) |
| `studytask-api`, `nginx`, `cloudflared` tự khởi động lại | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 (API khởi động lại 6 lần do triển khai 17–19/11; nginx khởi động lại 20/11 06:15 UTC do `unattended-upgrades` cài bản vá nginx) | 0 / 0 / 0. API khởi động lại 11 lần từ 30/11, đều do triển khai hoặc chuyển ổ; nginx, `cloudflared` chạy liên tục từ 30/11 09:22 UTC | 0 |
| Đơn vị dịch vụ lỗi (`systemctl --failed`) | 0 | 0 | 0 | 0 | 0 |
| Lỗi OOM / I/O / hệ tệp trong nhật ký nhân | 0 | 0 | 0 | 0 | 0 |
| Lỗi mức `err` mới (không tính các dòng đã biết ở 5.3, 5.6) | 0 | 1.651 dòng `connect_to … failed` (5.6 ghi 1.647 dòng ngày 04/11, chênh 4 dòng chưa đối chiếu); 28 dòng TLS/NTS của `chronyd` (đồng bộ giờ vẫn `yes`); vài dòng ACPI/SGX/nouveau của phần cứng | 17 dòng từ lần khởi động 13/11: 5 dòng `smartd` báo tự kiểm tra lỗi (17/11, đã biết ở 8.4c), 2 dòng thư báo của `smartd` không gửi được (thiếu `/usr/bin/mail`), còn lại ACPI/SGX/nouveau của phần cứng đã biết | 7 dòng, đều ACPI/SGX/nouveau của phần cứng đã biết; **0 lỗi đĩa** (lần chạy từ 30/11) | 0 |
| Yêu cầu API trong cửa sổ | 2.178 (03–06/11) | 2.184 (06–13/11) | 16.477 (05–20/11), trong đó 15.701 từ 13/11; cao nhất 7.801 ngày 18/11 (các đợt kiểm thử trên web thật) | 30.050 (03/11–03/12); 3.785 (01/12), 3.526 (02/12), 714 (03/12 đến 06:20 UTC) | Tham khảo để thấy xu hướng sử dụng |
| Mã 5xx (ngoài 501 do `HEAD`) | 0 | 0 | **25 mã 500** trong 3 đợt (17/11 08:57, 18/11 03:10, 19/11 06:55 UTC), đều ở `PUT sharedData/global`, `PUT userData` (1 `GET`): `BrokenPipeError` khi trình duyệt đã ngắt kết nối, xem 8.4d | **62 mã 500** + 1 mã 501 (`HEAD`) trong 30 ngày; **16 mới từ 30/11** (01/12 03:30 UTC: 9; 02/12 01:12 UTC: 7), cả hai đợt **trước** khi cài bản có sửa #106 (02/12 03:12 UTC). **Từ lúc cài đến lúc đo (khoảng 27 giờ): 0 mã 500**, xem 8.4h | 0 |
| Mã 403 mới | 0 từ 05/11 | 17 trong API (11 `PUT userData`, 6 `GET sharedData/global`); nginx có thêm 403 ở `/uploads/` ngày 12/11, trong đó `/uploads/.env`. Chưa điều tra | 126 trong cửa sổ 15 ngày; **109 mới sau T+7** (16/11: 16, 17/11: 29, 18/11: 62, 19/11: 1), chủ yếu `PUT userData` và `POST activities/append`, trùng giờ các đợt kiểm thử trên web thật; xem 8.4d | 15 mới từ 30/11 (01/12: 6, 02/12: 3, 03/12: 6): 10 `GET sharedData/global`, 4 `GET /api/files/submissions/…thu-T1…` (tệp thử T1 của việc 4 tuần 9), 1 `POST admin/import-students`; chưa điều tra 10 lượt đầu | Gần 0; điều tra nếu tăng |
| Mã 429 (bị giới hạn tần suất) | 0 | 0 | 7, đều `POST /api/auth/forgot` trong 18/11 15:39–15:47 UTC (thử luồng quên mật khẩu); giới hạn tần suất hoạt động đúng | 0 mới (vẫn là 7 lần ngày 18/11) | 0 (có nghĩa là có người dò mật khẩu) |
| `Traceback` / `MAIL-ERROR` trong nhật ký API | 0 | 0 | **50 dòng**, cùng 25 lần `BrokenPipeError` của các mã 500 ở trên; 0 `MAIL-ERROR` | **124 dòng** trong 30 ngày (+32 so với 30/11), cùng 16 lần `BrokenPipeError` của các mã 500 mới; 0 dòng từ 02/12 03:12 UTC | 0 |
| `cloudflared` kết nối lại (72 giờ / cửa sổ) | 23 / 72 giờ | 19 / 7 ngày (17 lần đăng ký lại thành công; cửa sổ dài hơn T0) | 97 / 15 ngày (59 lần đăng ký lại thành công), khoảng 6,5 lần/ngày, nhiều hơn T+7 (2,7 lần/ngày) | 26 / 17 từ 30/11 09:22 UTC (3,9 ngày, ≈ 6,7 lần/ngày, ngang T+15); cửa sổ 30 ngày: 204 / 144 | Tương đương; mỗi lần < vài giây, không có đợt kéo dài |
| Site từ ngoài (HTTP / thời gian) | 200 / 0,20 giây | 200 / 0,24 giây (script đo từ máy chủ); đo từ 4G ngày 11/11: 200 / 0,77 giây | 200 / 0,42 giây (đo từ máy chủ); từ máy cá nhân ngày 20/11: 200 / 0,53 giây | 200 / 0,25 giây (đo từ máy chủ); từ máy cá nhân của Thanh Vui: 20/20 lần 200, ≈ 0,44 giây (máy này cùng LAN 192.168.2.0/24 nên không phải đo độc lập bên ngoài) | 200 và < 1 giây |
| Ping 1.1.1.1 mất gói / trễ trung bình | 0% / ≈ 32–34 ms | 0% / 35,4 ms | 0% / **60,3 ms** (cao hơn T+7, vẫn dưới ngưỡng) | 0% / 30,7 ms | < 1% / < 100 ms |
| Lưu lượng card mạng (MB nhận/gửi từ lần khởi động) | 72,6 / 72,0 | 609,6 / 366,2 | 5.925,2 / 1.799,1 (từ 13/11; ngày 19/11 nhận 5,3 GiB do chép kho sách lên máy chủ) | 329,9 / 1.375,2 (từ 30/11 09:21); `vnstat`: 01/12 552 MiB, 02/12 915 MiB | Tham khảo; `vnstat` cho số theo ngày |
| SSH đăng nhập sai / nguồn lạ | 22 / 0 | 5 / 0 (5 lần sai đều từ chính máy chủ) | 5 / 0 (vẫn là 5 lần sai ngày 10/11 từ chính máy chủ; đăng nhập thành công chỉ từ `192.168.2.175` và chính máy chủ) | 28 sai trong 30 ngày (22 từ `192.168.2.175`, 6 từ chính máy chủ), **0 mới từ 30/11 09:22**; thành công chỉ từ `.175` và chính máy chủ | Không có nguồn ngoài `192.168.2.175` |
| Cổng đang lắng nghe | 22, 80, 8787 (nội bộ), 20241 (nội bộ) | 22, 80, 8787 (nội bộ), 20241 (nội bộ), 53 (nội bộ); không có cổng lạ | Như T+7; không có cổng lạ | 22, 80, 8787, 20241, 53 (như T+7; 8787, 20241, 53 chỉ nội bộ) | Không thêm cổng lạ |
| Toàn vẹn cơ sở dữ liệu | ok | ok | ok | ok | `ok` |
| Số bảng ghi `accounts` / `docs` / `chat` | 5 / 13 / 6 | 2.051 / 4.306 / 6 (tăng mạnh, xem 8.4a) | 1.031 / 2.481 / 6 (giảm do nạp lại dữ liệu mẫu 17/11: 982 sinh viên thay 2.051 tài khoản mẫu cũ) | 1.231 / 12.826 / 10 (`accounts` +200 so với 30/11, khớp việc nạp khóa 2022–2026 của PR115, ngoài kế hoạch; `docs` +510) | Tăng hợp lý theo việc sử dụng |
| Bản sao lưu tự động mới nhất / số bản | 06/11 06:34 UTC / 1 | 12/11 20:03 UTC / 8 bản | 19/11 20:01 UTC (12 giờ trước lúc đo) / 14 bản. **Không gồm kho sách `library/` (5,0 GB)**: mỗi bản chỉ 60 MB | 02/12 20:02 UTC (khoảng 10 giờ trước lúc đo) / 17 bản (đêm nào cũng có) | < 24 giờ / tăng dần đến 14 |
| Thử khôi phục (`studytask-restore-test.sh`) | Đạt (06/11) | Đạt (13/11): `accounts` 2.051, `docs` 4.306, `chat` 6, `contact_email` 2 khớp; 390 tệp tải lên | **Đạt (20/11)**: `accounts` 1.031, `docs` 2.481, `chat` 6, `contact_email` 3 khớp; 1.391 tệp tải lên | **Đạt (03/12)**: `integrity_check` ok; `accounts` 1.231, `docs` 12.826, `chat` 10, `contact_email` 3 khớp; 262/262 PDF khớp; tệp tải lên 1.446 trong bản sao lưu, 1.445 đang chạy (lệch 1 tệp, xem 8.4h) | Đạt: checksum khớp, `integrity_check: ok` |
| Ổ sao lưu `/mnt/backup` còn trống | 97 GB / 98 GB | 97 GB / 98 GB | 97 GB / 98 GB (dùng 243 MB) | 91 GB / 98 GB (dùng 1,9 GB) | > 20 GB |
| Gói chờ cập nhật / cần khởi động lại | 10 / không | 18 / có (cần khởi động lại) | 16 / không. Gồm nhân Linux `7.0.0-44` (cài xong phải khởi động lại), `cloudflared` 2026.11.1 và 5 gói phát hành theo đợt từ 17/11 | 6 / không (`cloudflared`, `git`, `git-man`, `jq`, `libjq1`, `libslang2`) | < 20; áp dụng bản vá bảo mật trong vòng 1 tuần |

### 8.4a. Ghi nhận mốc T+7 (13/11/2026)

Đo lúc 13/11/2026 01:19 UTC (08:19 giờ Việt Nam) bằng `deploy/health-check.sh "-7 days" --save` qua SSH; minh chứng ở [bang-chung/2026-11-13/health-check-T7.txt](bang-chung/2026-11-13/health-check-T7.txt). Thử khôi phục bằng `studytask-restore-test.sh`: **thành công**. Claude Code (AI) chạy lệnh theo yêu cầu của Trương Thanh Vui.

**Ổ đĩa (đọc lúc 01:2x UTC ngày 13/11, `sudo smartctl`, do Trương Thanh Vui chạy):**

- Tự đánh giá tổng thể vẫn là `PASSED`; nhật ký lỗi ATA ghi "No Errors Logged".
- **Tự kiểm tra ngắn (`smartctl -t short`) KHÔNG đạt:** `Completed: read failure`, còn 50%, `LBA_of_first_error` **705216**, tại 4.862 giờ chạy.
- So với T0: `Reported_Uncorrect` (187) tăng từ 1.650 lên **1.651**, `G-Sense_Error_Rate` (191) từ 3.682 lên **3.692**; cả hai vượt ngưỡng "không tăng". `Reallocated_Sector_Ct` (5) vẫn 2, `Current_Pending_Sector` (197) và `Offline_Uncorrectable` (198) vẫn 0, `Command_Timeout` (188) không đổi, `UDMA_CRC_Error_Count` (199) 0, nhiệt độ 32 °C.
- Chỉ số khác cần ghi: `Load_Cycle_Count` (193) **337.945** (ổ laptop thường được nhà sản xuất định mức khoảng 300.000 lần; chưa có mốc T0 để so), `Start_Stop_Count` 4.780, `Power_Cycle_Count` 4.355.

**Kết luận ở mốc T+7 cho ổ đĩa: CHƯA ĐẠT.** Có một lỗi đọc thật ở đầu ổ (LBA 705216) và 187 đã nhích tăng, kích hoạt dòng "SMART không `PASSED`... hoặc 187/188 tăng so với T0" ở mục 8.5: **chép bản sao lưu ra thiết bị khác ngay, chuẩn bị thay ổ**. Mức độ cần được hiểu thận trọng: chỉ số 5, 197, 198 chưa xấu đi và tổng thể vẫn `PASSED`, nên ổ chưa hỏng hẳn, nhưng đã có bằng chứng lỗi đọc.

**Hai việc cần nhóm quyết:**
1. Chép lại bản sao lưu ra ổ ngoài (lần chép 11/11 có 6 bản từ 06–10/11 và **không có** dữ liệu mô phỏng mới nạp ngày 11–12/11). Ổ sao lưu `/mnt/backup` của máy chủ nằm trên **cùng ổ vật lý**, nên nếu ổ hỏng thì mất cả bản sao đó.
2. Thay ổ hoặc không: dự án sinh viên không mua thiết bị mới, nên cần nhóm cân nhắc phương án (chuyển sang ổ có sẵn, hoặc chấp nhận rủi ro và ghi rõ). Chạy thêm tự kiểm tra dài (`sudo smartctl -t long /dev/sda`, nhiều giờ, nên chạy lúc ít người dùng) để biết phạm vi lỗi.

**Kết luận cho phần dịch vụ:** ổn định: không khởi động lại ngoài kế hoạch, không dịch vụ lỗi, không OOM, 5xx = 0, 429 = 0, cổng lắng nghe không đổi, `integrity_check` ok, sao lưu và thử khôi phục đạt.

**Máy chủ không chạy đúng `master`:** hash `studytask_api.py` trên máy chủ là `d26d2f72…`, còn `master` (đã gộp PR #51) là `35216086…`; 9 tệp giao diện (`app.js`, `index.html`, `GradeBook.js`, `Login.js`, `Admin.js`, `Directory.js`, `Reports.js`, `Schedule.js`, `Subjects.js`) cũng khác `master`. Máy chủ đang chạy mã triển khai ngày 12/11 (07:50–07:58 UTC) chưa có trên GitHub: Trương Thanh Vui cập nhật CSDL và sửa lỗi logic phát hiện được trên máy chủ, ngoài phạm vi báo cáo. Cần đưa các thay đổi đó lên GitHub qua PR để máy chủ và `master` giống nhau trở lại.

**Điểm cần theo dõi:**
- **Dữ liệu tăng mạnh:** `accounts` từ 5 lên 2.051, `docs` từ 13 lên 4.306, CSDL 126 MB, bản sao lưu 120 MB (T0 khoảng 3 MB). Có 1.976 tài khoản tên dạng `sv<số>`, khoảng 75 tài khoản giáo viên dạng `gv…<số>`, 80 lớp và 114 khóa đáp án: đây là dữ liệu mô phỏng nạp ngày 11–12/11. **Cần nhóm ghi lại ai nạp, vì sao, và mật khẩu của các tài khoản này**; nếu là mật khẩu dễ đoán trên trang công khai thì cần đổi hoặc xóa trước khi dùng thật.
- **RSS của API 67 MB**, vượt mức 2 lần T0 (60 MB), gắn với việc API khởi động lại 12/11 và CSDL lớn hơn. Theo dõi ở T+15.
- **403 mới:** 17 ở API; nginx có 403 ở `/uploads/` ngày 12/11, trong đó `/uploads/.env` trông như dò quét từ bên ngoài, đã bị từ chối. Chưa điều tra nguyên nhân.
- **Gói chờ cập nhật 18** (T0 10), gần ngưỡng 20, và máy cần khởi động lại. Áp dụng bản vá trong tuần theo 8.5.
- **Ổ gốc tăng khoảng 0,9 GB so với T0**, sát mức "không quá ~1 GB/tuần".

### 8.4b Cập nhật ngày 17/11/2026 (đối chiếu sau mốc T+7)

Số liệu ở mục 8.4 và 8.4a giữ nguyên làm bản ghi của ngày 13/11. Đo lại ngày 17/11 qua SSH chỉ đọc, chi tiết ở [biên bản 12](trien-khai-may-chu.md#12-doi-chieu-may-chu-2026-11-17), cho thấy các điểm sau thay đổi:

- **Máy chủ chạy đúng `master` từ 14/11** (API khởi động 14/11 02:51 UTC; hash `studytask_api.py` và các tệp chính trùng `b9e2663`), nên dòng "Máy chủ không chạy đúng `master`" không còn đúng từ ngày đó. Lúc đo còn thiếu [PR58] và bốn tệp giao diện ảnh đại diện chưa có trên GitHub. **Cập nhật cuối ngày 17/11:** máy chủ được cài lại từ nhánh của [PR61] (có [PR58] và ảnh đại diện), hash các tệp chính trùng `68e0d47`; từ lúc đó máy chủ **không trùng `master`** cho đến khi gộp [PR61] ([biên bản 12](trien-khai-may-chu.md#12-doi-chieu-may-chu-2026-11-17) mục 2b).
- **Đã cập nhật gói và khởi động lại** ngày 13/11 01:43–01:49 UTC (sau khi đo T+7): còn 5 gói chờ, không cần khởi động lại.
- **17 mã 403 đã điều tra:** 14 do một tab trình duyệt mất phiên ngày 09/11, 3 do script kiểm thử `smoke_live.py`; 403 ở `/uploads/` là lỗi quyền thư mục 750 (đã sửa 12/11) và các yêu cầu dò `/uploads/.env` từ bên ngoài. Không phải sự cố.
- **Đính chính:** "CSDL 126 MB" ở mục 8.4a là dung lượng cả thư mục dữ liệu (chủ yếu `uploads`). Cơ sở dữ liệu cùng WAL khoảng 10 MB (`db+wal: 9975 KB` trong tệp bằng chứng T+7), nay `studytask.db` 4,1 MB.
- **Bản sao lưu đã chép ra ổ ngoài G** ngày 17/11 06:12 UTC (12 bản, 8.362 tệp trùng SHA256, `integrity_check` ok; [biên bản 09](09-bien-ban-sao-luu-ra-o-ngoai-2026-11-11.md) mục 6), gồm cả dữ liệu nạp 12/11.
- **Ổ đĩa vẫn chưa đạt:** đã chạy `smartctl -t long` ngày 17/11, kết quả ở mục 8.4c dưới đây. Mốc T+15 đã đo ngày 20/11 (mục 8.4d).

### 8.4c Tự kiểm tra dài và đọc lại SMART ngày 17/11/2026 (việc 3 tuần 7)

Do Trương Thanh Vui chạy trên máy chủ bằng `sudo smartctl` (smartctl 7.5); ảnh chụp ở [bang-chung/2026-11-17](bang-chung/2026-11-17/). Nhóm đã quyết định chưa thay ổ vì kinh phí, chỉ thay khi SMART xấu thêm (sector chờ, 187/188 tiếp tục tăng, tự kiểm tra báo lỗi thêm).

**Chỉ số SMART (đọc 17/11, [ảnh](bang-chung/2026-11-17/smart-attributes.png)):** tự đánh giá tổng thể vẫn `PASSED`; ổ đã chạy 4.963 giờ.

| Chỉ số | T0 (06/11) | T+7 (13/11) | 17/11 | Nhận xét |
|---|---|---|---|---|
| 5 `Reallocated_Sector_Ct` | 2 | 2 | 2 | Không đổi |
| 187 `Reported_Uncorrect` | 1.650 | 1.651 | **1.651** | Không tăng thêm so với T+7 (vẫn +1 so với T0) |
| 188 `Command_Timeout` | 1.624 | 1.624 | 1.624 | Không đổi |
| 191 `G-Sense_Error_Rate` | 3.682 | 3.692 | 3.692 | Không tăng thêm so với T+7 |
| 193 `Load_Cycle_Count` | không có | 337.945 | **348.379** | +10.434 trong khoảng 4 ngày; đã vượt mức định mức thường gặp của ổ laptop (khoảng 300.000) |
| 196 `Reallocated_Event_Count` | | | 2 | |
| 197 `Current_Pending_Sector` | 0 | 0 | **0** | Chưa có sector chờ |
| 198 `Offline_Uncorrectable` | 0 | 0 | **0** | |
| 199 `UDMA_CRC_Error_Count` | 0 | 0 | 0 | Cáp ổn |
| 194 Nhiệt độ | | 32 °C | 32 °C | Tốt |

**Tự kiểm tra dài (`smartctl -t long`, [bắt đầu](bang-chung/2026-11-17/smart-long-bat-dau.png)):** ổ dự kiến cần 115 phút (xong sau 08:35:47 UTC). Nhật ký tự kiểm tra ([ảnh](bang-chung/2026-11-17/smart-selftest-log.png)) ghi:

| # | Loại | Kết quả | Còn lại | Giờ chạy của ổ | `LBA_of_first_error` |
|---|---|---|---|---|---|
| 1 | Extended offline (dài) | **`Completed: read failure`** | 90% | 4.963 | **705216** |
| 2 | Short offline (ngắn, 13/11) | `Completed: read failure` | 50% | 4.862 | **705216** |

Nhật ký lỗi ATA vẫn ghi "No Errors Logged".

**Nhận xét:**
- Lần kiểm tra dài **không chạy hết**: ổ dừng ngay ở lần đầu gặp lỗi và còn 90% chưa quét. Giờ chạy ghi nhận (4.963) trùng với số giờ ở bảng chỉ số, nghĩa là bài kiểm tra dừng ngay trong giờ vận hành đó. Vì vậy **chưa biết phạm vi lỗi**: phần ổ phía sau LBA 705216 chưa được kiểm tra, nên không thể kết luận "không có lỗi khác".
- Lỗi lặp lại **đúng cùng vị trí** (LBA 705216) như lần kiểm tra ngắn 13/11, nên không phải lỗi ngẫu nhiên ở chỗ mới. Tuy vậy 5, 197 và 198 vẫn không xấu đi (sector chưa bị ổ đánh dấu chờ hay dời). Bước quét chọn lọc bên dưới cho thấy vùng lỗi **không chỉ là một sector**.
- Theo ngưỡng nhóm đã chọn: sector chờ **chưa có** (197 = 0, 198 = 0); 187 và 188 **không tăng thêm** từ 13/11; còn "tự kiểm tra báo lỗi thêm" thì có **một lần báo lỗi nữa** (lần kiểm tra dài) và thêm một lần ở bước quét chọn lọc (xem dưới). Việc coi đây là "xấu thêm" hay không do nhóm quyết; báo cáo này không tự kết luận thay.

**Quét chọn lọc phần còn lại (`sudo smartctl -t select,705217-max /dev/sda`, cùng ngày 17/11, [ảnh](bang-chung/2026-11-17/smart-selective-log.png)):** quét từ LBA 705217 đến 976773167 (hết ổ). Kết quả:

| # | Loại | Kết quả | Còn lại | Giờ chạy của ổ | `LBA_of_first_error` |
|---|---|---|---|---|---|
| 1 | Selective offline | **`Completed: read failure`** | 70% | 4.965 | **705217** |
| 2 | Extended offline | `Completed: read failure` | 90% | 4.963 | 705216 |
| 3 | Short offline | `Completed: read failure` | 50% | 4.862 | 705216 |

Nhật ký chọn lọc ghi đoạn `705217–770752` ở trạng thái `Completed_read_failure [70% left]`. Mã trạng thái của ổ (`smartctl -c`) là 119: bài kiểm tra trước đã kết thúc với phần đọc bị lỗi.

- LBA báo lỗi là **705217, đúng sector liền sau 705216**, nên vùng không đọc được kéo dài **ít nhất hai sector liên tiếp** (705216 và 705217). Bài kiểm tra vẫn dừng ở lỗi đầu tiên nên chưa biết vùng lỗi dài bao nhiêu.
- Phần ổ từ khoảng LBA 770753 trở đi **vẫn chưa được kiểm tra** (bài dừng ở đoạn đầu, còn 70%).
- **Đọc lại SMART sau bước quét chọn lọc** (`sudo smartctl -H -A /dev/sda`, ổ chạy 4.965 giờ; ảnh chụp chưa có trong thư mục minh chứng): tổng thể vẫn `PASSED`; 5 = 2, 187 = 1.651, 188 = 1.624, 191 = 3.692, 196 = 2, 197 = 0, 198 = 0, 199 = 0, nhiệt độ 31 °C: **không chỉ số nào trong ngưỡng nhóm xấu thêm** so với 13/11. `Load_Cycle_Count` (193) 348.904. **Điểm mới:** `Multi_Zone_Error_Rate` (200) từ 0 lên **1** (giá trị chuẩn hóa 200, ngưỡng 051, chưa chạm ngưỡng); đây là lần đầu chỉ số này khác 0 trong các lần đọc của nhóm và nên được theo dõi cùng 187/188/197/198.

**Kết luận mục 8.4c: CHƯA ĐẠT, chưa thể kết luận ổ ổn.** Chưa có dấu hiệu lan rộng ở các chỉ số (5, 187, 188, 197, 198 không đổi đến lần đọc cuối; chỉ 200 nhích lên 1), nhưng có **vùng lỗi đọc nhiều sector liên tiếp** tại LBA 705216 trở đi, lặp lại ở cả ba lần kiểm tra, và phần lớn ổ chưa được quét. Bản sao lưu ngoài đã chép ngày 17/11 ([biên bản 09](09-bien-ban-sao-luu-ra-o-ngoai-2026-11-11.md) mục 6) là điểm an toàn hiện có. Việc nên làm: (1) xác định LBA 705216 thuộc phân vùng nào (`sudo fdisk -l /dev/sda`, `lsblk -f`) để biết lỗi nằm ở vùng đang dùng hay vùng trống; (2) nhóm ghi quyết định tiếp tục dùng ổ có điều kiện (theo dõi 187/188/197/198 hằng tuần, chép sao lưu ngoài hằng tuần) hoặc thay ổ; (3) nếu cần biết toàn bộ phạm vi lỗi, đọc quét cả ổ ở chế độ chỉ đọc vào giờ ít người dùng (`sudo badblocks -sv -b 4096 /dev/sda`, không ghi dữ liệu).

### 8.4d. Ghi nhận mốc T+15 (20/11/2026, việc 6 tuần 7)

Đo lúc **20/11/2026 08:34 UTC** (15:34 giờ Việt Nam), **sớm 1 ngày** so với lịch 21/11 ở mục 8.1, theo yêu cầu của Trương Thanh Vui; cửa sổ nhật ký `"-15 days"` (từ 05/11). Lệnh: `bash ~/health-check.sh "-15 days" --save` và `bash ~/setup/studytask-restore-test.sh` qua SSH (chỉ đọc; Claude Code chạy theo yêu cầu của Trương Thanh Vui), rồi đọc thêm nhật ký để tìm nguyên nhân các mã lỗi. SMART do Trương Thanh Vui chạy bằng `sudo`. Minh chứng ở [bang-chung/2026-11-20](bang-chung/2026-11-20/) (có `SHA256SUMS`):

- [health-check-T15.txt](bang-chung/2026-11-20/health-check-T15.txt): bản chép của `~/health-logs/2026-11-20.txt`, SHA256 trùng tệp trên máy chủ (`96b81e6f…`).
- [restore-test-T15.txt](bang-chung/2026-11-20/restore-test-T15.txt): thử khôi phục từ bản sao lưu 19/11 20:01 UTC.
- [dieu-tra-T15.txt](bang-chung/2026-11-20/dieu-tra-T15.txt): mã 500, `Traceback`, 401, 403, 429, gói chờ, lần khởi động lại nginx.
- [smart-T15.png](bang-chung/2026-11-20/smart-T15.png): `smartctl -H -A` và `-l selftest -l error`.

**Ổ đĩa:** tự đánh giá `PASSED`; 5 = 2, 187 = 1.651, 188 = 1.624, 191 = 3.692, 196 = 2, 197 = 0, 198 = 0, 199 = 0, 200 = 1, nhiệt độ 32 °C; nhật ký lỗi ATA "No Errors Logged"; nhật ký tự kiểm tra **không có lần mới** (vẫn 3 lần `read failure` tại LBA 705216/705217 ở 8.4a, 8.4c). So với lần đọc cuối ngày 17/11: **không chỉ số nào trong ngưỡng nhóm xấu thêm**. `Load_Cycle_Count` (193) lên 359.440 (+10.536 từ 17/11, khoảng 3.500 lần/ngày). Kết luận cho ổ vẫn như 8.4c: **chưa đạt**, vùng lỗi đọc tại LBA 705216 chưa được xử lý, nhóm chưa ghi quyết định thay hay dùng tiếp có điều kiện.

**Mã 500 và `Traceback` (25 mã, 50 dòng):** cả 25 lần đều là `BrokenPipeError`: trình duyệt đã đóng kết nối trong lúc API đang trả lời một lệnh lưu (`PUT sharedData/global` 17 lần, `PUT userData` 7 lần, 1 `GET`); API bắt lỗi rồi cố gửi mã 500 trên kết nối đã đóng nên ghi thêm một lỗi nữa. Ba đợt: 17/11 08:57 (4 phút sau lần cài 08:53), 18/11 03:10 (14 lần, trong buổi kiểm thử trên web thật) và 19/11 06:55 (đúng giây khởi động lại API khi cài kho sách). Đây không phải lỗi logic hay mất dữ liệu đã thấy, nhưng **API đang ghi lỗi do phía khách ngắt thành mã 500**; nên sửa để bỏ qua `BrokenPipeError`/`ConnectionResetError` khi gửi phản hồi, và kiểm tra lại các lần lưu `sharedData/global` trong ba đợt trên có được ghi đủ không.

**401 và 403:** 1.303 mã 401 ngày 17/11 (08h–17h UTC, khoảng 150 lần mỗi giờ) gần như đều là `GET /api/chat/status`: một tab trình duyệt còn giữ phiên cũ sau lần nạp lại dữ liệu 17/11 08:53 và hỏi trạng thái chat liên tục; không có dấu hiệu dò mật khẩu (`POST /api/auth/login` 401 chỉ 42 lần trong 15 ngày). 109 mã 403 mới sau T+7 trùng giờ các đợt kiểm thử V3/V4 trên web thật 16–18/11. Riêng 18/11 có 10 lần `POST activities/append` bị 403, trùng mô tả lỗi P1 của kiểm thử V4 (nhật ký đầy không ghi được hoạt động mới) đã sửa ở `226c761` trên `master`; **máy chủ hiện chạy nhánh thư viện sách (API `97305fcc…`, giao diện `v202611190655`) chưa có bản sửa này**, nên lỗi có thể vẫn còn trên máy chủ cho đến khi cài lại từ `master`.

**Điểm cần theo dõi:**
- **Kho sách 5,0 GB không có trong bản sao lưu** (mỗi bản 60 MB) và nằm trên ổ có vùng lỗi đọc. Bản gốc chỉ còn ở máy cá nhân (`E:\sach`).
- **RSS của API 73 MB**, vẫn vượt 2 lần T0 dù API mới chạy 1 ngày; lượng dữ liệu lớn hơn T0 nhiều nên chưa đủ để nói là rò rỉ. Cần đo lại sau vài ngày API chạy liên tục.
- **16 gói chờ**, gồm nhân Linux mới (cần khởi động lại sau khi cài) và `cloudflared`. Bản vá bảo mật nginx đã được `unattended-upgrades` tự cài 20/11 06:15 UTC.
- **Mạng kém hơn:** ping 60 ms (T+7 35 ms), `cloudflared` kết nối lại khoảng 6,5 lần/ngày (T+7 2,7 lần/ngày); trang vẫn trả 200 dưới 1 giây.
- **Máy chủ không trùng `master`** từ 19/11 02:41 UTC (xem biên bản việc 1 tuần 7).

### 8.4e. Ghi nhận sau mốc T+15 (22–23/11/2026)

**Máy chủ ngừng do cúp điện ngày 22/11/2026.** Nguyên nhân: điện lực cắt điện để bảo trì hệ thống, nhóm không thể can thiệp, chỉ ghi nhận. Số liệu đọc bằng SSH chỉ đọc ngày 22/11 và 23/11:

| Mục | Kết quả |
|---|---|
| Thời điểm mất điện | Nhật ký hệ thống dừng đột ngột lúc 22/11 01:00:31 UTC (08:00 giờ Việt Nam), không có bước tắt máy (`journalctl --list-boots`) |
| Thời điểm có điện lại | Máy tự khởi động lúc 07:33:10 UTC (14:33 giờ Việt Nam). **Ngừng khoảng 6 giờ 33 phút** |
| Hệ tệp | `fsck` khôi phục nhật ký hệ tệp (`recovering journal`) rồi báo `clean`; không có lỗi I/O |
| Dữ liệu | `integrity_check` ok; `accounts` 1.031, `docs` 2.564, `chat` 6 (22/11), khớp trước khi mất điện. Bản sao lưu đêm 22/11 20:02 UTC chạy bình thường |
| Dịch vụ sau khi có điện | 3 dịch vụ tự chạy lại, `active`; site 200; mã trên máy chủ trùng `master` `d8d0d63` (script kiểm chứng ĐẠT 22/11 08:55 UTC) |

Đây là lần khởi động lại ngoài kế hoạch đầu tiên kể từ T0, do nguyên nhân bên ngoài. Mất điện đột ngột cũng là rủi ro cho ổ đĩa đang có vùng lỗi (8.4c); máy chưa có UPS. Ở mốc T+30, điều kiện 1 của 8.6 ghi "không đạt, nguyên nhân bên ngoài (cúp điện bảo trì 22/11)".

**Cập nhật gói và khởi động lại có kế hoạch ngày 23/11/2026** (việc 11 tuần 8, chi tiết ở [biên bản 12](trien-khai-may-chu.md#12-doi-chieu-may-chu-2026-11-17) mục 3): `apt full-upgrade` 03:18–03:21 UTC, khởi động lại 03:22 UTC, nhân `7.0.0-44`, **0 gói chờ**; dịch vụ `active`, site 200.

**Sao lưu có PDF kho sách từ 23/11/2026** (việc 6 tuần 8, [PR80](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/80)). Trương Thanh Vui cài script mới từ `master` `4841cec` (SHA256 `studytask-backup.sh` `667a6edf…d101`, `studytask-restore-test.sh` `15fa7f07…753f`, khớp repo), chạy sao lưu thủ công và thử khôi phục. Kiểm tra lại bằng SSH chỉ đọc:

| Mục | Kết quả |
|---|---|
| Bản sao lưu | `2026-11-23_044156`, chạy 04:41:56–04:42:41 UTC (46 giây), thoát mã 0 |
| PDF kho sách | `so_sach_thu_vien: 262`, bằng số PDF đang chạy (262); không chép `library/removed` |
| Checksum | `SHA256SUMS` có 263 dòng (CSDL + 262 PDF), `sha256sum -c` đạt toàn bộ |
| Dung lượng | Bản này 1,5 GB (lần đầu chép đủ); các bản sau dùng liên kết cứng cho sách không đổi. Ổ sao lưu dùng 1,8 GB / 98 GB |
| Thử khôi phục | `kho sách: danh mục=262, thiếu hoặc sai kích thước=0`; `PDF kho sách: bản sao lưu=262 đang chạy=262`; `accounts` 1.031, `docs` 2.564, `chat` 6, `contact_email` 3, tệp tải lên 1.474 đều khớp; **THÀNH CÔNG** |
| Lịch tự động | Lần chạy tiếp theo 23/11 20:03 UTC (`studytask-backup.timer`) |

Kết luận phần sao lưu của việc 6 tuần 8: **đạt** (bản sao lưu có PDF, cách khôi phục ghi ở đầu `deploy/backup/studytask-backup.sh`). Điều kiện 5 của 8.6 từ nay bao gồm cả kho sách.

### 8.4f. Kiểm tra định kỳ ngày 30/11/2026 (trước mốc T+30)

Đo lúc **30/11/2026 02:24 UTC** (09:24 giờ Việt Nam), cửa sổ nhật ký `"-15 days"`, sau khi cập nhật máy chủ và xóa sách đã gỡ ([biên bản 16](trien-khai-may-chu.md#16-bien-ban-viec-1-tuan-9)). Đây là đợt kiểm tra theo [quy ước 02](../quy-uoc/quy-uoc.md#02-quy-uoc-viec-dinh-ky-khong-bao-cao-tuan) (S1, S2, S3, B1, B2, U3), **không thay cho mốc T+30**: cột T+30 và kết luận mốc đó vẫn đo khoảng 04/12. Claude Code (AI) chạy lệnh qua SSH theo yêu cầu của Trương Thanh Vui; phần cần `sudo` (SMART, tường lửa) do Trương Thanh Vui chạy. Minh chứng ở [bang-chung/2026-11-30](bang-chung/2026-11-30/) (có `SHA256SUMS`).

| Chỉ số | T+15 (20/11) | 30/11 | Nhận xét |
|---|---|---|---|
| Thời gian chạy / khởi động lại ngoài kế hoạch từ lần đo trước | 7 ngày 6 giờ / 0 | 6 ngày 23 giờ (từ 23/11) / **1** | Lần ngoài kế hoạch là cúp điện 22/11 (8.4e) |
| Load 15 phút / RAM / swap | 0,00 / 717 MiB / 0 | 0,01 / 738 MiB / 0 | Trong ngưỡng |
| RSS API / `cloudflared` / nginx (MB) | 73 / 43 / 33 | **79** / 42 / 32 | API vẫn trên ngưỡng 60 MB (API chạy từ 27/11) |
| Ổ gốc / inode | 5% (13,8 GB) / 1% | 4% (9,9 GB) / 1% | Giảm sau khi xóa 28 GB sách đã gỡ |
| Nhiệt độ CPU | 40 °C | 41 °C | Tốt |
| Dịch vụ tự khởi động lại / đơn vị lỗi | 0 / 0 | 0 / 0 | API khởi động lại 27/11 06:47 UTC do `unattended-upgrades` |
| Lỗi OOM / I/O / hệ tệp trong nhật ký nhân (lần chạy hiện tại) | 0 | **4 lỗi đọc đĩa** ngày 26/11 | Xem phần ổ đĩa |
| Yêu cầu API trong cửa sổ | 16.477 | 17.858 | Tham khảo |
| Mã 500 / dòng `Traceback` | 25 / 50 | **46 / 92** | 25 đã ghi ở 8.4d và **21 mới** (22/11: 1, 23/11: 14, 26/11: 6), đều `BrokenPipeError`; không có mã 500 từ 27/11. Chưa sửa (việc 5 tuần 9) |
| Mã 403 | 126 | 137 | Sau T+15: 20/11: 4, 24/11: 9, 27/11: 16; hai ngày sau trùng ngày thử web thật và triển khai, chưa điều tra thêm |
| Mã 429 | 7 | 7 | Vẫn là 7 lần ngày 18/11, không có mới |
| Mã 401 | | 1.599 | 1.493 là `GET /api/chat/status`; đăng nhập sai 30 lần |
| `cloudflared` kết nối lại / đăng ký lại (15 ngày) | 97 / 59 | 73 / 59 | Ít hơn T+15 |
| Site (từ máy chủ / từ máy cá nhân) | 200: 0,42 / 0,53 giây | 200: 0,22 / 0,41–0,70 giây | Một lần đo rời từ máy cá nhân 1,17 giây (không lưu tệp) |
| Ping 1.1.1.1 mất gói / trễ | 0% / 60,3 ms | 0% / 31,4 ms | Tốt |
| SSH đăng nhập sai / nguồn thành công | 5 / `.175`, máy chủ | 1 (từ chính máy chủ) / `.175`, máy chủ | Không có nguồn lạ |
| Cổng đang nghe | 22, 80, 8787, 20241, 53 | Như cũ | 8787, 20241, 53 chỉ nội bộ |
| CSDL: toàn vẹn / `accounts` / `docs` / `chat` | ok / 1.031 / 2.481 / 6 | ok / 1.031 / **12.316** / 6 | `docs` tăng nhiều so với T+15; chưa đối chiếu nguyên nhân (trong khoảng này có phần giả lập số liệu học kỳ 1, ngoài kế hoạch, [PR92](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/92)) |
| Sao lưu | Bản 19/11, 14 bản | Bản 29/11 20:01 UTC, 16 bản; đêm nào từ 23/11 cũng `OK` | Ổ sao lưu còn 96 GB |
| Thử khôi phục | Đạt | **Đạt**: checksum khớp, `integrity_check` ok, `accounts`, `docs`, `chat`, `contact_email` khớp, 1.445 tệp tải lên, 262 PDF | [restore-test](bang-chung/2026-11-30/restore-test-30-11.txt) |
| Gói chờ / cần khởi động lại | 16 / không | 2 (`cloudflared`, `libsqlite3-0`) / không | Chưa cài trong đợt này |

#### Ổ đĩa: xấu thêm so với T+15

Nhật ký hệ thống ([dia-loi-doc.txt](bang-chung/2026-11-30/dia-loi-doc.txt)):

- **26/11 18:43 UTC** (27/11 01:43 giờ Việt Nam): 4 lỗi đọc `Medium Error` (`AMNF`) tại sector **6860568** (3 lần) và **6884936** (1 lần), thuộc phân vùng `sda3` (LVM). Đây là vị trí mới, khác LBA 705216 đã biết. LBA 705216 nằm trong `sda2` (`/boot`).
- **Từ 26/11 18:53 UTC** `smartd` báo **`2 Currently unreadable (pending) sectors`**, lặp mỗi 30 phút (160 dòng đến lúc đo). Ở T+15 và 17/11, chỉ số 197 bằng 0.
- Cùng thời điểm, `smartd` ghi giá trị **chuẩn hóa** của 187 (28 → 24), 188 (31 → 28) và 196 (198 → 197) giảm, tức theo hướng xấu đi. Giá trị thô ở bảng SMART bên dưới.
- Lỗi đọc xảy ra lúc `snapd` đang áp bản cập nhật cho chính nó và báo thất bại, nên **có khả năng** vùng lỗi nằm trong tệp của `snapd`; chưa xác định được tệp.
- Còn có 3 lỗi **ghi** (`IDNF`) ngày 06/11 (1) và 21/11 (2), chưa được ghi nhận ở các lần đo trước.
- Dữ liệu của ứng dụng: thử khôi phục đạt, 262 PDF đang hiện khớp checksum, đọc thử 1.515 tệp (tải lên, web, API, CSDL) không lỗi (có thể một phần đọc từ bộ nhớ đệm).
- Cảnh báo của `smartd` **không đến được người quản trị**: máy chủ thiếu `/usr/bin/mail`. Lần đọc S2 hằng tuần (28/11) không có ghi nhận trong repo, nên cảnh báo đến đợt này mới được phát hiện.

**SMART (S2), đọc 30/11 02:39 UTC** bằng lệnh chỉ đọc do Trương Thanh Vui chạy và nhập mật khẩu `sudo`; kết quả ở [smart-ufw-30-11.txt](bang-chung/2026-11-30/smart-ufw-30-11.txt) (SHA256 trùng tệp trên máy chủ).

| Chỉ số (giá trị thô) | T0 (06/11) | T+15 (20/11) | 30/11 | Nhận xét |
|---|---|---|---|---|
| Tự đánh giá tổng thể | `PASSED` | `PASSED` | `PASSED` | Chưa phản ánh các lỗi bên dưới |
| 5 `Reallocated_Sector_Ct` | 2 | 2 | **3** | **Tăng, vượt ngưỡng** |
| 187 `Reported_Uncorrect` | 1.650 | 1.651 | **1.657** | **Tăng +6** so với T+15 |
| 188 `Command_Timeout` | 1.624 | 1.624 | **4.295.034.460** | Giá trị thô ghép ba số 16 bit (1 / 1 / 1.628); số đếm ở 16 bit thấp **tăng +4** |
| 191 `G-Sense_Error_Rate` | 3.682 | 3.692 | 3.692 | Không đổi |
| 193 `Load_Cycle_Count` | | 359.440 | **382.447** | +23.007 trong khoảng 10 ngày |
| 196 `Reallocated_Event_Count` | | 2 | **3** | Tăng |
| 197 `Current_Pending_Sector` | 0 | 0 | **2** | **Vượt ngưỡng 0** |
| 198 `Offline_Uncorrectable` | 0 | 0 | 0 | |
| 199 `UDMA_CRC_Error_Count` | 0 | 0 | 0 | |
| 200 `Multi_Zone_Error_Rate` | | 1 | 1 | Không đổi |
| 194 Nhiệt độ | 33 °C | 32 °C | 31 °C | Tốt |
| 9 `Power_On_Hours` | 4.699 | 5.037 | 5.264 | +227 giờ, khớp thời gian trôi qua trừ lúc mất điện |

Nhật ký lỗi ATA ghi "No Errors Logged". Nhật ký tự kiểm tra **không có lần mới** (vẫn 3 lần `read failure` ở 8.4a, 8.4c); mã thoát 128 của `smartctl` là do nhật ký đó có lỗi, không phải lệnh chạy hỏng. Đợt này chưa chạy tự kiểm tra mới, để không đọc thêm lên vùng lỗi trước khi chép sao lưu ra ngoài.

**Tường lửa (U3):** `ufw` đang `active`, 3 quy tắc như [biên bản 08](08-kiem-tra-cong-mang-tu-ngoai.md) mục 6: chặn `192.168.2.197` vào cổng 22; cổng 22 và 80 chỉ nhận từ `192.168.2.0/24`. **Không đổi.**

**Kết luận ổ đĩa: CHƯA ĐẠT, xấu thêm.** Bốn chỉ số 5, 187, 188, 197 cùng xấu đi so với T+15; đã chạm điều kiện nhóm đặt ra ở 8.4c để thay ổ (có sector chờ, 187/188 tiếp tục tăng). Theo 8.5 và quy ước 02 (S2), cần: (1) **chép bản sao lưu mới nhất ra thiết bị khác ngay** (gộp với việc 7 tuần 9); (2) báo nhóm; (3) nhóm quyết định thay ổ hay dùng tiếp có điều kiện, ghi vào mục này. Việc (1) **đã làm ngày 30/11**: bản `2026-11-29_200130` chép ra ổ ngoài G, trùng SHA256 1.715/1.715 tệp, thử khôi phục đạt ([biên bản 09](09-bien-ban-sao-luu-ra-o-ngoai-2026-11-11.md) mục 7). Việc (2) và (3) **chưa làm**; tải bản mới lên Google Drive (việc 7) cũng chưa làm. *Cập nhật cùng ngày: ổ đã được thay, xem 8.4g.*

#### Việc còn mở trước mốc T+30

- Điều kiện của giảng viên: sửa mã 500 `BrokenPipeError` (việc 5 tuần 9) **chưa xong**.
- Giám sát truy cập từ ngoài **chưa thấy ghi nhận nào trong repo**; cần có trước khoảng 04/12 để mốc T+30 có số liệu.

### 8.4g. Thay ổ cứng ngày 30/11/2026

Chi tiết, lệnh và minh chứng ở [kế hoạch và biên bản thay ổ](17-ke-hoach-thay-o-cung.md).

| Hạng mục | Kết quả |
|---|---|
| Quyết định (việc (3) ở 8.4f) | **Thay ổ**, do Trương Thanh Vui thực hiện, dùng ổ ngoài sẵn có Seagate ST500LT012. Ý kiến nhóm chưa được ghi trong repo |
| Thử ổ mới trước khi dùng | Đạt: ghi và đọc toàn bộ bề mặt 0 khối lỗi, tự kiểm tra dài đạt |
| Ổ cũ trong lúc chuyển | Xấu thêm: lỗi đọc ở hai sector mới 6886936, 6888944. Một tệp không đọc được (`snapd` bản 27710 đã tắt), thay bằng bản tải lại khớp SHA3-384 do Canonical công bố. Phù hợp với khả năng đã nêu ở 8.4f: vùng lỗi nằm trong tệp của `snapd` |
| Thời điểm chuyển | 09:21:36 UTC máy chủ khởi động từ ổ mới; web ngừng khoảng 8 phút (16:14–16:22 giờ Việt Nam) |
| Sau khi chuyển | Ba dịch vụ `active`, 0 đơn vị lỗi, không lỗi đĩa, mã khớp `master` `f53949b`, thử khôi phục đạt, dữ liệu khớp bản sao lưu lúc chốt |
| Nghiệm thu cần `sudo` (09:32 UTC) | Đạt: sao lưu đầu tiên trên ổ mới `2026-11-30_093205` và thử khôi phục thành công; `ufw` 3 quy tắc không đổi; `dpkg --verify` không dòng nào; 0 lỗi đĩa ([kết quả](bang-chung/2026-11-30/thay-o/nghiem-thu-sudo-0932.txt)) |
| SMART mốc mới (09:32 UTC) | `PASSED`; 5, 187, 196, 197, 198 bằng 0; 188 thô 657140220079 và 199 bằng 7 (không đổi); 193 = 30.980; 9 = 1.309 giờ; 34 °C |
| Thử trên web (khoảng 09:55 UTC) | Đạt theo Trương Thanh Vui ("Web chạy tốt"); API từ 09:22 không có mã 5xx ([số đếm](bang-chung/2026-11-30/thay-o/sau-chuyen-nhat-ky-web.txt)) |
| Kiểm tra lại 10:41–10:44 UTC | SMART không có chỉ số lỗi tăng (193 = 31.061); `e2fsck` trên bản chụp `/` không báo lỗi; sao lưu `2026-11-30_104423` và khôi phục thử đạt. Tự kiểm tra dài xong không lỗi (`smartd` ghi lúc 12:22 UTC) ([chi tiết](17-ke-hoach-thay-o-cung.md) mục 6) |
| Đọc lại 01/12 (00:52–01:20 UTC) | 5, 187, 196, 197, 198 bằng 0; 188 và 199 không đổi; 34 °C; sao lưu đêm `2026-11-30_200206` khớp 263/263 checksum; 0 đơn vị lỗi, 0 mã 5xx. **193 = 31.675, tăng khoảng 46 lần/giờ**: cần theo dõi ([số liệu](bang-chung/2026-11-30/thay-o/ktra3-smart-thuoc-tinh-0112.txt)) |

**Ghi cho mốc T+30:** từ 09:21 UTC ngày 30/11 số liệu ổ đĩa là của **ổ khác**, không so với T0, T+15. Hai lần khởi động ngày 30/11 (03:30 lắp ổ, 09:21 đổi ổ) là **có kế hoạch**. Ở T+30 so SMART với mốc mới trong bảng trên; 188 và 199 khác 0 từ trước khi dùng cho máy chủ, cần theo dõi xem có tăng không. Chỉ số 193 tăng nhanh, đo lại tốc độ ở T+30 ([biên bản thay ổ](17-ke-hoach-thay-o-cung.md) mục 6).

### 8.4h. Ghi nhận mốc T+30 (03/12/2026)

Đo lúc **03/12/2026 06:20 UTC** (13:20 giờ Việt Nam) bằng `deploy/health-check.sh "-30 days"` qua SSH, **sớm hơn ngày dự kiến 04/12 một ngày** (khung giờ khác mốc T0 là 09:30; nếu cần đúng ngày 04/12 thì chạy lại cùng lệnh). Claude Code (AI) chạy các lệnh chỉ đọc qua SSH theo yêu cầu của Trương Thanh Vui; phần cần `sudo` (SMART, tường lửa) do Trương Thanh Vui chạy và nhập mật khẩu. Minh chứng ở [bang-chung/2026-12-03-t30](bang-chung/2026-12-03-t30/) (có `SHA256SUMS`): [health-check-T30.txt](bang-chung/2026-12-03-t30/health-check-T30.txt), [smart-ufw-T30.txt](bang-chung/2026-12-03-t30/smart-ufw-T30.txt), [restore-test-T30.txt](bang-chung/2026-12-03-t30/restore-test-T30.txt), [so-lieu-bo-sung-T30.txt](bang-chung/2026-12-03-t30/so-lieu-bo-sung-T30.txt), [do-tu-ngoai-T30.txt](bang-chung/2026-12-03-t30/do-tu-ngoai-T30.txt). Tệp SMART trên máy chủ (`~/health-logs/sudo-2026-12-03.txt`) có SHA256 trùng bản lưu trong repo.

**Mã 500 (điều kiện của giảng viên: sửa trước T+30).** Bản sửa `BrokenPipeError` ([PR106](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/106), việc 5 tuần 9) được cài từ 02/12 03:12:56 UTC (commit `09b2518`; `c2d33fb` và `2f22752` ngày 01/12 chưa có bản sửa). Hai đợt mã 500 mới từ T+15 đều **trước** lúc đó:

| Đợt | Số mã 500 | Bản đang chạy |
|---|---|---|
| 01/12 03:30 UTC | 9 (`PUT sharedData/global`, `PUT userData`) | `c2d33fb`, không có bản sửa, vừa cài lúc 03:29 UTC |
| 02/12 01:12 UTC | 7 (cùng đường dẫn) | `2f22752`, không có bản sửa |
| Từ 02/12 03:12:54 UTC đến 03/12 06:25 UTC (khoảng 27 giờ) | **0**; 0 dòng `Traceback`/`BrokenPipe` | `09b2518` và các bản sau |

Mỗi đợt lỗi gói trong khoảng 1–2 giây, nên 27 giờ không có mã 500 **chưa đủ để khẳng định bản sửa chặn được mọi trường hợp**: lỗi vốn chỉ xuất hiện rời rạc (4 đợt trong 15 ngày trước đó). Có bộ kiểm thử `test_client_gone.py` chạy trong CI; số liệu thực tế cần theo dõi thêm ở các lần đo sau.

**RSS của API tăng.** 127 MB, so với 79 MB ngày 30/11 và 30 MB ở T0, dù tiến trình mới chạy khoảng 2 giờ (từ 03/12 04:17 UTC). Ba lần đọc cách nhau 20 giây không đổi (129.868 kB), nên trong lúc quan sát không có tăng đều. Nguyên nhân **chưa xác định**: có thể do CSDL lớn hơn (`docs` 12.826 so với 13 ở T0), chưa loại trừ rò rỉ. Cách kiểm tra: đo lại RSS sau vài ngày chạy liên tục mà không triển khai, rồi so với 127 MB.

**Ổ đĩa (ổ mới từ 30/11 09:21 UTC, không so với T0, T+15).** Đọc 03/12 06:23 UTC:

| Chỉ số (giá trị thô) | Mốc ổ mới 30/11 09:32 | 01/12 | T+30 (03/12) | Nhận xét |
|---|---|---|---|---|
| Tự đánh giá tổng thể | `PASSED` | `PASSED` | `PASSED` | |
| 5, 187, 196, 197, 198 | 0 | 0 | **0** | Không có sector hỏng, không có sector chờ |
| 188 `Command_Timeout` | 657.140.220.079 | không đổi | 657.140.220.079 | Không đổi |
| 199 `UDMA_CRC_Error_Count` | 7 | không đổi | 7 | Không đổi |
| 193 `Load_Cycle_Count` | 30.980 | 31.675 | **36.293** | Xem bên dưới |
| 194 Nhiệt độ | 34 °C | 34 °C | 35 °C | Tốt |
| 9 `Power_On_Hours` | 1.309 | | 1.377 | +68 giờ, khớp thời gian trôi qua |

Nhật ký lỗi ATA: "No Errors Logged". Nhật ký tự kiểm tra có 4 dòng, đều `Completed without error` (2 lần dài, 2 lần ngắn). Nhật ký nhân từ 30/11: 0 lỗi đọc/ghi đĩa.

**Chỉ số 193 tăng nhanh hơn, không chậm lại.** Từ 30/11 09:32 đến 03/12 06:23 (68,9 giờ) tăng 5.313, tức **≈ 77 lần/giờ (≈ 1.850 lần/ngày)**. Riêng đoạn từ 01/12 (≈ 01:06 UTC, 31.675) đến nay (53,3 giờ, +4.618) là **≈ 87 lần/giờ**, so với ≈ 46 lần/giờ đo ở 01/12 ([số liệu](bang-chung/2026-11-30/thay-o/ktra3-smart-thuoc-tinh-0112.txt)). Giá trị chuẩn hóa là 82 (ngưỡng 0). **Chưa tính** được ngày chạm ngưỡng vì chưa biết cách hãng quy đổi; chỉ ghi nhận xu hướng tăng tốc và đưa vào việc còn mở.

**Tường lửa (U3):** `ufw` `active`, 3 quy tắc như [biên bản 08](08-kiem-tra-cong-mang-tu-ngoai.md) mục 6 (chặn `192.168.2.197` vào cổng 22; cổng 22 và 80 chỉ nhận từ `192.168.2.0/24`). **Không đổi.**

**Thử khôi phục:** đạt, với bản `2026-12-02_200246` (đúng quy trình `studytask-restore-test.sh`, không động đến dữ liệu thật). Số tệp tải lên lệch 1 (1.446 trong bản sao lưu, 1.445 đang chạy): chênh nhỏ do khoảng thời gian giữa lúc sao lưu (02/12 20:02 UTC) và lúc đo, chưa đối chiếu tệp nào.

**Truy cập từ ngoài: giám sát đã đăng ký ngày 03/12, chưa có số liệu đủ dài.** Đến lúc đo SMART và khôi phục (06:20–06:26 UTC) chưa có dịch vụ kiểm tra HTTP bên ngoài nào (8.2 mục 6) và repo không có ghi nhận nào. Số đo thay thế khi đó là 20 lần gọi `https://sutdytask.io.vn/` từ máy cá nhân của Thanh Vui (20/20 trả 200, ≈ 0,44 giây), nhưng máy đó **cùng mạng LAN** với máy chủ nên không thay thế được giám sát độc lập và 20 mẫu không đủ để tính tỷ lệ 99%.

Sau đó, ngày 03/12 khoảng 06:30–06:35 UTC (13:30–13:35 giờ Việt Nam), Trương Thanh Vui đăng ký dịch vụ **UptimeRobot** (gói miễn phí): một monitor loại HTTP(s) cho `https://sutdytask.io.vn/`, kiểm tra mỗi **5 phút**. Ảnh chụp màn hình lúc đăng ký: `Up`, "Last 24 hours" 100% (mới chạy khoảng 1 phút, **chưa phải số liệu uptime**). Email thông báo từ UptimeRobot đã đến hộp thư của Thanh Vui lúc 13:36 giờ Việt Nam cùng ngày ("sutdytask.io.vn is up", điểm kiểm tra ở **châu Âu**, tức bên ngoài mạng LAN và bên ngoài Việt Nam); thư này xác nhận gửi thông báo hoạt động, chưa phải thông báo sự cố thật. Trang trạng thái công khai (xem được không cần đăng nhập, đã mở thử lúc 13:39 giờ Việt Nam, hiện "All systems Operational"): <https://stats.uptimerobot.com/dlgxipBe6x>. Tỷ lệ truy cập thành công theo điều kiện 4 chỉ đọc được khi giám sát đã chạy ít nhất vài ngày; ghi sau khi có số liệu.

#### Nguyên nhân các lượt 403 `GET sharedData/global` (việc 4 tuần 10, đọc 05/12/2026)

Nguồn: nhật ký nginx `access.log*` (có `User-Agent` và `Referer`, khác nhật ký API), đọc qua SSH không dùng `sudo` ([trích](bang-chung/2026-12-05/403-sharedData-nginx.txt)). Từ 30/11 đến 05/12 có **12** lượt, không phải 10: 2 lượt xảy ra sau lúc đo T+30.

| Nhóm | Số lượt | Dấu hiệu | Giải thích |
|---|---|---|---|
| Script kiểm thử | **10** (01/12: 3; 02/12: 3; 03/12 04:18: 4) | `User-Agent: StudyTask-smoke/1.0`, không `Referer`, không cookie | `tests/server/smoke_live.py` có ca "chưa đăng nhập không đọc được dữ liệu dùng chung" và chấp nhận 401 hoặc 403. Bốn trong số này sát các lần cài (01/12 03:29 và 06:36, 03/12 04:18); các lượt 02/12 (05:32, 07:36, 07:38) là lần chạy kiểm tra khác, chưa đối chiếu từng lần với phiên làm việc |
| Điện thoại mất phiên | 2 (03/12 11:16:45 iPhone; 11:45:44 Android) | Có `Referer`, trình duyệt di động | Trang tải với `/api/auth/me` trả 200 nhưng **không còn phiên hợp lệ**: cùng giây, các lệnh đọc `settings`, `financeConfig`, `graduationApps`, `tuition` và ghi `userData` đều 403, `chat/status` và `events` 401. Lượt iPhone kết thúc bằng `POST /api/auth/logout` sau 5 giây. Trùng ngày thử trên điện thoại thật của việc 12 tuần 8 (tài khoản thử, đăng xuất rồi đăng nhập lại) |

Cả hai nhóm đúng thiết kế: `sharedData` cho đọc khi đã đăng nhập (`can('read', 'sharedData', …)` trả `signed`), người chưa đăng nhập nhận 403. Không có lượt nào của người dùng đang đăng nhập bị từ chối, và **không liên quan phân quyền đọc theo môn** ([D3] mục 7): bản đọc theo môn chỉ lọc nội dung trả về (`project_shared`), không trả 403. Cùng cơ chế với 14 lượt 403 của một tab mất phiên ngày 09/11 (8.4b).

Hai điểm cần nêu thẳng: (1) **không sửa mã**, nên không có PR sửa kèm ca kiểm thử; (2) với hai lượt điện thoại, chỉ chứng minh được là phiên không hợp lệ lúc tải trang, **chưa biết vì sao** (phiên hết hạn, hay cookie bị xóa, hay mở tab ẩn danh còn dữ liệu cục bộ). Nhật ký nginx không ghi tài khoản. Việc giao diện vẫn gửi các lệnh đọc và ghi khi `auth/me` không trả người dùng là hành vi của giao diện, ghi nhận ở đây, chưa đánh giá thành lỗi. Lượt 24/11 và 27/11 (7 lượt, trình duyệt Windows) trước 30/11 chưa xác minh.

**Gợi ý để lần sau truy vết nhanh:** `smoke_live.py` đã tự khai `StudyTask-smoke/1.0` nên lọc được. Nếu muốn phân biệt hẳn "chưa đăng nhập" với "phiên hết hạn", cần ghi `uid` hoặc lý do từ chối vào nhật ký API (chưa làm).

#### Cập nhật 8 gói chờ (việc 13 tuần 10, 05/12/2026)

Trương Thanh Vui chạy `~/nang-cap-goi.sh` lúc **05/12 01:58–01:59 UTC** (08:58 giờ Việt Nam, sáng thứ Bảy). Kết quả đầy đủ: [nang-cap-8-goi-0512.txt](bang-chung/2026-12-05/nang-cap-8-goi-0512.txt). Kế hoạch ghi 6 gói, lúc nâng cấp thực tế có **8** (thêm hai gói so với kế hoạch).

| Mục | Kết quả |
|---|---|
| Trước khi nâng cấp | 8 gói chờ; 3 dịch vụ `active`; web 200; API băm `9ddac62c88b615c7`. Bản sao lưu mới `2026-12-05_015816` thành công |
| Gói đã nâng | `cloudflared` 2026.11.1 → 2026.12.0; `libdrm-common`, `libdrm2`, `libdrm-amdgpu1` 2.4.131 → 2.4.134; `qemu-system-common`, `qemu-system-data`, `qemu-system-x86`, `ubuntu-virt` 10.2.1 `ubuntu3.3` → `ubuntu3.4` |
| Sau khi nâng cấp | **0 gói chờ**; 3 dịch vụ `active`; web 200, `/api/auth/me` 200 (ba lần liên tiếp); API vẫn băm `9ddac62c88b615c7` (API không đổi, không khởi động lại); 0 mã 5xx và 0 `Traceback` trong 3 phút sau; không có `reboot-required`; nhân `7.0.0-44` đúng bản mong đợi |
| Gián đoạn | Chỉ khi khởi động lại `cloudflared`: dừng 01:59:01, đăng ký lại kết nối tunnel 01:59:02, **khoảng 1–2 giây**. Một yêu cầu đang xử lý lúc đó bị hủy (`stream canceled by remote`) |
| Bản cũ để quay lại | `~/cloudflared-2026.11.1.bak` trên máy chủ (chưa dùng) |

Điều kiện của việc 13 ("không còn gói chờ; web chạy bình thường sau khi cài") **đạt**. Còn một ghi chú: `needrestart` báo 7 dịch vụ cần khởi động lại để dùng thư viện mới nhất: `cloudflared` (đã khởi động lại bằng tay), `fwupd` và `dbus`, `getty@tty1`, `networkd-dispatcher`, `systemd-logind`, `unattended-upgrades` bị hoãn có chủ ý. Chưa khởi động lại các dịch vụ hệ thống đó (khởi động lại `dbus` và `logind` có thể ảnh hưởng phiên đăng nhập), nên chúng sẽ dùng thư viện mới sau lần khởi động lại máy kế tiếp. Chưa xác minh `fwupd` đã dùng bản mới.

#### Việc còn mở sau mốc T+30

- **Giám sát truy cập từ ngoài** (điều kiện của giảng viên: có sẵn ở T+30, không dời tiếp): **đã đăng ký ngày 03/12** (UptimeRobot, 5 phút/lần). **Cập nhật 10/12: 100% trong 7 ngày, 0 sự cố (8.4i).** Ghi chú ban đầu: chưa có tỷ lệ uptime. Trang trạng thái công khai đã tạo (địa chỉ ở trên). Việc còn lại: sau ít nhất 3 đến 7 ngày đọc tỷ lệ uptime và ghi vào điều kiện 4 ở 8.6. Thông báo email đã kiểm tra, gửi được.
- Đo lại RSS của API sau vài ngày chạy liên tục để xem có tăng đều không.
- Theo dõi chỉ số 193: **đã đọc lại 10/12, ổn định ≈ 77 lần/giờ (8.4i)**; tiếp tục đọc theo quy ước 02 (S2).
- Theo dõi mã 500 thêm vài ngày để xác nhận bản sửa #106: **đến 10/12 khoảng 7,9 ngày không có (8.4i)**.
- Gói chờ: **đã nâng 8 gói ngày 05/12**, còn 0 gói chờ (xem trên). Chưa khởi động lại 5 dịch vụ hệ thống mà `needrestart` hoãn.
- 10 lượt `GET sharedData/global` trả 403 từ 30/11: **đã điều tra ngày 05/12**, xem "Nguyên nhân các lượt 403" ngay dưới. Cả 10 lượt do script kiểm thử, không phải lỗi mã.

### 8.4i. Đóng mốc T+30 (10/12/2026, việc tuần 10)

Đọc lúc **10/12/2026 02:30–02:35 UTC** (09:30 giờ Việt Nam) để đóng các việc còn mở sau mốc T+30 (8.4h). Claude Code (AI) chạy lệnh chỉ đọc qua SSH theo yêu cầu của Trương Thanh Vui; phần cần `sudo` (SMART, cài cảnh báo `smartd`) do Trương Thanh Vui chạy và nhập mật khẩu. Minh chứng ở [bang-chung/2026-12-10](bang-chung/2026-12-10/): [smart-193-2026-12-10-0232.txt](bang-chung/2026-12-10/smart-193-2026-12-10-0232.txt) và [uptime-api-doc-lai-1012.txt](bang-chung/2026-12-10/uptime-api-doc-lai-1012.txt).

**Giám sát từ ngoài (điều kiện 4).** UptimeRobot (HTTP(s), 5 phút/lần, chạy từ 03/12 khoảng 06:30 UTC): **100% trong 24 giờ, 7 ngày và 30 ngày, 0 sự cố, 0 phút ngừng**; bảng điều khiển ghi "Up" liên tục 6 ngày 19 giờ 57 phút (ảnh chụp của Trương Thanh Vui, không lưu trong repo), trang công khai <https://stats.uptimerobot.com/dlgxipBe6x> cùng số liệu và không có sự kiện nào. Thời gian phản hồi trung bình khoảng 0,82–0,9 giây, lớn nhất 1,77 giây. Số liệu **mới dài khoảng 6,8 ngày** (monitor chưa chạy đủ 30 ngày, nên "30 ngày" chỉ là 6,8 ngày đã có); điểm kiểm tra ở châu Âu. Đủ để kết luận điều kiện 4 **đạt** cho khoảng này, cần ghi lại nếu có sự cố về sau.

**Chỉ số 193 `Load_Cycle_Count` (tốc độ).** Ổ `PASSED`; 5, 187, 196, 197, 198 đều **0**; 188 (657.140.220.079) và 199 (7) **không đổi**; 9 = 1.542 giờ; nhiệt độ 36 °C.

| Thời điểm (UTC) | Power_On_Hours | 193 thô | 193 chuẩn hóa | Tốc độ so với mốc trước |
|---|---|---|---|---|
| 30/11 09:32 (ổ mới) | 1.309 | 30.980 | | |
| 03/12 06:23 | 1.377 | 36.293 | 82 | ≈ 77 lần/giờ (8.4h) |
| **10/12 02:32** | **1.542** | **48.987** | **76** | **+12.694 trong 164,2 giờ = ≈ 77 lần/giờ (≈ 1.860 lần/ngày)** |

Từ lúc lắp ổ (30/11 09:32) đến nay: +18.007 trong 233 giờ, **≈ 77 lần/giờ**. Tốc độ vì vậy **ổn định quanh 77 lần/giờ**, không tăng tiếp so với 03/12; mức ≈ 87 lần/giờ ở đoạn 01–03/12 là dao động ngắn hạn. Giá trị chuẩn hóa giảm 82 → 76 (6 điểm cho 12.694 lần, khoảng 2.100 lần mỗi điểm). Nếu hãng quy đổi tuyến tính và tốc độ giữ nguyên, giá trị chuẩn hóa chạm ngưỡng 0 sau khoảng 160.000 lần nữa, tức **gần 3 tháng**; đây chỉ là **ước lượng thô**, hãng không công bố cách quy đổi, và thuộc tính này loại `Old_age` nên chạm ngưỡng không tự báo hỏng ổ. Nguyên nhân đỗ đầu đọc nhiều lần chưa xác định (thường do chế độ tiết kiệm điện của ổ laptop); chưa thử đổi cài đặt `hdparm -B`/APM, vì sửa cấu hình ổ cần cân nhắc riêng.

**Tự kiểm tra dài (chạy thêm ngày 10/12).** Trương Thanh Vui chạy `smartctl -t long /dev/sda` lúc khoảng 02:37 UTC (dự kiến xong 04:20 UTC, 103 phút; `smartd` ghi "10% remaining" lúc 04:04); đọc kết quả lúc **04:29 UTC** ([smart-long-2026-12-10.txt](bang-chung/2026-12-10/smart-long-2026-12-10.txt)): tự đánh giá `PASSED`; nhật ký tự kiểm tra dòng 1 **`Extended offline: Completed without error`** (lúc 1.543 giờ chạy); nhật ký lỗi ATA "No Errors Logged"; 5, 187, 197, 198 đều 0; 199 = 7 (không đổi). Cả 3 lần tự kiểm tra dài của ổ mới (1.307, 1.311, 1.543 giờ) và 2 lần ngắn đều không lỗi. Bề mặt đĩa đọc hết không lỗi, **không còn vùng đọc lỗi như ổ cũ**. Trong lúc quét, nhiệt độ ổ lên tới 43 °C (36 °C lúc bình thường), trong giới hạn; 193 tăng thêm 41 (48.987 → 49.028) trong khoảng 2 giờ, phù hợp tốc độ đã nêu.

**Mã 500 và `Traceback`.** Từ 03/12 06:25 đến 10/12 02:32 UTC (khoảng 6,8 ngày) nhật ký API có **0 dòng `Traceback`/`BrokenPipe`**; dòng gần nhất là 01/12 03:30:17 (trước bản sửa #106). Cộng với 27 giờ ở 8.4h, bản sửa chạy khoảng **7,9 ngày không có `BrokenPipeError`** (từ 02/12 03:12 UTC). Các tệp `access.log*` của nginx hiện có (từ 26/11) không có dòng nào mã 5xx.

**RSS của API (đo lại 10/12, việc 6 tuần 10).** Kế hoạch yêu cầu đo sau vài ngày không triển khai; **không làm được đúng yêu cầu** vì API khởi động lại ngày 09/12 06:34 UTC (**đính chính 14/12:** không phải do cài `c678eb2`, bản này cài lúc 03:45; 06:34 là cập nhật tự động `unattended-upgrades` nâng `libc6`, hệ thống khởi động lại các dịch vụ), nên chỉ đo được tiến trình có tuổi 20–22 giờ. Hai lần đo cùng một tiến trình: **93.460 kB lúc 02:30 UTC và 146.576 kB lúc 04:58 UTC** (đỉnh `VmHWM` 172.340 kB; ba lần đo cách nhau 20 giây không đổi). RSS vì vậy **không đứng yên**: tăng 53 MB trong khoảng 2,5 giờ, đúng lúc lưu lượng cao (nginx ghi 459 và 705 yêu cầu ở giờ 02 và 03 UTC). Mỗi lần đọc `GET /api/doc/sharedData/global` trả về khoảng **3,74–3,83 MB** (cơ sở dữ liệu có 12.826 tài liệu, so với 13 ở T0), nhiều lần trong ngày 09/12. **Giả thuyết hợp lý nhưng chưa kiểm chứng:** RSS tăng theo tải và kích thước tài liệu dùng chung, Python giữ lại bộ nhớ đã cấp phát; chưa chứng minh được rò rỉ, cũng chưa loại trừ. Các mốc trước: 30 MB (T0), 67, 73, 76 (30/11), 127 MB (03/12, sau 2 giờ chạy). **Kết luận:** vẫn trên ngưỡng 60 MB (146 MB, đỉnh 172 MB), điều kiện 3 **chưa đạt**; nếu cần xác định có rò rỉ hay không thì đo RSS theo thời gian trong vài ngày không triển khai, hoặc giảm kích thước `sharedData/global`. Số liệu ở [uptime-api-doc-lai-1012.txt](bang-chung/2026-12-10/uptime-api-doc-lai-1012.txt).

**Cảnh báo `smartd` (chọn và cài ngày 10/12).** Máy chủ thiếu `/usr/bin/mail` nên `run.d/10mail` của `smartmontools` không gửi được. Đã chọn **gửi email qua Gmail SMTP, dùng lại cấu hình thư của StudyTask** (`/var/lib/studytask/mail.json`): thêm tập lệnh [`05studytask-mail`](../../deploy/smartd/05studytask-mail) vào `/etc/smartmontools/run.d/`, chạy cùng đường `smartd-runner` (`run-parts`) nên **không đổi `smartd.conf`** và không cài gói mới. Người nhận mặc định là tài khoản gửi trong `mail.json`; đổi bằng tệp `/etc/studytask-smart-alert.to`. Cài bằng [`cai-canh-bao-smartd.sh`](../../deploy/smartd/cai-canh-bao-smartd.sh). Gửi thử qua `run-parts` trả mã thoát 0; **Trương Thanh Vui xác nhận thư thử "[studytask] THU NGHIEM canh bao smartd" đã đến hộp thư ở Hộp thư đến lúc 09:32 giờ Việt Nam (02:32 UTC) ngày 10/12** (ảnh chụp không lưu trong repo). `10mail` vẫn còn và vẫn báo lỗi thiếu `/usr/bin/mail` mỗi lần cảnh báo (vô hại). Cảnh báo chỉ đi khi `smartd` phát hiện sự cố mới; hiện ổ sạch lỗi nên sẽ không có thư tự nhiên.

**Sao lưu.** Bản `2026-12-10_023119` tạo lúc 02:31 UTC (1,5 GB, `integrity_check` = ok), đã chép về `D:\backup server\studytask-tu-may-chu-2026-12-10` trên máy của Trương Thanh Vui và kiểm lại `SHA256SUMS`: **263/263 tệp khớp**. Đây là bản sao ngoài ổ máy chủ; chưa thử khôi phục lại từ bản này (lần thử khôi phục gần nhất 03/12, đạt). Thư mục chứa mật khẩu ứng dụng email và hash mật khẩu, không đưa lên git.

### 8.4j. RSS của API: có rò rỉ bộ nhớ không (14/12/2026, việc 5 tuần 11)

**Kết luận: trong các phép đo này không thấy rò rỉ bộ nhớ.** RSS tăng theo **số luồng đọc `sharedData/global` đồng thời** vì bộ cấp phát bộ nhớ (glibc) giữ lại phần đã giải phóng; lặp lại cùng một tải thì đỉnh không tăng thêm. Đã **sửa** (mục 8, 9): trên API thử, sau các đợt tải RSS đứng ở khoảng **58 MB** (trước 130–173 MB), đỉnh 112 MB (trước 545 MB), dưới ngưỡng 60 MB trừ sau đợt 100 người dùng ảo (62 MB). Bản sửa **chưa cài lên máy chủ**, nên điều kiện 3 mốc T+30 **chưa được xác nhận đạt trên máy chủ thật**.

Đo trên máy chủ, Claude Code (AI) chạy theo yêu cầu của Trương Thanh Vui. Vì nhóm không mời được nhiều người truy cập cùng lúc, tải được **giả lập**. Minh chứng: [bang-chung/2026-12-14](bang-chung/2026-12-14/).

**1. API thật, không triển khai.** Chạy liên tục 09/12 06:34 → 14/12 01:13 UTC (4,8 ngày): 93 MB (10/12 02:30), 146 MB (10/12 04:58), 112 MB (14/12 01:10); đỉnh 172 MB ngày 10/12, 174 MB ngày 14/12. Sau khi cài `dfed7fe` (14/12 01:13), RSS lúc mới chạy 37 MB, 48 MB lúc 02:00 (đỉnh 64 MB), khi chưa có nhiều người dùng. Từ 14/12, `cron` ghi RSS mỗi 10 phút vào `~/health-logs/rss.csv`.

**2. Cách giả lập.** Một API thứ hai (cổng 8788, chỉ nghe nội bộ, cùng mã `dfed7fe`) chạy trên **bản sao CSDL**, không có cấu hình email; mật khẩu thử đặt riêng trong bản sao. Người dùng ảo (`scripts/loadtest_studytask.py`, tỉ lệ giáo viên mặc định, nghỉ trung bình 3 giây giữa các thao tác) đăng nhập, tải dữ liệu, làm trắc nghiệm, đăng xuất. Máy phát tải chạy cùng máy chủ (ưu tiên thấp), không qua nginx và Cloudflare. API thật và web không nhận yêu cầu ghi nào; trong lúc thử, API thật phản hồi lâu nhất 2,5 ms, RSS 48 MB không đổi, RAM còn trống ít nhất 5,7 GB. Bản sao CSDL đã xóa sau khi đo.

**3. Đọc `sharedData/global` so với yêu cầu nhẹ** (RSS đo sau 20 giây nghỉ):

| Pha | Yêu cầu | Đồng thời | Cỡ trả về | RSS sau pha |
|---|---|---|---|---|
| Khởi động | | | | 36 MB |
| `GET /api/auth/me` | 400 | 20 | < 1 KB | 36 MB |
| Sinh viên đọc dữ liệu chung | 200 | 1 | 83 KB | 76 MB |
| Sinh viên đọc dữ liệu chung | 200 | 20 | 83 KB | **272 MB** |
| Lặp lại y hệt | 200 | 20 | 83 KB | 272 MB (không tăng) |

**4. Tải giả lập** (mỗi đợt khoảng 3 phút, RSS đo sau 20 giây nghỉ):

| Đợt | Người dùng ảo | Yêu cầu | Lỗi | p95 | RSS đỉnh trong đợt | RSS sau đợt |
|---|---|---|---|---|---|---|
| B-20 | 20 | 2.170 | 0 | 224 ms | 331 MB | 144 MB |
| B-50 | 50 | 4.995 | 0 | 584 ms | 516 MB | 170 MB |
| B-100 | 100 | 5.874 | 0 | **2.197 ms** | 542 MB | 132 MB |
| C1 | 50 | 5.095 | 0 | 441 ms | 516 MB | 137 MB |
| C2 | 50 | 5.084 | 0 | 423 ms | 515 MB | 133 MB |
| C3 | 50 | 5.080 | 0 | 444 ms | 511 MB | 154 MB |
| C4 | 50 | 5.079 | 0 | 441 ms | 512 MB | 173 MB |
| C5 | 50 | 5.118 | 0 | 423 ms | 512 MB | 158 MB |
| C6 | 50 | 5.114 | 0 | 408 ms | 516 MB | 169 MB |

Sáu đợt C giống nhau: đỉnh đứng ở 511–516 MB, RSS sau đợt dao động 133–173 MB, không tăng đều. Sau 5 phút nghỉ còn 169 MB.

**5. Tài khoản nhân viên** (nhận bản đầy đủ 3,7 MB):

| Yêu cầu | Đồng thời | p95 | RSS sau pha |
|---|---|---|---|
| 50 | 1 | 118 ms | 162 MB |
| 100 | 5 | 558 ms | 193 MB |
| 100 | 10 | 1.125 ms | 245 MB |
| 100 (lặp lại) | 10 | 1.116 ms | 245 MB (không tăng) |

**6. Nguyên nhân.** Mỗi lần `GET sharedData/global`, API đọc và phân tích cả tài liệu chung (khoảng 3,8 MB, khoảng 17 MB sau khi thành đối tượng Python) rồi mới lọc theo quyền, kể cả khi sinh viên chỉ nhận 83 KB. API xử lý các yêu cầu **lần lượt** (khóa chung `_lock` trong `dispatch`), nên không phải nhiều bản dữ liệu cùng được xử lý; nhưng mỗi kết nối chạy trên một luồng riêng, glibc cấp vùng nhớ riêng cho các luồng đồng thời (mặc định tới 32 vùng trên máy 4 lõi) và mỗi vùng giữ lại phần đã giải phóng. Vì vậy RSS tăng theo số luồng đọc đồng thời. Mục 8 kiểm chứng điều này.

**7. Đo trên web thật** (14/12, chỉ đọc, script [tai_chi_doc_web.py](../../scripts/van-hanh/tai_chi_doc_web.py)).

*Không đăng nhập* (trang chủ, tệp giao diện, `/api/auth/me`): 5, 10, 20 luồng qua Cloudflare có 310, 617, 1.255 yêu cầu, p95 253, 277, 209 ms, 0 lỗi; đi thẳng nginx trong mạng LAN p95 32, 35, 39 ms. RSS API đứng ở 47 MB ([khách](bang-chung/2026-12-14/web-that-khach.txt), [LAN](bang-chung/2026-12-14/web-lan-khach.txt), [máy chủ](bang-chung/2026-12-14/web-that-may-chu.csv)).

*Đăng nhập tài khoản giảng viên* (Trương Thanh Vui tự nhập mật khẩu và chạy; mỗi lần đọc trả 3,74 MB; mỗi đợt 40 giây):

| Luồng | Lượt đọc | Lỗi | p50 | p95 | RSS API thật |
|---|---|---|---|---|---|
| 1 | 18 | 0 | 1,0 s | 3,7 s | không lấy mẫu |
| 5 | 85 | 0 | 1,4 s | 2,3 s | 111 MB |
| 10 | 135 | 0 | 2,1 s | 3,5 s | 154 MB |
| 20 | 137 | 0 | 5,3 s | **7,0 s** | 248 MB |

RSS lấy từ [web-that-may-chu-dang-nhap.csv](bang-chung/2026-12-14/web-that-may-chu-dang-nhap.csv) (đo mỗi 2 giây từ 03:24:38; trước khi chạy 47 MB; đỉnh 258.088 kB theo `rss.csv`, sau đợt không giảm); kết quả script chép từ ảnh chụp cửa sổ PowerShell ([web-that-dang-nhap.txt](bang-chung/2026-12-14/web-that-dang-nhap.txt)). Ở 20 luồng script tự dừng vì p95 quá 5 giây. Số lượt đọc không tăng từ 10 lên 20 luồng (khoảng 13 MB/giây) trong khi máy chủ rảnh CPU (load ≤ 1,8, một phần do vòng thử ở mục 9 chạy song song) và còn hơn 6 GB RAM: **nghẽn ở đường truyền Internet của mạng nhà** (máy đo cùng mạng với máy chủ nên không tách được chiều lên hay xuống). nginx bật `gzip` nhưng mặc định không nén JSON; nén bản sao lưu của tài liệu chung cho 377 KB thay vì 3,72 MB. Đã thêm cấu hình nén JSON vào [nginx-studytask.conf](../../deploy/nginx-studytask.conf), **chưa cài, chưa đo lại**.

**8. So sánh cách giảm RSS** (API thử, cùng tải cho mọi cách, mỗi cách đo một lần; dữ liệu trả về giống nhau theo mã băm; [log](bang-chung/2026-12-14/so_sanh-log.txt)):

| Cách chạy | RSS đỉnh | RSS sau đọc 20 luồng | p95 tải 50 người |
|---|---|---|---|
| Hiện tại | 496 MB | 272 MB | 858 ms |
| `MALLOC_ARENA_MAX=2` | 108 MB | 78 MB | 399 ms |
| Thêm `MALLOC_TRIM_THRESHOLD_` và `MALLOC_MMAP_THRESHOLD_` = 131072 | **91 MB** | **56 MB** | 424 ms |
| Sửa mã: giữ sẵn tài liệu đã phân tích | 528 MB | 248 MB | 206 ms |
| Giữ sẵn tài liệu và `MALLOC_ARENA_MAX=2` | 131 MB | 85 MB | 197 ms |

Chỉ đổi biến môi trường, không đổi mã, RSS đỉnh giảm còn dưới 1/5. Đề xuất "giữ sẵn tài liệu" một mình **không** giảm RSS (chỉ nhanh hơn), chưa đưa vào mã.

**9. Vòng thử thêm và cấu hình chọn cuối.** Sau mục 8, RSS sau tải 50 người vẫn khoảng 77 MB nên thử tiếp:

- Cho xử lý lần lượt các lượt đọc: **không tác dụng** vì API vốn đã xử lý lần lượt ([log](bang-chung/2026-12-14/thu_cong-log.txt)).
- `PYTHONMALLOC=malloc`, `MALLOC_ARENA_MAX=1` và trả bộ nhớ định kỳ 5 giây ([log](bang-chung/2026-12-14/thu_cong2-log.txt)): sau tải 50 người 58.888 kB.

Một lần đo với ba biến ở mục 8, chưa đổi gì thêm ([log](bang-chung/2026-12-14/xac_nhan-log.txt)): 9 đợt, đỉnh 121.316 kB, sau đợt 77–80 MB, p95 ở 50 người 435–617 ms.

**Cấu hình chọn cuối** (đúng mã trong nhánh và các biến trong [studytask-api.service](../../deploy/studytask-api.service); dữ liệu trả về trùng mã băm với bản đang chạy; [log](bang-chung/2026-12-14/xac_nhan2-log.txt); 1 MB = 1.024 kB):

| Đợt | Người dùng ảo | Yêu cầu | Lỗi | p95 | RSS đỉnh (lũy kế) | RSS sau đợt |
|---|---|---|---|---|---|---|
| F-20 | 20 | 2.169 | 0 | 244 ms | 83 MB | 53 MB |
| F-50 | 50 | 4.496 | 0 | 868 ms | 97 MB | 57 MB |
| F-100 | 100 | 4.729 | 0 | **3.148 ms** | 112 MB | **62 MB** |
| K1–K6 | 50 | 4.617–4.670 | 0 | 680–744 ms | 112 MB | 58 MB |

Sau 5 phút nghỉ: 59.360 kB (58 MB), không tăng qua sáu đợt K.

**Đánh đổi:** chậm hơn. p95 ở 50 người từ 408–584 ms lên 680–868 ms, ở 100 người từ 2,2 giây lên 3,1 giây; thông lượng ở 100 người giảm từ 30 còn 24 yêu cầu/giây. Số người dùng thật hiện ít hơn nhiều mức này. Khoảng cách tới ngưỡng chỉ khoảng 2 MB, và trong lúc đang chịu tải RSS còn cao hơn (đỉnh 112 MB).

Cài bằng `deploy.sh` sau khi gộp PR; sau đó đọc `rss.csv` 2–3 tuần và đo lại đường truyền với nén JSON.

**Giới hạn của phép đo:** tải giả lập, máy phát tải chung CPU với API, không qua nginx (trừ mục 7); số người dùng ảo lớn hơn người dùng thật hiện có. Rò rỉ rất chậm (theo ngày) chỉ loại trừ được bằng số đo nhiều ngày của `rss.csv`.

**Điều kiện 3:** lúc ít tải, API thật đang chạy bản cũ ở khoảng 48 MB. Với bản sửa, API thử đạt dưới 60 MB sau các đợt tải tới 50 người dùng ảo. Chỉ ghi **đạt** khi đã cài và `rss.csv` trên máy chủ thật cho thấy RSS dưới 60 MB, không tăng dần.

**Việc vận hành còn treo (rà 14/12):**
- Máy chủ có `/var/run/reboot-required` (nhân `7.0.0-48`, `libc6`, `dbus`) và 15 gói chờ cập nhật: cần lên lịch khởi động lại (cần `sudo`, web gián đoạn ngắn).
- Ổ `/` dùng 4%, `/mnt/backup` 3%, 0 dịch vụ lỗi, sao lưu mới nhất 14/12 01:11 UTC (chạy tay trước khi cài).
- `cron` ghi RSS mỗi 10 phút đang chạy; gỡ khi đo xong.
- API chỉ cho 5 kết nối chờ (`listen` mặc định), chưa gây lỗi ở 100 người dùng ảo.

### 8.4k. Khởi động lại máy chủ trong tuần 11 (15/12/2026)

Trong tuần 11 (14–19/12) máy chủ khởi động lại **hai lần**, cả hai đều do thao tác của người, không do lỗi, không do mất điện. Nguồn: `journalctl --list-boots`, nhật ký `apt` (`/var/log/apt/history.log`), `~/health-logs/rss.csv`.

| # | Thời điểm (UTC / giờ Việt Nam) | Việc đã làm | Người thực hiện | Phân loại |
|---|---|---|---|---|
| 1 | Tắt 01:15:17 → khởi động 01:15:32 UTC (08:15 giờ VN), ngày 15/12 | `apt upgrade -y` (01:14:34–01:15:10 UTC) rồi khởi động lại để áp dụng nhân `7.0.0-48` và các gói chờ ở 8.4j | Trương Thanh Vui | **Có kế hoạch**: việc vận hành còn treo ghi ở 8.4j |
| 2 | Tắt 09:08:57 → khởi động 09:09:27 UTC (16:08 giờ VN), ngày 15/12 | Tắt máy (`systemd-poweroff`) rồi bật lại sau khoảng 30 giây | Trương Thanh Vui, **vì lý do cá nhân** | **Ngoài kế hoạch của nhóm**, do thao tác, không do sự cố |

**Bằng chứng đây không phải sự cố:** nhật ký của cả hai lần chạy trước dừng bình thường (lần 1 qua `reboot.target`, lần 2 qua `poweroff.target`, đều ghi "Journal stopped"); không có OOM, `kernel panic` hay `Machine Check` trong hai nhật ký đó. Ghi chú: nhật ký không phân biệt tắt có thao tác với tắt do lệnh tự động; việc lần 2 do thành viên thực hiện vì lý do cá nhân là theo lời Trương Thanh Vui. Sau mỗi lần API chạy lại (01:15:53 và 09:09:49 UTC); đọc ngày 16/12: `systemctl --failed` không có đơn vị lỗi, ba dịch vụ `active`.

**Ảnh hưởng tới số đo:**
- Chuỗi RSS của API bắt đầu lại hai lần (38 MB lúc 01:20 và 09:10 UTC ngày 15/12). Chỉ so sánh RSS trong cùng một lần chạy.
- Việc treo ở 8.4j ("lên lịch khởi động lại, 15 gói chờ") **đã xong ở lần 1**: sau đó 0 gói chờ, không còn `reboot-required`.
- Khi đếm "khởi động lại ngoài kế hoạch" cho điều kiện 1 của 8.6, **lần 2 ghi riêng là do thao tác của thành viên**, không gộp với các sự cố (cúp điện 22/11).

### 8.4l. RSS của API sau khi cài bản sửa (đo 15–18/12/2026, chốt việc 5 tuần 11)

Bản sửa RSS (84b5819) chạy trên máy chủ từ 15/12/2026 02:36 UTC. Nguồn: `~/health-logs/rss.csv` (cron mỗi 10 phút), **443 lần đo** từ 15/12 02:40 đến 18/12 04:20 UTC (khoảng 3 ngày), qua 5 lần API khởi động lại (đều do cài đặt hoặc khởi động máy, xem 8.4k).

| Lần chạy của API (bắt đầu, UTC) | Số lần đo | RSS thấp nhất – cao nhất | Đỉnh (VmHWM) | RSS lần đo cuối |
|---|---|---|---|---|
| 15/12 02:36 | 39 | 43 – 51 MB | 93 MB | 50 MB |
| 15/12 09:09 | 99 | 38 – 52 MB | 93 MB | 47 MB |
| 16/12 01:36 | 23 | 46 – 51 MB | 85 MB | 51 MB |
| 16/12 05:29 | 140 | 48 – **69** MB | 94 MB | 53 MB |
| 17/12 04:47 | 142 | 46 – 55 MB | 96 MB | 55 MB |

Trước khi cài (14/12, cùng nguồn): 80 MB kéo dài và có lúc 109–248 MB.

**Kết luận việc 5:**
- **Không có dấu hiệu rò rỉ:** trong mỗi lần chạy RSS dao động quanh 40–55 MB và không tăng dần theo giờ hay ngày (lần chạy dài nhất, 24 giờ, thấp nhất 46 MB, cao nhất 55 MB, lần cuối 55 MB). Phù hợp với kết luận ở 8.4j: RSS phụ thuộc số luồng đọc `sharedData/global` đồng thời, không phải mã giữ bộ nhớ.
- **Cải thiện so với trước khi sửa:** từ 80 MB (và đỉnh 248 MB) xuống thường 40–55 MB.
- **Vẫn còn ngoại lệ:** **2 trong 443 lần đo vượt 60 MB**: 69 MB lúc 16/12 05:30 (sát lần khởi động lại 05:29) và 65 MB lúc 17/12 02:00; cả hai sau đó trở về dưới 60 MB. Đỉnh trong ngày (VmHWM) vẫn 85–96 MB mỗi khi có nhiều yêu cầu cùng lúc, vượt ngưỡng 60 MB.

**Điều kiện 3 của mốc T+30:** chuyển từ "chưa cài" thành **đạt một phần, đang theo dõi**: mức thường ngày dưới 60 MB và không tăng dần, nhưng còn 2 lần vượt thoáng qua và đỉnh theo tải vẫn cao hơn ngưỡng; thời gian đo mới khoảng 3 ngày so với 2–3 tuần dự kiến. **Chưa ghi "đạt".** Việc còn lại: đọc lại `rss.csv` sau 2–3 tuần (khoảng 01/01/2027 trở đi), nếu vẫn dưới 60 MB và không tăng dần thì ghi đạt rồi gỡ cron; nếu không, giảm kích thước `sharedData/global`.

Hạn chế: số người dùng thật ít nên chưa gặp tải cao kéo dài; RSS đo bằng cron mỗi 10 phút nên bỏ sót đỉnh ngắn (đã có VmHWM bù một phần).

### 8.4m. RSS của API, đọc tiếp đến 21/12/2026

Cùng nguồn `~/health-logs/rss.csv`, **893 lần đo** từ 15/12 02:40 đến 21/12 07:20 UTC (khoảng 6 ngày).

| Ngày (UTC) | Số lần đo | Trung vị | Thấp nhất – cao nhất | Số lần vượt 60 MB |
|---|---|---|---|---|
| 15/12 | 128 | 48 MB | 38 – 52 MB | 0 |
| 16/12 | 144 | 51 MB | 46 – 69 MB | 1 |
| 17/12 | 144 | 53 MB | 46 – 65 MB | 1 |
| 18/12 | 144 | 51 MB | 50 – 55 MB | 0 |
| 19/12 | 144 | 51 MB | 38 – 51 MB | 0 |
| 20/12 | 144 | 53 MB | 48 – 53 MB | 0 |
| 21/12 (đến 07:20) | 45 | 53 MB | 38 – 53 MB | 0 |

Toàn đợt: trung vị 51 MB, cao nhất 69 MB, 2 lần vượt 60 MB (đều trước 18/12), đỉnh tiến trình (VmHWM) 96 MB; không thấy tăng dần. Máy chủ khởi động lại ngày 21/12 do sự cố điện bên ngoài (mục 8.4n).

Điều kiện 3 vẫn ghi **đạt một phần, đang theo dõi**: mới được khoảng 6 ngày so với 2–3 tuần. Đọc lại khoảng 01/01/2027.

### 8.4n. Khởi động lại do sự cố điện ngày 21/12/2026

| Nội dung | Ghi nhận |
|---|---|
| Nguyên nhân | Sự cố điện bên ngoài, mất điện chưa đến 1 giây (Trương Thanh Vui ghi nhận) |
| Thời điểm | Máy khởi động lại lúc 05:15:59 UTC (12:15 giờ Việt Nam), theo `uptime -s` |
| Gián đoạn | `rss.csv` còn đo được tiến trình cũ lúc 05:10 và đã là tiến trình mới lúc 05:20; không đo chính xác thời gian dừng |
| Sau khi khởi động | API chạy lại từ 05:16:33 UTC. Lúc 07:28 cùng ngày, trước và sau khi cài `fe5aab4`: kiểm tra toàn vẹn bản sao lưu CSDL đạt, dịch vụ hoạt động |

Đây là khởi động lại ngoài kế hoạch do nguyên nhân bên ngoài, cùng loại với lần cúp điện 22/11. Mất điện vẫn là rủi ro đã chấp nhận, không trang bị UPS (8.7): chỉ một lần mất điện rất ngắn cũng đủ làm máy khởi động lại.

### 8.4o. RSS của API, đọc tiếp đến 24/12/2026

Cùng nguồn `~/health-logs/rss.csv`, **1.294 lần đo** từ 15/12 02:40 đến 24/12 02:10 UTC (khoảng 9 ngày).

| Ngày (UTC) | Số lần đo | Trung vị | Thấp nhất – cao nhất | Số lần vượt 60 MB |
|---|---|---|---|---|
| 22/12 | 144 | 52 MB | 49 – 79 MB | 1 |
| 23/12 | 144 | 55 MB | 50 – 55 MB | 0 |
| 24/12 (đến 02:10) | 14 | 55 MB | 39 – 55 MB | 0 |

Toàn đợt: trung vị 51 MB, cao nhất 79 MB (22/12 14:30), 3 lần vượt 60 MB, đỉnh tiến trình (VmHWM) 96 MB. Trung vị ngày 23–24/12 (55 MB) cao hơn các ngày đầu, cần theo dõi tiếp. Điều kiện 3 vẫn ghi **đạt một phần, đang theo dõi**: đủ 2 tuần khoảng 29/12, đủ 3 tuần khoảng 05/01/2027.

### 8.4p. RSS của API và kết luận điều kiện 3 (30/12/2026, việc 6 tuần 13)

Cùng nguồn `~/health-logs/rss.csv`, **2.159 lần đo**, mỗi 10 phút, từ 15/12 02:40 đến 30/12 02:20 UTC (15 ngày, đủ mốc 2 tuần). Claude Code (AI) đọc tệp qua SSH, chỉ đọc. Kế hoạch ghi theo dõi đến 31/12; **nhóm chốt số liệu ngày 30/12** vì các thành viên bận vào những ngày cuối năm và đầu năm mới, nên không đọc thêm số của ngày 31/12.

| Ngày (UTC) | Số lần đo | Trung vị | Thấp nhất – cao nhất | Số lần vượt 60 MB |
|---|---|---|---|---|
| 24/12 | 144 | 54 MB | 39 – 70 MB | 1 |
| 25/12 | 144 | 39 MB | 39 – 58 MB | 0 |
| 26/12 | 144 | 39 MB | 39 – 39 MB | 0 |
| 27/12 | 144 | 39 MB | 39 – 49 MB | 0 |
| 28/12 | 144 | 49 MB | 49 – 49 MB | 0 |
| 29/12 | 144 | 52 MB | 39 – 53 MB | 0 |
| 30/12 (đến 02:20) | 15 | 53 MB | 53 – 53 MB | 0 |

Toàn đợt: trung vị 51 MB, cao nhất 79 MB, đỉnh tiến trình (VmHWM) 98 MB. **4 lần vượt 60 MB trên 2.159 lần đo (0,19%)**:

| Lúc (UTC) | RSS | Lần đo kế tiếp (10 phút sau) |
|---|---|---|
| 16/12 05:30 | 69 MB | đã về dưới 60 MB |
| 17/12 02:00 | 65 MB | đã về dưới 60 MB |
| 22/12 14:30 | 79 MB | đã về dưới 60 MB |
| 24/12 03:10 | 70 MB | đã về dưới 60 MB |

Về xu hướng: không thấy tăng dần qua các ngày. Tiến trình chạy lâu nhất trong đợt này (25/12 06:28 đến 29/12 03:11 UTC, 557 lần đo) không lần nào vượt 51 MB. Trung vị 55 MB của ngày 23/12 ở mục 8.4o không tiếp tục tăng. Máy chủ cài `235850b` lúc 30/12 02:24 UTC, số liệu trong mục này đều đo trước lần cài đó.

**Kết luận điều kiện 3 của mốc T+30: đạt một phần.** Mức thường ngày dưới 60 MB và không tăng dần trong 15 ngày. Chưa ghi "đạt" vì RSS vẫn có 4 lần vượt 60 MB thoáng qua, và đỉnh tiến trình khi nhiều yêu cầu cùng lúc (98 MB) cao hơn ngưỡng. Muốn đạt đủ thì phải sửa thêm mã để hạ đỉnh bộ nhớ, rồi theo dõi lại. Nhóm đã thảo luận và không thực hiện: nhóm kết thúc việc viết mã và chỉnh sửa từ tuần này (tuần 13) để chuẩn bị ra hội đồng ngày 09/01/2027. Trong các số đo không thấy dấu hiệu rò rỉ bộ nhớ; phần chưa đạt ghi nhận là hạn chế của đề tài.

### 8.5. Cần làm gì khi vượt ngưỡng

| Dấu hiệu | Kiểm tra trước | Hướng xử lý |
|---|---|---|
| RAM hoặc RSS tăng đều | `ps aux --sort=-%mem \| head`; so sánh RSS API giữa các mốc | Khởi động lại dịch vụ (`sudo systemctl restart studytask-api`), ghi lại; nếu tái diễn, xem nhật ký để tìm nguyên nhân rò rỉ |
| Ổ đĩa tăng nhanh | `du -sh /var/lib/studytask/uploads /var/log /var/lib/studytask` | Dọn nhật ký/bản sao lưu cũ; kiểm tra tệp tải lên bất thường |
| SMART không `PASSED`, có sector chờ/ngoại tuyến > 0, hoặc 187/188 tăng so với T0 | `sudo smartctl -a /dev/sda`, `sudo smartctl -l error /dev/sda` | **Chép bản sao lưu ra thiết bị khác ngay**, chuẩn bị thay ổ |
| Dịch vụ tự khởi động lại, lỗi 5xx, `Traceback` | `journalctl -u studytask-api -n 100` | Điều tra nguyên nhân gốc trước khi tiếp tục; ghi vào báo cáo |
| `cloudflared` kết nối lại dày đặc hoặc kéo dài | `journalctl -u cloudflared --since "-24 hours" \| grep -E "ERR\|WRN"` | Kiểm tra mạng nơi đặt máy; cân nhắc đặt `protocol: http2` trong cấu hình tunnel nếu QUIC bị chặn |
| 403 tăng | `grep ' 403 '` theo đường dẫn (script đã liệt kê) | Xác định tài khoản/trình duyệt gây ra, kiểm tra quyền; nếu là dò quét thì chặn bằng Cloudflare |
| Có 429 hoặc đăng nhập sai nhiều | `journalctl -u studytask-api \| grep 429` | Kiểm tra nguồn; khóa tài khoản bị dò, đổi mật khẩu |
| SSH có nguồn lạ hoặc cổng lạ đang lắng nghe | `journalctl -u ssh`, `ss -tlnp` | Kiểm tra router, tắt chuyển tiếp cổng, cân nhắc chỉ cho phép khóa SSH |
| Mất điện / khởi động lại ngoài kế hoạch | `journalctl --list-boots`, `journalctl -b -1 -n 50` | Ghi nguyên nhân; kiểm tra toàn vẹn CSDL và ba dịch vụ. Mất điện là rủi ro đã chấp nhận, không trang bị UPS (8.7) |

### 8.6. Tiêu chí kết luận ở mốc T+15

Máy chủ được coi là **ổn định ở mức đề tài** nếu cả năm điều kiện sau đều đạt:

1. Không có lần khởi động lại ngoài kế hoạch; ba dịch vụ không tự khởi động lại.
2. Không có lỗi 5xx (ngoài 501 do `HEAD`) và không có `Traceback` trong nhật ký API.
3. Các chỉ số tài nguyên (RAM, RSS, đĩa) không có xu hướng tăng liên tục và nằm trong ngưỡng 8.4.
4. Tỷ lệ truy cập thành công từ ngoài ≥ 99% (cần giám sát HTTP bên ngoài; nếu chưa có thì ghi rõ "chưa đo").
5. Có ít nhất một bản sao lưu tự động trong 24 giờ gần nhất và đã thử khôi phục thành công một lần.

Nếu có điều kiện không đạt, ghi rõ trong báo cáo cùng nguyên nhân và hướng khắc phục thay vì bỏ qua.

**Kết luận mốc T+15 (đo 20/11/2026, chi tiết 8.4d):**

| # | Điều kiện | Kết quả | Ghi chú |
|---|---|---|---|
| 1 | Không khởi động lại ngoài kế hoạch; dịch vụ không tự khởi động lại | **Đạt** | Lần khởi động duy nhất (13/11) có kế hoạch; `NRestarts` 0/0/0. API khởi động lại do triển khai, nginx do bản vá tự động |
| 2 | Không có 5xx, không có `Traceback` | **Chưa đạt** | 25 mã 500, 50 dòng `Traceback`, đều là `BrokenPipeError` khi trình duyệt ngắt kết nối; cần sửa cách API xử lý lỗi này |
| 3 | Tài nguyên không tăng liên tục, trong ngưỡng | **Chưa đạt** | RSS API 73 MB (> 60 MB); đĩa +5,6 GB trong 1 tuần (5,0 GB là kho sách ngoài kế hoạch, có giải thích). RAM, swap, inode, nhiệt độ trong ngưỡng |
| 4 | Truy cập từ ngoài thành công ≥ 99% | **Chưa đo** | Không có giám sát HTTP bên ngoài (8.2 mục 6 chưa làm). Các lần đo rời đều trả 200 dưới 1 giây |
| 5 | Có bản sao lưu trong 24 giờ, thử khôi phục thành công | **Đạt** | Bản 19/11 20:01 UTC; thử khôi phục 20/11 khớp toàn bộ. Không gồm kho sách `library/` |

**Kết luận chung: chưa đủ điều kiện kết luận "ổn định ở mức đề tài"** (2/5 đạt, 2 chưa đạt, 1 chưa đo). Phần dịch vụ chạy ổn: không sập, không mất dữ liệu, sao lưu và khôi phục đạt. Các điểm chưa đạt có nguyên nhân đã xác định và không do quá tải. Ổ đĩa vẫn **chưa đạt** (8.4c, 8.4d), là rủi ro lớn nhất còn lại.

**Việc tiếp theo:** (1) sửa API để không ghi mã 500 khi trình duyệt ngắt kết nối; (2) cài lại máy chủ từ `master` để có bản sửa P1 (`226c761`); (3) sao lưu riêng thư mục `library/` ra ngoài ổ máy chủ; (4) nhóm ghi quyết định về ổ đĩa; (5) cài 16 gói chờ và khởi động lại có kế hoạch; (6) đăng ký giám sát HTTP bên ngoài nếu cần đo điều kiện 4.

**Cập nhật sau T+15 (23/11, xem 8.4e):** việc (2) đã làm (máy chủ trùng `master` `d8d0d63` ngày 22/11); việc (5) đã làm ngày 23/11 (0 gói chờ, nhân `7.0.0-44`); việc (3) đang làm ở việc 6 tuần 8 (sao lưu PDF kho sách). Ngày 22/11 máy chủ ngừng khoảng 6,5 giờ do điện lực cắt điện bảo trì, ghi nhận cho điều kiện 1 ở mốc T+30.

**Kết luận mốc T+30 (đo 03/12/2026, chi tiết 8.4h):**

| # | Điều kiện | Kết quả | Ghi chú |
|---|---|---|---|
| 1 | Không khởi động lại ngoài kế hoạch; dịch vụ không tự khởi động lại | **Chưa đạt** (nguyên nhân bên ngoài) | Cả kỳ có 1 lần ngoài kế hoạch: cúp điện bảo trì 22/11 (khoảng 6,5 giờ). Từ 30/11 đến nay 0 lần; `NRestarts` 0/0/0. Các lần khởi động 23/11 và 30/11 (hai lần) có kế hoạch |
| 2 | Không có 5xx, không có `Traceback` | **Chưa đạt** (cả kỳ) | 62 mã 500 và 124 dòng `Traceback` trong 30 ngày, đều `BrokenPipeError`. Từ khi cài bản sửa #106 (02/12 03:12 UTC) **0 mã 500, 0 `Traceback`** trong khoảng 27 giờ: chưa đủ dài để coi là đã khắc phục hẳn |
| 3 | Tài nguyên không tăng liên tục, trong ngưỡng | **Chưa đạt** | RSS API 127 MB (> 60 MB) và tăng qua các mốc (30 → 67 → 73 → 79 → 127), chưa rõ nguyên nhân. RAM 768 MiB, swap 0, đĩa 4%, inode 1%, nhiệt độ CPU 38 °C trong ngưỡng |
| 4 | Truy cập từ ngoài thành công ≥ 99% | **Chưa đo** | Giám sát HTTP bên ngoài (UptimeRobot, 5 phút/lần) mới đăng ký 03/12 nên chưa có số liệu đủ dài. Chỉ có 20/20 lần đo từ máy cùng LAN, không đủ để kết luận |
| 5 | Có bản sao lưu trong 24 giờ, thử khôi phục thành công | **Đạt** | Bản 02/12 20:02 UTC (khoảng 10 giờ trước lúc đo); thử khôi phục 03/12 khớp toàn bộ, gồm 262/262 PDF |

**Kết luận chung: chưa đủ điều kiện kết luận "ổn định ở mức đề tài"** (1/5 đạt, 3 chưa đạt, 1 chưa đo). Dịch vụ chạy liên tục từ 30/11, không mất dữ liệu, sao lưu và khôi phục đạt. Hai điểm tiến bộ so với T+15: mã 500 đã dừng sau khi cài bản sửa (cần theo dõi thêm) và ổ đĩa mới sạch lỗi (5, 187, 196, 197, 198 đều bằng 0, tự đánh giá `PASSED`). Rủi ro còn lại: chỉ số 193 của ổ mới tăng khoảng 77–87 lần/giờ và RSS của API cao, cần theo dõi; giám sát từ ngoài, giảng viên yêu cầu có sẵn ở mốc này, mới được đăng ký trong ngày đo (03/12) nên điều kiện 4 vẫn **chưa có số liệu**; ghi tỷ lệ uptime khi có.

**Cập nhật đóng mốc T+30 (đo lại 10/12/2026, chi tiết 8.4i):** chỉ ghi các điều kiện thay đổi so với bảng 03/12.

| # | Điều kiện | Kết quả | Ghi chú |
|---|---|---|---|
| 2 | Không có 5xx, không có `Traceback` | **Chưa đạt** (cả kỳ), **ổn định từ 02/12** | Khoảng 7,9 ngày liên tục từ khi cài bản sửa #106 không có `BrokenPipeError`/mã 500; 62 mã 500 và 124 dòng `Traceback` trong 30 ngày vẫn tính vào kỳ |
| 3 | Tài nguyên không tăng liên tục, trong ngưỡng | **Chưa đạt** | RSS 146 MB (đỉnh 172 MB) sau 22 giờ chạy, tăng 53 MB trong 2,5 giờ lúc tải cao; chưa rõ rò rỉ hay do tải (8.4i); chỉ số 193 ổn định ≈ 77 lần/giờ |
| 4 | Truy cập từ ngoài thành công ≥ 99% | **Đạt** (trên khoảng 6,8 ngày) | UptimeRobot 100% trong 7 ngày, 0 sự cố. Monitor mới chạy từ 03/12 |
| 5 | Có bản sao lưu trong 24 giờ, thử khôi phục thành công | **Đạt** | Bản 10/12 02:31 UTC, đã chép ngoài máy chủ và khớp 263/263 checksum |

Điều kiện 1 giữ nguyên **chưa đạt** (cúp điện bảo trì 22/11, nguyên nhân bên ngoài; từ 30/11 đến 10/12 0 lần ngoài kế hoạch).

**Kết luận đóng mốc T+30: 2/5 đạt (4, 5), 3 chưa đạt (1, 2, 3); chưa đủ điều kiện kết luận "ổn định ở mức đề tài".** Các điều kiện chưa đạt đều có nguyên nhân đã biết (cúp điện bên ngoài; `BrokenPipeError` đã sửa và đang theo dõi; RSS cao chưa rõ nguyên nhân). Mốc T+30 được **đóng** với kết luận này; việc theo dõi RSS, mã 500, chỉ số 193 chuyển sang kiểm tra định kỳ theo quy ước 02 (không còn là việc của mốc).

### 8.7. Cách khắc phục các hạng mục chưa đạt (cập nhật 14/12/2026)

Số đo lấy lúc 14/12 03:55 UTC, chỉ đọc. Bảng đóng mốc T+30 (8.6) giữ nguyên theo số liệu lúc đóng mốc; bảng này ghi đã sửa gì và còn phải làm gì.

| Điều kiện chưa đạt | Nguyên nhân | Cách khắc phục | Tình trạng 14/12 | Còn phải làm, và khi nào coi là đạt |
|---|---|---|---|---|
| 1. Không khởi động lại ngoài kế hoạch | Cúp điện bảo trì 22/11 (bên ngoài) | **Ghi nhận là rủi ro vận hành được chấp nhận.** Bộ lưu điện (UPS) ngoài khả năng kinh phí của nhóm. Đây là đánh đổi đã nêu khi chuyển từ Firebase sang máy chủ riêng ([tài liệu 06](../thiet-ke/06-chuyen-firebase-sang-may-chu-rieng.md): "một máy chủ duy nhất, máy hỏng hoặc mất điện thì dịch vụ dừng") | Từ 30/11 09:21 đến 14/12 máy chủ không khởi động lại, `NRestarts` 0/0/0. Ngày 09/12 06:34 các dịch vụ được cập nhật tự động khởi động lại (không phải lỗi) | Cả kỳ vẫn tính chưa đạt. Không xử lý thêm về phần cứng; khi mất điện thì ghi nguyên nhân, kiểm tra toàn vẹn CSDL và ba dịch vụ (8.5); sao lưu hằng ngày giữ dữ liệu |
| 2. Không có 5xx, không có `Traceback` | `BrokenPipeError` khi trình duyệt đóng kết nối giữa chừng | **Đã sửa** ở PR #106, cài 02/12 03:12 UTC | Từ lúc cài đến 14/12 (gần 12 ngày): 0 `Traceback`, 0 `BrokenPipeError`, 0 mã 500 trong nhật ký API | Đã khắc phục. Cả kỳ vẫn còn 62 mã 500 cũ; xét kỳ mới từ 02/12 thì đạt |
| 3. RSS API trong ngưỡng 60 MB | Nhiều luồng đọc `sharedData/global` cùng lúc; glibc giữ lại bộ nhớ (8.4j) | **Đã sửa trong mã nguồn**: API trả bộ nhớ định kỳ (`start_memory_trim`) và 4 biến trong `studytask-api.service`; thêm nén JSON ở nginx | **Đã cài 15/12.** Đo 3 ngày trên máy chủ thật (8.4l): thường 40–55 MB, không tăng dần; 2/443 lần vượt 60 MB thoáng qua; đỉnh 85–96 MB. API thử: sau tải 58 MB (100 người ảo: 62 MB), đỉnh 112 MB | Tiếp tục theo dõi `rss.csv` đến khoảng 01/01/2027. Đạt khi RSS dưới 60 MB và không tăng dần. Nếu vẫn vượt khi có tải: giảm kích thước `sharedData/global` |

Điều kiện 4 và 5 đã đạt ở mốc T+30.

**Việc vận hành khác còn treo:**

| Việc | Cách làm | Tình trạng |
|---|---|---|
| Nhân và thư viện mới chưa có hiệu lực, 15 gói chờ | `sudo apt update && sudo apt upgrade`, rồi `sudo reboot` vào giờ ít dùng; sau đó kiểm tra ba dịch vụ `active` và web trả 200 | Chưa làm (cần `sudo`) |
| Chỉ số 193 của ổ đĩa tăng khoảng 69 lần/giờ (10/12 → 14/12: 49.674 → 55.897; trước đó 77 lần/giờ) | Đề xuất giảm tự hạ đầu đọc: `sudo hdparm -B 254 /dev/sda`, đo lại sau 1 ngày | Chưa thử. Các chỉ số 5, 187, 197, 198 đều 0 |
| Sao lưu cùng ổ vật lý với dữ liệu | Chép định kỳ bản mới nhất sang máy khác (đã làm 10/12, khớp checksum) hoặc gắn ổ ngoài | Chưa có lịch cố định |
| `cron` ghi RSS tạm thời | `crontab -r` cho tài khoản `studytask` sau khi đo xong | Đang chạy |

## 9. Hạn chế của báo cáo

- Chỉ phản ánh **2 ngày 19 giờ** và **tải rất thấp** (chưa có người dùng thật đáng kể). Kết quả không chứng minh khả năng chịu tải; cần thêm phép thử tải riêng nếu muốn kết luận.
- SMART ở bản đầu chỉ có **một lần đọc**; đã bổ sung các lần đọc 13/11 và 17/11 (mục 8.4a, 8.4c). Tự kiểm tra dài 17/11 dừng sớm tại LBA 705216 nên chưa biết phạm vi lỗi. Chưa có băng thông theo ngày (`vnstat` mới cài) và nhiệt độ từng lõi CPU.
- Nhật ký nginx đọc được chỉ gồm tệp hiện hành (không đọc được các tệp đã nén nếu thiếu quyền), nên số liệu nginx không phủ toàn bộ khoảng theo dõi.
- Không có số liệu của Firebase trước đây để so sánh tốc độ hoặc độ ổn định.
- Nguyên nhân các lỗi 403 ngày 03–04/11 chưa được xác minh.

## Phụ lục: các lệnh đã dùng (chạy được lại)

Script sao lưu, khôi phục thử và cài đặt nằm trong [deploy/backup/](../../deploy/backup/). Các lệnh dưới đây đã được gộp thành một script chạy một lần: `bash deploy/health-check.sh "-7 days" --save` (xem mục 8.3).

```bash
# Thời gian chạy, tải, RAM, đĩa
uptime -p; cat /proc/loadavg; free -h; df -h /; df -i /
du -sh /var/lib/studytask /var/www/studytask

# Khởi động lại và trạng thái dịch vụ
journalctl --list-boots --no-pager
for s in studytask-api nginx cloudflared; do systemctl is-active $s; systemctl show $s -p NRestarts -p ActiveEnterTimestamp; done
systemctl --failed

# Lỗi hệ thống
journalctl -p err -b --no-pager | tail -20
journalctl -k --no-pager | grep -iE "out of memory|oom-killer|I/O error|EXT4-fs error|Call Trace|throttl"

# Lưu lượng và mã lỗi của API
journalctl -u studytask-api --no-pager -o short-iso | grep -oE "^[0-9]{4}-[0-9]{2}-[0-9]{2}" | sort | uniq -c
journalctl -u studytask-api --no-pager | grep -oE 'HTTP/1.1" [0-9]{3}' | sort | uniq -c | sort -rn
journalctl -u studytask-api --no-pager | grep -E '" 403 ' | grep -oE '"(GET|PUT|POST|DELETE) [^ ?]+' | sort | uniq -c | sort -rn

# Cloudflare Tunnel
journalctl -u cloudflared --since "-72 hours" --no-pager | grep -c "Retrying connection"

# nginx (cần quyền đọc /var/log/nginx)
awk '{print $9}' /var/log/nginx/access.log | sort | uniq -c | sort -rn
tail -20 /var/log/nginx/error.log

# Mạng
ip -s link; ping -c3 1.1.1.1
curl -s -o /dev/null -w "%{http_code} %{time_total}s\n" https://sutdytask.io.vn/

# Bảo mật
journalctl -u ssh --no-pager | grep -E "Failed password|Invalid user"
ss -tlnp

# Cơ sở dữ liệu (chỉ đọc)
python3 -c "import sqlite3;c=sqlite3.connect('file:/var/lib/studytask/studytask.db?mode=ro',uri=True);print(c.execute('pragma integrity_check').fetchone())"
```

[PR58]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/58
[PR61]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/61
