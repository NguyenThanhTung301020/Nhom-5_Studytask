# 28 – Khóa luận đã hoàn thành làm tài liệu tham khảo, ẩn mục công bố với sinh viên không liên quan

Nối tiếp [27](27-khoa-luan-nhom-sinh-vien.md) (15/12/2026).

## Yêu cầu
Khóa luận đã hoàn thành dùng làm tài liệu tham khảo trong Thư viện. Mục Công bố khóa luận ẩn đối với sinh viên không liên quan để giảm tải.

## Thay đổi
- **Đã hoàn thành** = ngày bảo vệ không sau hôm nay; khóa luận không ghi ngày thì tính theo năm đã qua.
- Thư viện có thêm mục **Khóa luận tham khảo** (tìm theo đề tài, tác giả, giảng viên, từ khóa; lọc theo năm). Danh sách chỉ tải khi mở mục này.
- Sinh viên chỉ thấy mục **Công bố khóa luận** (và lối tắt ở Dashboard) khi là thành viên một đề tài; trong đó chỉ có đề tài của mình. Lúc đăng nhập chỉ hỏi số đề tài (`GET /api/theses/mine`), không tải danh sách.
- Máy chủ lọc khi sinh viên đọc `theses`: đề tài của mình trả đầy đủ; đề tài đã hoàn thành của người khác chỉ còn tên đề tài, tên tác giả, giảng viên, ngành, năm, ngày bảo vệ, tóm tắt, từ khóa, link toàn văn (không MSSV, uid, điểm, hội đồng, tệp minh chứng); đề tài đang làm của người khác không trả về.
- Đào tạo, Admin, giảng viên, Tài chính không đổi.

Tệp minh chứng (biên bản) không đưa vào Thư viện; quyền mở tệp như cũ.
