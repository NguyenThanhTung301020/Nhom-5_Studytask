# 20. Quy chế điểm: chọn môn bằng ô mở ra có tìm kiếm

Việc ngoài kế hoạch tuần 10. Nhánh `fix/giao-dien-quy-che-diem`, cắt từ `origin/master` 6c28080, commit `b4a6f32`.

## Hiện tượng

- Trên máy tính: danh sách môn ở cột trái dài hàng chục dòng, khung chi tiết bên phải ngắn, nên trang bị kéo dài và để lại khoảng trống lớn bên phải.
- Trên điện thoại và màn hình vừa: danh sách môn xếp chồng lên trên, phải kéo hết danh sách mới tới phần cột điểm của môn.

## Nguyên nhân

`pages/GradingPolicy.js` hiện toàn bộ môn thành một danh sách không giới hạn chiều cao. Khi dữ liệu chỉ có vài môn thì không thấy vấn đề; nay có nhiều môn nên danh sách dài hơn hẳn phần chi tiết. Dưới 992 px, hai cột xếp dọc nên danh sách đẩy phần chi tiết xuống cuối trang.

## Cách sửa

- `components/SubjectPicker.js` (mới): ô chọn môn, bấm để mở hoặc đóng. Tìm theo tên hoặc mã môn, gõ không dấu cũng được (dùng lại `matchesText` trong `utils/adminFilter.js`). Mỗi dòng vẫn có chấm màu, mã môn, số tín chỉ và biểu tượng hợp lệ hoặc cảnh báo. Chọn xong, bấm ra ngoài hoặc nhấn Esc thì đóng; dùng được phím mũi tên và Enter.
- `pages/GradingPolicy.js`: bỏ cột danh sách môn, đặt ô chọn lên đầu trang. Màn hình từ 1400 px trở lên, khung "Tỉ lệ điểm" và "Cột bài tập tính điểm" nằm cạnh nhau; hẹp hơn thì xếp dọc, với Quản trị viên khung cột bài tập lên trước.
- `style.css`: danh sách trong ô cao tối đa 340 px (hoặc 45% chiều cao màn hình) và tự cuộn.

Không đổi cách tính điểm, phân quyền hay cách lưu.

## Kiểm tra

- ESLint không có lỗi, `npm run test:logic` đạt 273/273, build thành công. Chưa thêm kiểm thử tự động riêng cho ô chọn môn.
- Chế độ demo (`?offline=1`) với 25 và 65 môn, các cỡ 360, khoảng 800, 1366, 1440 và 1720 px: ở 360 px trang không cuộn ngang, ô chọn môn và phần tỉ lệ điểm hiện ngay ở màn hình đầu.

| Vai trò | Kết quả |
|---|---|
| Quản trị viên | Lưu được cột tính điểm và tỉ lệ |
| Phòng Đào tạo | Có nút lưu tỉ lệ; nút chọn cột bị khóa |
| Giáo viên | Chỉ thấy môn mình dạy; có nút lưu cột tính điểm |
| Sinh viên | Chỉ thấy môn mình học; chỉ xem |

## Giới hạn

- **Cập nhật 21/12:** đã gộp ([PR145], 10/12) và cài lên máy chủ (có trong bản cài `e888799`, 15/12). Đã [thử trên web thật](../kiem-thu/kiem-thu-web-that-viec6-tuan-12.md#biên-bản-20-quy-chế-điểm-ô-chọn-môn-pr145) bằng tài khoản Quản trị viên, Phòng Đào tạo, giáo viên, sinh viên: ô chọn môn, tìm không dấu, phím mũi tên, Enter, Esc, bố cục hai khung và khổ hẹp đều đạt. Chưa thử trên điện thoại thật.
- Ở khoảng 1440 px, chữ trên nút "Điểm BT" và "Chuyên cần" xuống hai dòng. **Kiểm lại 21/12 trên web thật: vẫn còn** ([ảnh](../kiem-thu/anh/web-that-viec6-tuan-12/20-ad-06-nut-1440px.png)).

[PR145]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/145
