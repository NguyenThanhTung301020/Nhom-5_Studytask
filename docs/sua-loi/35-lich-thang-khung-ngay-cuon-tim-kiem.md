# 35. Lịch theo tháng: khung ngày đang chọn cuộn được, có ô tìm và thu gọn

Việc ngoài kế hoạch tuần. Nhánh `fix/lich-thang-khung-mon`, cắt từ `origin/master` bc4f71e.

## Hiện tượng

- Trên máy tính, đăng nhập Admin: khung bên phải (lịch của ngày đang chọn) liệt kê hàng chục lớp nên dài hơn lưới tháng rất nhiều; lưới tháng bên trái kết thúc sớm và để lại khoảng trắng lớn bên dưới.
- Muốn xem hết lớp trong ngày phải cuộn cả trang, không tìm nhanh được một môn, phòng hay giảng viên.

## Nguyên nhân

`pages/MonthCalendar.js` hiện toàn bộ lớp của ngày đang chọn thành một danh sách không giới hạn chiều cao. Với sinh viên, giáo viên mỗi ngày chỉ vài lớp nên không thấy vấn đề; Admin xem lịch toàn trường nên một ngày có hàng chục lớp.

## Cách sửa

- `pages/MonthCalendar.js`:
  - Khung ngày đang chọn cao bằng lưới tháng (màn hình từ 1200 px, hai cột đứng cạnh nhau) và tự cập nhật khi lưới đổi kích thước; danh sách lớp cuộn bên trong khung. Màn hình hẹp hơn thì hai phần xếp dọc, danh sách cao tối đa 480 px rồi cuộn.
  - Ô tìm theo môn, mã môn, phòng, giảng viên; gõ không dấu cũng được (dùng lại `foldText` trong `utils/library.js`). Huy hiệu cạnh ngày hiện số lớp khớp trên tổng số.
  - Bấm tiêu đề ngày hoặc nút mũi tên để thu gọn, mở danh sách.

Không đổi dữ liệu lịch học, lịch thi, phân quyền hay cách lưu.

## Kiểm tra

- ESLint không có lỗi, `npm run test:logic` đạt 306/306. Chưa thêm kiểm thử tự động riêng cho khung ngày.
- Chạy với API tạm trên máy, tài khoản Admin, dữ liệu mẫu 11 môn và 28 lớp (16 lớp vào thứ Năm):

| Cỡ màn hình / thao tác | Kết quả |
|---|---|
| 1440 px, chọn ngày có 16 lớp | Lưới tháng và khung ngày cùng cao; danh sách cuộn bên trong, trang không còn khoảng trắng |
| Gõ `he dieu hanh` | Còn 2 lớp Hệ điều hành, huy hiệu `2/16` |
| Bấm thu gọn | Khung còn một dòng "16 lịch trong ngày. Bấm để mở danh sách." |
| 375 px | Hai phần xếp dọc, danh sách cuộn trong khung |

## Giới hạn

- **Cập nhật 21/12:** đã gộp ([PR172], 17/12) và cài lên máy chủ (có trong bản cài `ff74a49`, 18/12). Đã [thử trên web thật](../kiem-thu/kiem-thu-web-that-viec6-tuan-12.md#biên-bản-35-lịch-theo-tháng-khung-ngày-cuộn-được-ô-tìm-và-thu-gọn-pr172) bằng tài khoản Quản trị viên: khung ngày cao bằng lưới tháng và cuộn bên trong, tìm không dấu, thu gọn/mở, khổ hẹp đều đạt. Chưa thử trên điện thoại thật.
- Ô tìm chỉ tìm trong ngày đang chọn.

[PR172]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/172
