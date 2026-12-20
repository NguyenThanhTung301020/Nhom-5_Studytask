# 18. Liên hệ: phòng ban, giảng viên, gửi kèm minh chứng

Việc ngoài kế hoạch tuần 10. Nhánh `feat/lien-he-phong-ban-giang-vien`, cắt từ `origin/master` a47a672.

## Yêu cầu

Sinh viên có việc cần liên hệ phòng ban và giảng viên: mở rộng trang Liên hệ cho các vai trò đó và thêm nút liên hệ trực tiếp ở các trang liên quan. Chốt thêm: Quản trị viên, Đào tạo, Tài chính dùng hộp thư chung; giảng viên có hộp thư riêng và nhắn riêng được cho sinh viên khi cần; gửi kèm được ảnh và tệp để khiếu nại, xin hỗ trợ.

## Trước khi sửa

- Trang Liên hệ chỉ có khung chat giữa người dùng và Admin; phòng ban và giảng viên không nhận được tin.
- Trang Xét tốt nghiệp có nút "Nhắn Phòng Đào tạo / Admin" nhưng tin chỉ tới Admin.
- Không gửi kèm được tệp.

## Quy tắc mới

| Người dùng | Gửi được cho | Hộp thư đến |
|---|---|---|
| Sinh viên | Admin, Đào tạo, Tài chính, giảng viên đang dạy mình | không có |
| Giáo viên | Admin, Đào tạo, Tài chính; nhắn trước sinh viên mình đang dạy | riêng của mình |
| Đào tạo, Tài chính | Admin | chung của phòng |
| Admin | trả lời, hoặc nhắn trước như cũ | chung của Admin |

- Chỉ người hỏi và bên nhận đọc được tin và tệp. Admin không đọc được tin gửi phòng ban hay giảng viên.
- Giáo viên nhắn trước được sinh viên mình đang dạy: nút "Nhắn sinh viên" trong hộp thư đến, hoặc "Nhắn riêng" ở trang Hồ sơ sinh viên. Tin này cũng chỉ hai người đọc được.
- Phòng Đào tạo, Tài chính chỉ trả lời người đã nhắn, không nhắn trước.
- Sinh viên không còn học giảng viên nào đó thì vẫn xem được tin cũ nhưng không gửi thêm.
- Tin cũ nằm ở hộp thư Admin.
- Đính kèm: ảnh, PDF, Word, Excel, txt, zip; tối đa 5 tệp mỗi tin, 10 MB mỗi tệp, 30 tệp mỗi ngày.

## Nút liên hệ

Nút chọn sẵn nơi nhận và điền sẵn dòng ngữ cảnh; người dùng tự bấm gửi.

| Trang | Nơi nhận | Ai thấy |
|---|---|---|
| Môn học | giảng viên của môn | sinh viên |
| Bảng điểm | giảng viên từng môn; Đào tạo | sinh viên |
| Xét tốt nghiệp | Đào tạo, Tài chính, Admin | sinh viên |
| Học phí | Tài chính | sinh viên |
| Quy chế điểm | Đào tạo | sinh viên, giáo viên |
| Hồ sơ sinh viên | sinh viên trên thẻ (nhắn riêng) | giáo viên |
| Tin tức, Biểu mẫu | phòng đăng mục đó | sinh viên, giáo viên |

Mục thuộc "Thông báo chung" không có nút. Trang Chương trình đào tạo chỉ Đào tạo và Admin mở được nên không đặt nút.

## Máy chủ

- Bảng `chat` thêm cột `box` (nơi nhận), tự thêm khi API khởi động; bảng mới `chat_files`.
- Thêm `GET /api/chat/boxes`, `GET /api/chat/students`, `POST /api/chat/upload`, `GET /api/files/chat/<mã>`.
- Tệp nằm ở `$STUDYTASK_DATA/chat-files/`, ngoài `uploads/`, chỉ tải qua API sau khi kiểm tra quyền.
- Xóa tài khoản thì xóa hội thoại người đó đã hỏi kèm tệp. Tin người khác đã gửi cho họ vẫn còn trong lịch sử người gửi.
- Không sửa `can()`.

## Khi cài lên máy chủ

- Không cần đổi nginx.
- Phải cập nhật cả script sao lưu theo `deploy/backup/studytask-backup.sh`, nếu không thư mục `chat-files` không được sao lưu.
- Sao lưu CSDL trước khi cài vì bảng `chat` đổi cấu trúc.

## Kiểm tra

- `npm run lint` đạt; `npm run test:logic`: 273/273 đạt; `npm run build` đạt.
- Tệp mới `tests/server/test_contact.py` (quyền gửi, đọc, tệp đính kèm, nâng cấp CSDL cũ) đạt, đã thêm vào CI. Các test máy chủ liên quan tới chat và tài khoản đạt.
- Chạy thử cục bộ bằng dữ liệu tạm, khổ 375 px: sinh viên bấm "Nhắn giảng viên" ở Môn học, gửi ảnh và PDF; giảng viên mở được trong hộp thư. Các nút hiện đúng ở bảy trang, không trang nào cuộn ngang.
- Chưa chạy được trên máy làm việc: `npm run test:e2e` (chưa tải trình duyệt Playwright), `test_backup_library.sh` (thiếu `rsync`); chờ CI.
- ~~Chưa chạy: web đã cài trên máy chủ. Bước sao lưu `chat-files` chưa có test.~~ **Cập nhật 20/12:** đã gộp ([PR139], 09/12) và cài lên máy chủ ngày 09/12 (`c678eb2`). **Chưa thử trên web đã cài**; bước sao lưu `chat-files` vẫn chưa có test.
- Đã [thử trên web thật](../kiem-thu/kiem-thu-web-that-tuan-12.md) ngày 20/12: nút liên hệ và hộp thư theo vai trò hiển thị đúng; chưa gửi tin, chưa thử tệp đính kèm.

[PR139]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/139
