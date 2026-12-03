# Biên bản triển khai `master` `5d1208c` lên máy chủ (03/12/2026)

- Người thực hiện: **Trương Thanh Vui** (24TX810021). Claude Code (AI, model Claude Sonnet 5.5) dựng giao diện, gửi gói và so hash qua SSH; lệnh `sudo bash deploy/deploy.sh --prebuilt` do Trương Thanh Vui chạy (cần mật khẩu `sudo`).
- Việc: phần "dọn bài nộp thử T1" của việc 4 tuần 9 ([báo cáo tuần 8](../bao-cao-tuan/tuan-08.md) Phần 5). Nguyễn Thanh Tùng không kết nối được máy chủ nên Trương Thanh Vui làm thay. Máy chủ cần có mã sửa lỗi "Hủy nộp" ([PR119]) mới dọn được từ giao diện, xem [biên bản T1–T7](../kiem-thu/ra-soat-d3-muc-15-16-tuan-8.md).
- Chỉ cài mã đã gộp vào `master`: `5d1208c` là merge commit của PR119 (gộp 03/12 04:10 UTC). Bản trước trên máy chủ là `cbb35db` (nhánh logo, cài 03/12 02:21 UTC), nên lần cài này còn đưa lên [PR118] (bỏ nhãn trạng thái, đổi thứ tự Tab trang đăng nhập) và bản `master` của [PR117] (logo).

## 1. Cách làm

1. Dựng giao diện từ `origin/master` `5d1208c` trên máy cá nhân (`npm ci`, `npm run build`), vì máy chủ không có Node.
2. Đóng gói `server/`, `deploy/`, `dist/` bằng `git archive` và `dist/`, gửi `scp` lên `~/studytask-deploy-5d1208c.tar.gz`. SHA256 gói `c09d1184…` khớp ở hai đầu.
3. Giải nén vào `~/studytask-deploy-5d1208c`, đổi CRLF thành LF cho tệp văn bản như script `trien-khai-tu-may-ca-nhan.ps1`.
4. Trương Thanh Vui chạy `sudo bash deploy/deploy.sh --prebuilt` trong thư mục đó lúc khoảng **04:17:48 UTC** (11:17 giờ Việt Nam; API khởi động lại lúc này).
5. So hash và kiểm tra dịch vụ ([kết quả](bang-chung/2026-12-03/so-hash-sau-cai-5d1208c.txt)); chạy `smoke_live.py` của `master` ([kết quả](bang-chung/2026-12-03/smoke-live-sau-cai-5d1208c.txt)); ghi một dòng vào `~/deploy-log.txt`.

## 2. Kết quả

| Mục | Kết quả |
|---|---|
| API `studytask_api.py` | **Khớp** `master` (`9ddac62c…`); trước khi cài là `db9bc1bc…` (bản `cbb35db`) |
| Giao diện | **5/5 tệp khớp** bản dựng (`index.html`, 2 tệp trong `assets/`, 2 ảnh logo) |
| `studytask-api.service`, nginx | Khớp tệp trong repo, không đổi so với lần trước |
| Dịch vụ | `studytask-api`, `nginx`, `cloudflared` đều `active`; API trả lời; nginx và web qua Internet trả 200 |
| `smoke_live.py` | **ĐẠT** 18/18 |
| Nhật ký API từ 04:17 UTC | 0 dòng mã 500 hoặc Traceback |
| Đường lùi | Giao diện trước ở `/var/www/studytask.prev` |

## 3. Chưa đo

- **`deploy/kiem-chung-master.sh`** chưa chạy. Với commit dùng Vite, script dựng lại giao diện trên máy chủ và cần Node, mà máy chủ không có. Phần này thay bằng so hash tệp với bản dựng trên máy cá nhân (mục 2): chứng minh máy chủ đúng bản đóng gói từ `5d1208c`, nhưng không độc lập với máy cá nhân như script. Hai bản dựng từ cùng commit trên hai máy có thể khác byte nếu phiên bản Node hoặc gói khác nhau.

## 4. Kiểm tra trên web thật sau khi cài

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
