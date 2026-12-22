# 36. Tin tức và Thông báo: thêm ô tìm kiếm

Việc ngoài kế hoạch tuần. Nhánh `feat/tin-tuc-tim-kiem`, cắt từ `origin/master` bc4f71e. Số 35 đã dùng cho nhánh `fix/lich-thang-khung-mon` (Lịch theo tháng), nên biên bản này đánh số 36.

## Hiện tượng

- Trang **Tin tức và Thông báo** chỉ lọc được theo chuyên mục (Tất cả, Thông báo, Học vụ, Sự kiện, Học bổng, Học phí – tài chính, Khác). Muốn tìm một tin, ví dụ hạn nộp học phí hay lịch thi, phải cuộn dò từng thẻ.
- Chỉ tab Lưu trữ có ô tìm (tìm tệp đính kèm), các tab tin không có.

## Nguyên nhân

`pages/News.js` chỉ lọc danh sách tin theo chuyên mục và loại thông báo, chưa có điều kiện tìm theo từ khóa.

## Cách sửa

- `utils/notices.js`: thêm `searchNews(news, q)`, tìm theo tiêu đề, nội dung, đơn vị đăng, loại thông báo, tên tệp đính kèm và ngày đăng (dạng dd/mm/yyyy). Không phân biệt dấu, hoa thường (dùng lại `matchesText` trong `utils/adminFilter.js`); nhiều từ thì tin phải chứa đủ các từ.
- `pages/News.js`: ô tìm có biểu tượng kính lúp ở dưới hàng chuyên mục, gợi ý "Tìm theo tiêu đề, nội dung, đơn vị đăng, tệp đính kèm…".
  - Lọc trong chuyên mục đang chọn, kết hợp với loại thông báo; đổi chuyên mục vẫn giữ từ khóa.
  - Khi đang tìm, cạnh ô hiện số tin khớp trên số tin của chuyên mục, ví dụ `4/5 tin khớp`. Không có tin nào khớp thì báo *Không có tin nào khớp "…"* thay cho câu "Chưa có tin nào."
  - Tab Lưu trữ giữ ô tìm riêng như cũ.
- `tests/logic.test.mjs`: 2 ca mới cho `searchNews`.

Không đổi cách đăng, sửa, xóa tin, phân quyền hay dữ liệu trên máy chủ.

## Kiểm tra

- ESLint không có lỗi, `npm run test:logic` đạt 308/308 (gồm 2 ca mới: từ khóa rỗng giữ nguyên danh sách; không dấu, hoa thường; nhiều từ; tìm trong nội dung, tên tệp, loại thông báo, ngày đăng; không khớp trả về rỗng).
- Chạy với API tạm trên máy, tài khoản Admin, 5 tin mẫu:

| Thao tác | Kết quả |
|---|---|
| Gõ `hoc phi` | Còn 1 tin "Nhắc hạn nộp học phí…", hiện `1/5 tin khớp` |
| Gõ `phong dao tao` | Còn 4 tin của Phòng Đào tạo, `4/5 tin khớp` |
| Gõ `29/12` (ngày trong nội dung) | Còn 1 tin "Lịch thi cuối kỳ…" |
| Gõ `khong co gi` | Báo "Không có tin nào khớp…" |
| Đang tìm `phong dao tao`, bấm tab Học vụ | Giữ từ khóa, còn 3 tin |
| Bấm tab Lưu trữ | Ô tìm tin ẩn, hiện ô tìm tệp của Lưu trữ |

## Giới hạn

- **Cập nhật 21/12:** đã gộp ([PR173], 17/12) và cài lên máy chủ (có trong bản cài `ff74a49`, 18/12). Đã [thử trên web thật](../kiem-thu/kiem-thu-web-that-viec6-tuan-12.md#biên-bản-36-tin-tức-và-thông-báo-ô-tìm-kiếm-pr173) bằng tài khoản Quản trị viên: tìm không dấu, đếm số tin khớp, báo không khớp, giữ từ khóa khi đổi chuyên mục, tab Lưu trữ, khổ hẹp đều đạt. Chưa thử trên điện thoại thật.
- Ô tìm chỉ tìm trong tin đã tải về trang, không tìm trong nội dung tệp đính kèm.

[PR173]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/173
