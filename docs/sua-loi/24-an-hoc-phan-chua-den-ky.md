# 24. Ẩn học phần chưa đến kỳ ở bảng điểm và ô chọn môn

Việc 8 tuần 11. Nhánh `fix/tuan11-viec8-an-mon-chua-den-ky`, cắt từ `origin/master` d2c2464.

## Hiện tượng

- Bảng điểm của giáo viên (Quản lý lớp học) và ô chọn môn ở Quy chế điểm, Deadline, Trắc nghiệm liệt kê cả học phần của học kỳ chưa tới.
- Trang Bảng điểm của sinh viên ghi "Đang học" cho học phần chưa đến kỳ và cộng tín chỉ của chúng vào "Tín chỉ đang học".

## Nguyên nhân

Trang Môn học đã mặc định lọc theo học kỳ hiện tại, các chỗ còn lại dùng thẳng toàn bộ danh sách học phần của người đang đăng nhập. `utils/transcript.js` coi mọi học phần chưa có điểm và chưa kết thúc là "đang học".

## Cách sửa

- `utils/scope.js`: thêm `isUpcoming` (học kỳ của học phần sau học kỳ hiện tại; học phần chưa gắn năm học thì theo `trangThai = ke-hoach`) và `openedSubjects`. Xác định theo ngày nên sang học kỳ mới không phải sửa dữ liệu.
- `components/GradeBook.js`, `pages/GradingPolicy.js`, `pages/Deadlines.js`, `pages/Quiz.js`: ô chọn môn và bảng điểm dùng `openedSubjects`. Khi sửa deadline hoặc đề đã gắn với học phần chưa đến kỳ, học phần đó vẫn có trong ô chọn.
- `utils/transcript.js`: bỏ học phần chưa đến kỳ và chưa có điểm khỏi bảng điểm; đã có điểm thì vẫn hiện.

Chương trình đào tạo, cách tính điểm, phân quyền và dữ liệu trên máy chủ không đổi.

## Kiểm tra

- `npm run test:logic` đạt 282/282, gồm 3 ca mới trong `tests/logic.test.mjs`; ESLint không báo lỗi; build thành công.
- Chạy bản build với API tạm trên máy, dữ liệu mẫu gồm một học phần học kỳ 1 và một học phần học kỳ 2 năm học 2026-2027, ngày thử 14/12/2026:

| Vai trò | Trang đã mở | Học phần học kỳ 2 |
|---|---|---|
| Giáo viên | Quy chế điểm (mở ô chọn), Deadline, Trắc nghiệm, Quản lý lớp học (Bảng điểm), Môn học | Không hiện |
| Sinh viên | Bảng điểm, Quy chế điểm (mở ô chọn), Trắc nghiệm | Không hiện |

## Giới hạn

- ~~Chưa thử trên web thật.~~ **Cập nhật 20/12:** đã gộp ([PR156], 14/12) và cài ngày 15/12 (`e888799`). **Vẫn chưa thử trên web thật.**
- Đã [thử trên web thật](../kiem-thu/kiem-thu-web-that-tuan-12.md) ngày 20/12: giáo viên không thấy học phần chưa đến kỳ ở Quy chế điểm và Bảng điểm; phía sinh viên và ô chọn ở Deadline, Trắc nghiệm chưa kiểm được.
- Mục "Theo dõi hoạt động" ở Quản lý lớp học, Lịch học và Lịch theo tháng không nằm trong phạm vi việc này.

[PR156]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/156
