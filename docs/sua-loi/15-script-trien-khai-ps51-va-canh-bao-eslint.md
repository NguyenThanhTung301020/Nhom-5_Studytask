# Sửa lỗi 15: script triển khai trên PowerShell 5.1 và cảnh báo ESLint (việc 3 tuần 10)

Người thực hiện: Trương Thanh Vui. Ngày: 07/12/2026. Nguồn: kế hoạch tuần 10 việc 3, nhận xét GVHD tuần 9 mục III.3.

## Vấn đề

- `scripts/van-hanh/trien-khai-tu-may-ca-nhan.ps1` gửi lệnh nhiều dòng qua tham số của `ssh`; Windows PowerShell 5.1 làm rơi dấu ngoặc kép nên lệnh trên máy chủ bị sai.
- ESLint trên `master` `c96c3a3`: **0 lỗi, 41 cảnh báo**.

## Cách sửa

**Script:** các lệnh được ghi thành `cai-dat.sh`, `kiem-tra.sh` (UTF-8 không BOM, xuống dòng LF), đóng gói cùng bản dựng; `ssh` chỉ gọi tên tệp. Nội dung các lệnh giữ như cũ.

**Cảnh báo:** xử lý theo từng tệp, còn **1** cảnh báo.

| Cách xử lý | Số cảnh báo | Tệp |
|---|---|---|
| Bỏ biến, import không dùng | 10 | `app.js`, `Admin`, `Curriculum`, `GradingPolicy`, `Quiz`, `Reports`, `Schedule`, `Subjects` |
| Sửa mảng phụ thuộc của hook | 17 | `AccountManager`, `GradeBook`, `Contact`, `Deadlines`, `Directory`, `LibraryBooks`, `MonthCalendar`, `Profile`, `Quiz`, `QuizTools`, `Statistics` |
| Giữ hành vi, tắt cảnh báo tại dòng kèm lý do | 13 | `app.js`, `AccountManager`, `ChatNotifier`, `QuickNote`, `StudyPlanner`, `Admin`, `Curriculum`, `GradingPolicy`, `Graduation` |
| Để lại | 1 | `tests/firestore.rules.deep.test.mjs` (tệp thuộc việc 2, dự kiến được bỏ) |

13 chỗ tắt cảnh báo là các hiệu ứng cố ý chỉ chạy khi mở trang hoặc khi đổi tài khoản; thêm phụ thuộc sẽ tải lại liên tục hoặc ghi đè nội dung người dùng đang nhập.

## Giới hạn

- Giao diện mới thử ở chế độ demo (`?offline=1`), chưa thử chat, đồng hồ làm bài trắc nghiệm và dữ liệu máy chủ.
- LCP và Lighthouse đo ngày 07/12: xem [kết quả đo](../kiem-thu/kiem-thu-lighthouse-tuan-10.md); LCP di động (3,46 s) chưa tốt hơn số cũ 2,9 s.

## Kiểm tra

- `npm run lint`: 0 lỗi, 1 cảnh báo. `npm run test:logic`: 266/266 đạt. `npm run build` đạt.
- Chạy thử script trên PowerShell 5.1: ba lệnh `ssh` nhận đúng nội dung; hai tệp `.sh` qua `bash -n`, không có ký tự CR.
- Mở các trang trên thanh bên và trang Hồ sơ với vai trò Admin (không có Hồ sơ), giáo viên, sinh viên: không ghi nhận lỗi trên bảng điều khiển.
- Chạy thật ngày 07/12 sau khi PR 133 gộp: cài `10786d4` bằng chính script, hỏi mật khẩu `sudo` và kết thúc đạt; `deploy-log.txt` trên máy chủ ghi `xac nhan sau trien khai: DAT`. Giao diện trùng mã băm với bản dựng, `smoke_live.py` đạt, CI `test` và `server-tests` đạt.
