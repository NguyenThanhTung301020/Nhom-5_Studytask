# Sửa lỗi: trang Hồ sơ SV-GV thiếu email, số điện thoại; Admin không cần trang này (02/12/2026)

Phát sinh ngoài kế hoạch, do người dùng nêu ngày 02/12/2026.

## Hiện tượng

- Giáo viên mở **Hồ sơ SV-GV** chỉ thấy tên, khóa, lớp. Thứ họ cần để liên hệ sinh viên là số điện thoại và email thì không có.
- Admin đã có **Bảng quản trị** (tìm, xem, sửa tài khoản) nên trang này trùng việc.
- Tab **Giáo viên** (chỉ Admin và phòng ban thấy) gần như không dùng tới.

## Nguyên nhân

Trang đọc danh sách chung `GET /api/doc/user`. Danh sách này không có email: email nằm ở hồ sơ riêng (`userData.profile.email`) và email đã xác thực (`contact_email`). Cả hai chỉ chủ tài khoản và Admin đọc được, nên giáo viên không có đường nào lấy được. Số điện thoại có trong danh sách chung nhưng chỉ khi tài khoản đã được đồng bộ, nên nhiều thẻ trống.

## Cách sửa

| Việc | Nơi sửa |
|---|---|
| Điểm cuối mới `GET /api/directory`: trả email, số điện thoại, mã số, khoa, ngành của sinh viên. Giáo viên chỉ nhận sinh viên thuộc lớp học phần mình dạy (cùng quy tắc `teaches_student` với nhật ký hoạt động); Admin, Đào tạo, Tài chính nhận tất cả; sinh viên bị từ chối. Email lấy từ hồ sơ, không có thì lấy email đã xác thực. Không trả GPA, học kỳ hay dữ liệu học tập, không trả thông tin giáo viên | `server/studytask_api.py` |
| Thẻ sinh viên hiện MSSV, khóa, lớp, khoa, ngành, số điện thoại (chỉ hiển thị, không gắn liên kết gọi: thiết bị không hỗ trợ gọi sẽ báo lỗi), email (bấm để gửi thư), môn học; ô trống ghi "Chưa cập nhật". Tìm theo tên, lớp, email, số điện thoại, MSSV. Báo lỗi nếu không tải được liên hệ | `pages/Directory.js`, `utils/firebase.js` |
| Bỏ tab Giáo viên | `pages/Directory.js` |
| Admin không còn mục này trong menu và không vào được trang | `utils/constants.js`, `app.js` |
| Nút **Nhập danh sách lớp** của Admin chuyển sang tab Quản lý tài khoản (trước nằm ở trang vừa bỏ). Phòng Đào tạo vẫn nhập ở trang Hồ sơ sinh viên | `pages/Admin.js` |

## Kiểm thử

- `tests/server/test_directory.py` (mới, có trong CI): 13 kiểm tra về phạm vi (giáo viên chỉ nhận sinh viên lớp mình, Admin/Đào tạo/Tài chính nhận tất cả, sinh viên 403, chưa đăng nhập 401), thứ tự lấy email và số điện thoại, không lộ GPA hay email giáo viên.
- Toàn bộ `tests/server/test_*.py` và `npm run test:logic` (212) đều đạt trên máy Windows; `eslint` không có lỗi mới.
- Thử trên trang chạy máy cục bộ với dữ liệu tạm: giáo viên thấy 2 sinh viên lớp mình (không thấy sinh viên lớp khác) cùng email, số điện thoại, MSSV; Admin không còn mục Hồ sơ trong menu, mở được hộp nhập danh sách lớp ở Quản trị.

## Chưa kiểm chứng

- ~~Chưa chạy trên máy chủ thật (chưa gộp, chưa cài).~~ **Cập nhật 20/12:** đã gộp ([PR110], 02/12) và cài lên máy chủ ngày 02/12 (`09b2518`).
- Danh sách này phụ thuộc sinh viên đã điền email, số điện thoại ở trang Hồ sơ cá nhân; ai chưa điền sẽ thấy "Chưa cập nhật".
- Phòng Tài chính vẫn thấy trang (xem toàn bộ sinh viên). Nếu không cần, bỏ vai trò `finance` ở `utils/constants.js`.

[PR110]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/110
