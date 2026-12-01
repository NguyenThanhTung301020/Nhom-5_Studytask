# Kiểm thử bước 2: bật Vite và JSX ([D3] mục 9, tuần 9)

Người thực hiện: Trương Thanh Vui (có dùng Claude Code). Ngày: 01/12/2026. Bản cũ để so sánh: `master` tại `f2cd5ce` (chép tệp nguồn, React bản development từ unpkg). Bước này làm sau [bước 1, ESLint](kiem-thu-eslint-tuan-9.md) và gồm cả thay đổi của bước 1.

**Trạng thái:** đã bật và kiểm thử trên máy cá nhân. **Chưa cài lên máy chủ**, web https://sutdytask.io.vn không đổi.

## 1. Thay đổi

| Phần | Nội dung |
|---|---|
| Vite | `vite.config.js`, điểm vào `main.jsx`; `npm run build` tạo `dist/`. `npm run dev`, `npm run serve` chạy Vite (bỏ `http-server`) |
| React | Lấy từ gói npm (18.3.1, bản production), bỏ 2 thẻ `<script>` UMD. `utils/reactGlobal.js` gắn `window.React` cho các tệp còn viết bằng `createElement` |
| JSX | Đã chuyển **5 tệp**: `components/ConfirmModal.jsx`, `ChatNotifier.jsx`, `Sidebar.jsx`, `ToolCard.jsx`, `pages/Library.jsx`. Các tệp còn lại giữ `createElement`, chuyển dần khi sửa tới |
| Bootstrap, Chart.js | Không đổi, vẫn qua CDN |
| ESLint, CI | ESLint đọc cả `.jsx`; job `test` thêm `npm run build` |
| Triển khai | `deploy/deploy.sh` dựng giao diện trước khi đụng tới hệ thống, chép `dist/`, giữ bản trước ở `/var/www/studytask.prev`; thêm `--prebuilt` |
| nginx | `index.html` trả `Cache-Control: no-cache` để trình duyệt không giữ bản trỏ tới tệp đã thay |
| Công cụ kèm theo | `kiem-chung-master.sh`, `evidence-check.sh`, `thu-bang-chung.ps1`, `trien-khai-tu-may-ca-nhan.ps1`, `smoke_live.py` trước đây dựa vào tệp nguồn trên máy chủ, nay chạy được với bản dựng |

## 2. Lỗi phát hiện khi chuyển và cách xử lý

| Lỗi | Phát hiện bằng | Xử lý | Sau xử lý |
|---|---|---|---|
| Cấu hình mặc định của Vite viết lại `@media (max-width: …)` thành `(width<=…)`: trình duyệt cũ (Safari/iOS dưới 16.4) sẽ mất bố cục di động | So từng luật CSS của bản dựng với `style.css` | Đặt `build.target`: Chrome 87, Edge 88, Firefox 78, Safari 14 | Giữ nguyên `@media (max-width: …)` |
| Đăng nhập qua `npm run preview` báo `Origin không hợp lệ` (proxy của Vite đổi header `Host`) | Đăng nhập với API chạy trên máy | `changeOrigin: false`. Chỉ ảnh hưởng chạy trên máy, máy chủ dùng nginx | Đăng nhập được |

Không còn lỗi nào khiến phải giữ nền cũ trong các kiểm thử ở mục 3–5.

## 3. Lệnh kiểm thử

| Lệnh | Kết quả |
|---|---|
| `npm ci` | cài được từ lockfile |
| `npm run lint` | **0 lỗi**, 42 cảnh báo (bằng bước 1) |
| `npm run test:logic` | **202/202** (bản cũ 202/202) |
| `npm run build` | đạt: `index.html` 1,31 kB, CSS 40,37 kB (gzip 7,73), JS 628,21 kB (gzip 181,91) |
| Các bộ test máy chủ liệt kê trong `ci.yml` | **25/26 đạt**; `test_backup_library.sh` không chạy được vì máy không có `rsync` |
| `npm run test:rules` | **không chạy được**: máy không có Java |

## 4. So sánh trên trình duyệt (Chromium trong ứng dụng Claude, khổ 1024×768)

Bản cũ và bản `vite preview` chạy song song, chế độ `?offline=1` (tài khoản demo trong `utils/constants.js`). Một đoạn mã đăng nhập, bấm lần lượt mọi mục trên thanh bên và lấy mã băm HTML của từng trang (bỏ giờ phút và thẻ `canvas`, nên **chưa so hình biểu đồ**).

| Vai trò | Số trang | HTML trang so với bản cũ | Lỗi trên console |
|---|---|---|---|
| Admin | 20 | trùng 20/20 | không |
| Giáo viên | 16 | trùng 16/16 | không |
| Sinh viên | 16 | trùng 16/16 | không |
| Phòng Đào tạo | 12 | trùng 12/12 | không |
| Phòng Tài chính | 7 | trùng 7/7 | không |

- Thanh bên (mở, sau khi chuyển trang, thu một nhóm) trùng ở cả 5 vai trò.
- Thành phần đã chuyển sang JSX, thử tương tác ở cả hai bản cho kết quả giống nhau: hộp xác nhận xóa deadline (mở, Hủy, Xóa), 7 lượt bấm tab trang Tiện ích, ô tìm kiếm Thư viện, thu/mở nhóm thanh bên.
- CSS: 4481 cặp (bộ chọn, thuộc tính) ở cả hai bản. Sau khi quy cách viết màu, số về một dạng còn 12 khác biệt: 11 chỗ `transparent` thành `initial` (cùng giá trị) và danh sách phông dự phòng sau `system-ui` của `body` dài hơn.
- Chế độ `npm run dev` (Admin, Giáo viên, Sinh viên): HTML trùng bản cũ, không có cảnh báo hay lỗi React.

Với API Python chạy trên máy (cơ sở dữ liệu tạm) qua `vite preview`:
- Admin đăng nhập, mở đủ 20 trang, không lỗi console. Không so với bản cũ ở phần này.
- Sinh viên gửi tin hỗ trợ: Admin thấy thông báo nổi (`ChatNotifier.jsx`), tự đóng sau khoảng 9 giây; bấm vào thì mở trang Liên hệ.
- Khổ 375×812: thanh bên mở bằng nút ☰, đóng khi bấm nền. Phải tắt hiệu ứng chuyển cảnh khi đo vì trình duyệt tự động không chạy tiếp hiệu ứng; bản cũ cũng vậy.

## 5. Triển khai (giả lập trên Windows)

Chạy bản sao của `deploy.sh` với đường dẫn đổi sang thư mục tạm; `sudo`, `systemctl`, `nginx`, `chown`, `chmod`, `install`, `curl` là bản giả.

| Ca | Kết quả |
|---|---|
| Mã lỗi, dựng thất bại | mã thoát 1, web không đổi, chưa gọi lệnh hệ thống nào |
| `--prebuilt` nhưng không có `dist/` | mã thoát 1, web không đổi |
| Node 18 | mã thoát 1 kèm thông báo, web không đổi |
| Dựng và triển khai (web đang ở kiểu cũ) | web đúng bằng `dist/`, bản cũ nằm ở `.prev` |
| Chạy lại với `--prebuilt` | đạt |
| Dựng cùng mã ở thư mục khác | hai bản `dist/` trùng nhau |
| `kiem-chung-master.sh`, mục 4–5 (kho git tạm) | khớp 3/3 tệp; sửa 1 tệp và thêm 1 tệp lạ thì báo đúng cả hai |

Kiểm thêm: hai script PowerShell không lỗi cú pháp; đoạn dựng và đóng gói của `trien-khai-tu-may-ca-nhan.ps1` tạo được gói có `dist/`, `server/`, `deploy/`; ca mới của `smoke_live.py` đạt với cả bản cũ và bản dựng, báo lỗi với trang không có thẻ script.

## 6. Dung lượng tải

| | Bản cũ | Bản dựng |
|---|---|---|
| JavaScript của dự án | 65 tệp, 826 kB (nén gzip từng tệp: 252 kB) | gộp chung 1 tệp 628 kB (gzip khoảng 180 kB), gồm cả React |
| React, ReactDOM | 2 tệp development, 1190 kB (gzip 263 kB) từ unpkg | |
| CSS của dự án | 59 kB (gzip 11 kB) | 40 kB (gzip 8 kB) |

Tính từ kích thước tệp trên máy. **Chưa đo lại LCP và Lighthouse** (số cũ ở [D3] mục 9: LCP 2,9 s, 72/100), vì cần bản đã cài lên máy chủ.

## 7. Chưa kiểm chứng

- CI trên GitHub chưa chạy vì nhánh chưa đẩy. Trên máy chỉ chạy Node 26, CI dùng Node 24; chưa chạy trên Linux.
- `npm run test:rules` (cần Java), `test_backup_library.sh` (cần `rsync`).
- **Máy chủ:** chưa biết đã có Node 20.19+/22.12+ chưa; `deploy.sh` thật, `nginx -t` với cấu hình mới, `kiem-chung-master.sh` mục 6, `evidence-check.sh`, đoạn `scp`/`ssh` của script triển khai đều chưa chạy.
- Điện thoại thật, Safari/iOS, Firefox.
- Các thao tác ghi dữ liệu ngoài những ca nêu ở mục 4 (nộp bài, làm trắc nghiệm, nhập danh sách lớp trên giao diện) chưa bấm thử trên bản dựng; logic máy chủ không đổi.
- Vite cảnh báo tệp JavaScript lớn hơn 500 kB; chưa tách theo trang.

## 8. Khi cài lên máy chủ

1. Chỉ cài mã đã gộp vào `master`, sau khi CI xanh.
2. Trước đó kiểm tra `node -v` trên máy chủ. Không đủ phiên bản: cài Node, hoặc dùng `trien-khai-tu-may-ca-nhan.ps1`.
3. Nếu làm gần mốc kiểm tra T+30, chạy thử `evidence-check.sh` ngay sau khi cài.
4. Sau khi cài: `bash deploy/kiem-chung-master.sh`, `python3 tests/server/smoke_live.py`, đăng nhập thử từng vai trò. Người đang mở web từ trước, nếu gặp trang trắng thì tải lại trang.
5. Lùi giao diện: `sudo mv /var/www/studytask /var/www/studytask.loi && sudo mv /var/www/studytask.prev /var/www/studytask`. Lùi trọn bản: revert PR bước 2 (PR bước 1 giữ được) rồi chạy lại `deploy.sh`.
