# 21. Sinh viên đọc được cả danh sách tài khoản

Nhận xét số 4 của giáo viên phản biện: "mật khẩu lưu dạng văn bản thuần, collection user ai cũng đọc được" ([Bảng 2](../phan-tich/01-nhan-xet-gvhd-gvpb.md)). Phần mật khẩu đã xong từ trước; tài liệu này là phần danh sách `user`. Cũng là vấn đề V-13 trong [báo cáo dữ liệu lớp học](../ngoai-ke-hoach/du-lieu-lop-hoc/03-van-de-logic-phat-sinh.md).

Nhánh `fix/tuan10-thu-hep-danh-sach-user`, cắt từ `origin/master` b5f81f4.

## Hiện tượng

Ngày 10/12/2026, đăng nhập web thật bằng một tài khoản sinh viên rồi gọi `GET /api/doc/user` nhận được 1.231 tài khoản: họ tên, tên đăng nhập, vai trò, lớp, MSSV. Không có mật khẩu; số điện thoại đang trống, nhưng nếu ai điền thì cũng lộ theo.

## Nguyên nhân

`can('read', 'user', …)` trong `server/studytask_api.py` cho đọc khi đã đăng nhập, không xét vai trò. Giao diện gọi danh sách này cho mọi vai trò ngay sau khi đăng nhập (`app.js`).

## Giao diện cần gì

| Vai trò | Nơi dùng | Cần |
|---|---|---|
| Sinh viên | Trang Môn học, dòng giảng viên của từng môn | Họ tên giáo viên dạy môn đó |
| Giáo viên | Hồ sơ SV-GV, Quản lý lớp, Bảng điểm, Báo cáo lớp, xếp lịch | Danh sách sinh viên và giáo viên |
| Admin, Đào tạo, Tài chính | Quản trị, Học phí, Chương trình đào tạo, Tổng quan | Toàn bộ danh sách |

Trang Liên hệ của sinh viên lấy danh sách giáo viên từ `/api/chat/boxes`, không dùng danh sách này.

## Cách sửa

| Yêu cầu | Sinh viên | Nhân viên |
|---|---|---|
| `GET /api/doc/user` | Hồ sơ của mình, cộng `id`, `name`, `role`, `subjectIds` của giáo viên dạy mình (`subjectIds` chỉ gồm môn của sinh viên đó) | Như cũ |
| `GET /api/doc/user/{uid}` | Chỉ của mình; người khác trả 403 | Như cũ |

Tài khoản có vai trò lạ hoặc không có hồ sơ chỉ đọc được hồ sơ của mình. Chưa đăng nhập thì danh sách rỗng như trước.

Giữ nguyên đường dẫn và dạng dữ liệu, nên giao diện không phải đổi và bản giao diện cũ còn lưu trong máy người dùng vẫn chạy.

## Kiểm thử

- `tests/server/test_user_list_scope.py` (mới, có bước trong CI).
- `tests/server/test_assign_avatars.py`: trước đây dùng phiên sinh viên để đọc cả danh sách, nay dùng phiên Admin.
- `tests/server/smoke_live.py`: khi có tài khoản sinh viên thử (`SMOKE_USER`, `SMOKE_PASS`), kiểm tra thêm trên web thật là danh sách đã thu hẹp.

Máy làm việc không có Python và Node nên **chưa chạy kiểm thử nào trên máy**; chờ CI.

## Thử lại trên web thật (tuần 11)

Ngày 16/12/2026, Trần Đức Tùng đăng nhập https://sutdytask.io.vn bằng tài khoản sinh viên thử:

- `GET /api/doc/user` trả 6 tài khoản (trước khi sửa: 1.231), gồm hồ sơ của mình và 5 giáo viên.
- Hồ sơ giáo viên chỉ có `id`, `name`, `role`, `subjectIds`.
- `GET /api/doc/user/{uid}` của người khác trả 403.
- Trang Môn học vẫn hiện tên giảng viên: Đạt.
- Minh chứng: [ảnh Console](../kiem-thu/anh/viec9-web-that-tuan-11/01-console-danh-sach-tai-khoan.png), [ảnh trang Môn học](../kiem-thu/anh/viec9-web-that-tuan-11/05-mon-hoc.png).

## Giới hạn

- Giáo viên vẫn nhận cả danh sách tài khoản, vì nhiều trang của giáo viên lọc từ danh sách này ở trình duyệt.
- Sinh viên có hồ sơ cũ thiếu `subjectIds` được coi là học mọi môn, nên thấy họ tên của mọi giáo viên.
- Sửa ở API máy chủ: đã có hiệu lực trên web thật (thử ngày 16/12/2026).
