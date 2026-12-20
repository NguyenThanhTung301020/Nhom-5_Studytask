# 16. Tin tức và Thông báo: quyền đăng, loại thông báo, lưu trữ công văn

Việc ngoài kế hoạch tuần 10. Nhánh `fix/tuan10-ngoai-ke-tin-tuc-bieu-mau`, cắt từ `origin/master` 9073caf, đã cập nhật lên d7489ff (PR #135).

## Trước khi sửa

- Giáo viên nào cũng đăng, sửa, xóa được tin và biểu mẫu; máy chủ cũng cho ghi.
- Phòng Tài chính không đăng được. Phòng Đào tạo được máy chủ cho ghi nhưng giao diện không hiện nút.
- Tệp biểu mẫu nằm ở `/uploads/` công khai.

## Quy tắc mới

| Người dùng | Được đăng | Sửa, xóa |
|---|---|---|
| Admin | mọi lĩnh vực | mọi mục |
| Phòng Đào tạo | Đào tạo | mọi mục lĩnh vực Đào tạo |
| Phòng Tài chính | Tài chính | mọi mục lĩnh vực Tài chính |
| Giáo viên được phân công | lĩnh vực Admin tích | chỉ bài do mình đăng |
| Giáo viên khác, sinh viên | không | không |

- Admin phân công ở Quản trị → danh sách người dùng → mở giáo viên → "Được đăng Tin tức, Thông báo, Biểu mẫu" (trường `postScopes`). Giáo viên đã đăng nhập sẵn phải tải lại trang mới thấy nút.
- Lĩnh vực: Thông báo chung, Đào tạo, Tài chính. Mục cũ chưa có lĩnh vực được coi là Thông báo chung: phòng ban không sửa được, Admin sửa và gán lại được.
- Tên đơn vị đăng của người không phải Admin do máy chủ bắt buộc (tên phòng, hoặc họ tên giáo viên).
- Máy chủ chỉ kiểm được lĩnh vực đã gắn, không kiểm nội dung bài có đúng phạm vi hay không.

## Giao diện

- Đổi tên mục "Tin tức" thành "Tin tức và Thông báo".
- Chuyên mục Thông báo có thêm loại: khảo sát tổng kết cuối kỳ; đăng ký làm lại thẻ (sinh viên, thư viện); tạm ngưng phòng thực hành, trung tâm. Giáo viên được phân công "Thông báo chung" đăng được cả ba loại.
- Thêm chuyên mục "Học phí, tài chính" cho tin và biểu mẫu.
- Mỗi tin đính kèm tối đa 5 tệp PDF, Word, Excel, JPG, PNG, mỗi tệp 10 MB. Tab "Lưu trữ" liệt kê mọi tệp, tìm theo tên, lọc theo năm và lĩnh vực.

## Máy chủ

- `can()` cho `sharedData/global`: so bản cũ và mới của `news`, `forms`, chỉ kiểm các mục thay đổi. Phòng Tài chính không ghi được khóa nào khác.
- `/api/upload?purpose=notice` lưu vào `uploads/notices/`; `/api/files/notices/<tên>` cho mọi tài khoản đã đăng nhập, người ngoài nhận 401.
- Tệp gỡ khỏi tin vẫn còn trên đĩa. Biểu mẫu cũ giữ nguyên đường dẫn công khai.

## Khi cài lên máy chủ

Phải cập nhật nginx (`deploy/nginx-studytask.conf` có thêm `location ^~ /uploads/notices/`, `deploy/deploy.sh` đã chép tệp này). Nếu chỉ cập nhật web và API, nginx sẽ không tìm thấy hoặc phục vụ công khai tệp trong `uploads/notices/`.

## Kiểm tra

- `npm run test:logic`: 270/270 đạt. `npx eslint .`: 0 lỗi, 1 cảnh báo có sẵn ở `tests/firestore.rules.deep.test.mjs`. `npx vite build` đạt.
- `tests/server/test_*.py` đạt, có tệp mới `test_notices.py` (45 mục).
- Chạy thử cục bộ bằng dữ liệu tạm, khổ 375 px: Phòng Tài chính đăng tin kèm công văn, Admin phân công giáo viên, giáo viên đăng thông báo tạm ngưng, Phòng Đào tạo thêm biểu mẫu kèm tệp, sinh viên xem tab Lưu trữ. Không trang nào cuộn ngang.
- `npm run test:e2e` (Playwright, PR #135): 3/3 đạt, chạy bằng Chrome cài sẵn trên máy; trên CI chạy bằng Chromium.
- ~~Chưa chạy: cấu hình nginx thật và web đã cài.~~ **Cập nhật 20/12:** đã gộp ([PR136], 07/12) và cài lên máy chủ ngày 08/12 (`9bc445f`). **Chưa thử trên web đã cài.**
- Đã [thử trên web thật](../kiem-thu/kiem-thu-web-that-tuan-12.md) ngày 20/12 (sinh viên, giáo viên, Đào tạo, Admin): quyền đăng đúng theo vai trò; chưa đăng bài và tải công văn thật.

[PR136]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/136
