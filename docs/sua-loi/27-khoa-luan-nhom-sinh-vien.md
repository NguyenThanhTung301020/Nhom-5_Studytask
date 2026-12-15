# 27 – Khóa luận theo nhóm 1–3 sinh viên, có sinh viên khóa trước làm lại

Bổ sung cho [26](26-khoa-luan-tai-khoan-va-tep-minh-chung.md) (15/12/2026).

## Vấn đề
Mỗi khóa luận chỉ gắn được một sinh viên, bộ nạp mẫu tạo đúng một khóa luận cho mỗi sinh viên của một khóa. Thực tế một đề tài có 1–3 sinh viên, và có sinh viên khóa trước (còn nợ môn hoặc bảo vệ chưa đạt) làm lại cùng đợt.

## Thay đổi
- `theses/{id}` thêm `members` (1–3 mục `uid`, `studentId`, `name`). `studentUid`, `studentId`, `studentName` là người đứng đầu nhóm, nên khóa luận cũ vẫn đọc được.
- Máy chủ kiểm tra: 1–3 tài khoản sinh viên khác nhau, người đầu trùng `studentUid`. Mọi thành viên mở được tệp minh chứng; ra khỏi nhóm thì hết quyền.
- Trang Khóa luận và Dashboard hiện đủ thành viên; Phòng Đào tạo thêm, bớt sinh viên khi công bố hoặc sửa.
- `scripts/seed_theses.py`: chia nhóm ngẫu nhiên 1–3 người cùng ngành; xếp cả sinh viên khóa liền trước; `--lam-lai N` tạo tài khoản sinh viên **mẫu** nếu khóa trước chưa đủ N người; `--remove` gỡ cả đợt nạp cũ và tài khoản mẫu.
- Không lưu lý do làm lại (nợ môn, bảo vệ chưa đạt) vì mọi người đăng nhập đều xem được danh sách khóa luận.

## Kiểm chứng
- `tests/server/test_theses.py` đạt; `npm run test:logic` 288/288; ESLint không báo lỗi; build thành công.
- Giao diện (máy chủ thử): chọn trùng người thì không lưu được, tối đa 3 ô, hai thành viên tải được tệp, sinh viên ngoài nhóm không thấy liên kết.
- Chạy thử trên bản sao dữ liệu máy chủ (đã xóa sau khi thử): gỡ 200 khóa luận mẫu, nạp lại 123 khóa luận (47 một người, 45 hai người, 31 ba người) cho 200 sinh viên khóa 2022-2026 và 30 sinh viên khóa 2021-2025 tạo mới.

## Khi triển khai
Gộp và cài bản này trước, rồi mới nạp lại (máy chủ bản cũ không cho thành viên thứ hai, thứ ba mở tệp):

```
python3 scripts/seed_theses.py --data-dir /var/lib/studytask --remove
python3 scripts/seed_theses.py --data-dir /var/lib/studytask --lam-lai 30
```
