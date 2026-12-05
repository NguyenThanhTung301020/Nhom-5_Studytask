# 14 – Trang Thống kê: lọc theo học kỳ, biểu đồ theo môn dạng thanh ngang

Việc ngoài kế hoạch tuần 10 (05/12/2026). Nhánh `fix/thong-ke-bieu-do-bai-tap`, commit `06d8c51`.

## Vấn đề
Hai biểu đồ "Deadline theo Môn học" và "Bài tập theo Môn học & Loại" vẽ mọi môn trên một trục ngang. Hệ thống nay có rất nhiều học phần: một giáo viên dạy cùng một môn ở nhiều khóa và nhiều học kỳ, cộng với các môn đã kết thúc. Kết quả là hàng chục cột dính nhau, nhãn xoay nghiêng khó đọc, nhiều tên môn trùng nhau, phần lớn cột bằng 0.

## Cách sửa (`pages/Statistics.js`)
- Thêm ô lọc học kỳ ở đầu trang. Mặc định là học kỳ hiện tại; nếu học kỳ này chưa có môn thì lấy học kỳ gần nhất có dữ liệu. Có lựa chọn "Tất cả học kỳ". Các thẻ tổng quan, biểu đồ tròn, tiến độ và điểm trắc nghiệm trung bình đều tính theo học kỳ đã chọn. Dùng lại `termChoices`, `defaultTermSel`, `inTerm` trong `utils/scope.js` như các trang khác.
- Khi xem học kỳ hiện tại có ô "Ẩn môn đã kết thúc (n)", mặc định bật (môn có `trangThai = da-ket-thuc`). Muốn xem môn đã đóng thì chọn học kỳ cũ hoặc "Tất cả học kỳ".
- Hai biểu đồ theo môn đổi sang thanh ngang xếp chồng, mỗi môn một hàng, chỉ giữ môn có dữ liệu, môn nhiều nhất lên đầu. Mặc định 12 môn, có nút "Hiện tất cả n môn". Chiều cao tự co theo số hàng.
- Môn trùng tên trong cùng danh sách được thêm khóa (hoặc mã môn) vào nhãn; rê chuột hiện tên đầy đủ, khóa và học kỳ.

## Giới hạn
- Bộ lọc dùng học kỳ của học phần; deadline và bài tập không gắn học phần nào sẽ không được tính. Môn dữ liệu cũ chưa gắn năm học luôn hiện.
- Trang chưa lọc theo khóa hay lớp; nếu sau này cần chọn riêng một lớp thì thêm ô lọc cùng kiểu.

## Kiểm tra
- `npm run test:logic` 266/266 đạt, `npx eslint pages/Statistics.js` không lỗi mới, `npm run build` đạt.
- Trên trình duyệt (bản Vite cục bộ, chế độ `?offline=1`, tài khoản admin) với dữ liệu giả 96 môn, 4 học kỳ, nhiều môn trùng tên: học kỳ hiện tại hiện 18 môn sau khi ẩn 6 môn đã kết thúc; bấm "Hiện tất cả" thì biểu đồ dài ra đúng; nhãn trùng tên có thêm khóa. Chưa thử với dữ liệu thật trên máy chủ; chưa thử riêng tài khoản giáo viên và sinh viên.
