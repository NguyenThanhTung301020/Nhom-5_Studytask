# 25. Bảng điểm của sinh viên: xem điểm thành phần và tỉ lệ

Việc 6 tuần 11. Nhánh `feat/tuan11-viec6-diem-thanh-phan`, nối tiếp nhánh việc 8 (`fix/tuan11-viec8-an-mon-chua-den-ky`) vì cùng sửa `utils/transcript.js`.

## Hiện trạng trước khi sửa

Trang Bảng điểm chỉ có điểm tổng kết từng học phần; dòng giới thiệu bảo sinh viên xem điểm thành phần ở trang Môn học.

## Cách làm

- `utils/graduationAudit.js`: thêm `gradeBreakdown` trả về điểm tổng kết kèm các thành phần (tỉ lệ đang áp dụng và điểm); `finalScoreFromGrades` lấy kết quả từ chính hàm này nên hai số không tính theo hai cách.
- `utils/transcript.js`: mỗi dòng bảng điểm kèm `detail`.
- `pages/Transcript.js`: nút "Điểm thành phần" mở bảng Thành phần, Tỉ lệ, Điểm dưới học phần. Học phần có thực hành ghi thêm điểm thực hành và số tín chỉ hai phần; học phần hướng dẫn ghi rõ không chia thành phần; thành phần chưa nhập ghi "Chưa có".

Cách tính điểm, phân quyền và dữ liệu trên máy chủ không đổi.

## Kiểm tra

- `npm run test:logic` đạt 286/286, gồm 4 ca mới; ESLint không báo lỗi; build thành công.
- Chạy bản build với API tạm trên máy, tài khoản sinh viên mẫu: chuyên cần 9,0 (10%), bài tập 7,5 (15%), giữa kỳ 7,5 (20%), cuối kỳ 6,0 (55%), điểm tổng kết 6,8 (tính lại: 6,825). Cỡ 1280 px và 360 px không cuộn ngang.

## Giới hạn

- ~~Chưa thử trên web thật.~~ **Cập nhật 20/12:** đã gộp ([PR157], 14/12) và cài ngày 15/12 (`e888799`). **Vẫn chưa thử trên web thật.**
- Đã [thử trên web thật](../kiem-thu/kiem-thu-web-that-tuan-12.md) ngày 20/12: hiển thị đạt ở máy tính và 360 px. **Phát hiện lỗi chưa sửa:** tỉ lệ thành phần khác Quy chế điểm.
- Trang này (cũng như Hồ sơ, Xét tốt nghiệp) chỉ tính từ điểm đã lưu trong `grades`. Bảng điểm của giáo viên còn lấy điểm bài trắc nghiệm trực tuyến từ kết quả nộp khi giáo viên chưa nhập đè, nên học phần có đề trực tuyến chưa được lưu điểm có thể lệch giữa hai nơi. Đây là cách tính đã có từ trước, việc này không đổi.

## Đổi bố cục (15/12/2026)

Màn hình rộng còn trống nhiều bên phải trong khi điểm thành phần nằm trong bảng phụ chữ nhỏ. Từ 992 px trở lên, Chuyên cần, Bài tập/TN, Giữa kỳ, Cuối kỳ là các cột ngay trên dòng học phần (điểm chữ lớn, tỉ lệ ghi dưới), không cần bấm mở. Màn hình nhỏ giữ nút "Điểm thành phần" như trước.

Đã chụp thử ở 1570, 1024 và 360 px với API tạm: không cuộn ngang, không lỗi trang.

[PR157]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/157
