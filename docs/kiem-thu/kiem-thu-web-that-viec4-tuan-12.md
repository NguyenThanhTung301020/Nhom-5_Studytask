# Thử trên web thật bằng tài khoản Quản trị viên (việc 4 tuần 12)

Ngày 22/12/2026, khoảng 10:46–10:50, `https://sutdytask.io.vn`. Nguyễn Thanh Tùng đăng nhập tài khoản `admin`, Claude Code (`claude-opus-5-6`) thao tác và ghi kết quả. Chỉ xem, lọc và tìm; không thêm, sửa hay xóa gì.

**Phiên bản web:** trang gọi `assets/index-DyiTAQYX.js`; dựng lại `master` `d4bb694` bằng `vite build` ra đúng tên tệp này (từ `fe5aab4` đến `d4bb694` chỉ đổi tài liệu). Bản này có [PR169] và [PR171].

**Cách kiểm tệp CSV:** bấm nút xuất trên web, chặn bước tải xuống trong trình duyệt rồi đọc tên và nội dung tệp mà trang tạo ra. Tệp không được lưu về máy và **chưa mở bằng Excel**.

**Cỡ màn hình:** 1440 px, 507 px và 375 px, giả lập trên trình duyệt máy tính. Chưa thử trên điện thoại thật.

## Biên bản 33

Quản lý tài khoản: lọc theo lớp để xuất danh sách lớp ([PR169]).

| Nội dung thử | Kết quả | Ảnh |
|---|---|---|
| Mở ô "Mọi lớp" | Đạt: 48 lớp kèm số tài khoản và mục "Chưa có lớp (79)"; cộng lại đúng 1.261 tài khoản | |
| Chọn `CNTT22-06` | Đạt: bộ đếm `23/1.261 tài khoản`, 23 dòng đều thuộc CNTT22-06, xếp theo MSSV từ 2206001 đến 2206023 | [ảnh](anh/web-that-viec4-tuan-12/33-01-loc-lop-cntt22-06.jpg) |
| Xuất CSV khi lọc `CNTT22-06` | Đạt: tên `tai-khoan-CNTT22-06-2026-12-22.csv`, 23 dòng dữ liệu bằng bộ đếm, cùng thứ tự MSSV; có cột MSSV, Lớp, Khóa; có BOM UTF-8, đọc đúng tiếng Việt; không có cột mật khẩu | |
| Kết hợp Sinh viên + Còn hạn + `CNTT22-06` | Đạt: 23 tài khoản | |
| Kết hợp Giáo viên + Còn hạn + `CNTT22-06` | Đạt: `0/1.261`, báo "Không có tài khoản phù hợp.", nút xuất CSV bị khóa | |
| Chọn "Chưa có lớp" và xuất CSV | Đạt: 79 tài khoản (45 giáo viên, 31 sinh viên, 2 phòng ban, 1 quản trị), không dòng nào có lớp; tên `tai-khoan-chua-co-lop-2026-12-22.csv` | [ảnh](anh/web-that-viec4-tuan-12/33-02-chua-co-lop.png) |
| Bấm "Xóa lọc" | Đạt: các ô về "Tất cả", "Mọi trạng thái", "Mọi lớp"; `1.261/1.261 tài khoản`; nút "Xóa lọc" ẩn đi | [ảnh](anh/web-that-viec4-tuan-12/33-03-sau-xoa-loc.png) |

## Biên bản 34

Xếp lịch học & Lịch thi: ô tìm theo từ khóa ([PR171]). Tuần 21/12 – 27/12 là tuần thi, không có tiết học, nên phần thời khóa biểu thử ở tuần 14/12 – 20/12 (190 tiết học, 40 lớp).

| Nội dung thử | Kết quả | Ảnh |
|---|---|---|
| Chọn lớp `CNTT23-08`, gõ `oanh` | Đạt: từ 4 còn 1 tiết, Quản lý dự án Công nghệ thông tin, PGS.TS. Vũ Thu Oanh, phòng A4.401; chỉ hiện Thứ Hai | [ảnh](anh/web-that-viec4-tuan-12/34-01-lop-cntt23-08-tim-oanh.jpg) |
| Chuyển sang tab Lịch thi | Đạt: giữ từ khóa và lớp, "1 lịch thi khớp" | |
| Bỏ lọc lớp, đổi học kỳ khi đang có từ khóa | Đạt: từ 13 lịch thi (học kỳ 1, 2026-2027) thành 3 (học kỳ 2, 2025-2026), từ khóa `oanh` giữ nguyên | [ảnh](anh/web-that-viec4-tuan-12/34-02-lich-thi-doi-hoc-ky.jpg) |
| "Trích lục lịch học", "Trích lục lịch thi" khi đang tìm | Đạt: lớp CNTT23-08 mỗi tệp 1 dòng; mọi lớp (học kỳ 1, 2026-2027) mỗi tệp 13 dòng, bằng số mục khớp trên trang | |
| Khổ 375 px, cả hai tab | Đạt: ô tìm nằm gọn trong màn hình, các ô lọc xuống dòng, trang không cuộn ngang | [thời khóa biểu](anh/web-that-viec4-tuan-12/34-03-375px-thoi-khoa-bieu.jpg), [lịch thi](anh/web-that-viec4-tuan-12/34-04-375px-lich-thi.jpg) |

## Chưa thử

- Mở các tệp CSV bằng Excel.
- Điện thoại thật.
- Biên bản 05 (gỡ email cá nhân ở hai tab): không thử vì sẽ thay đổi dữ liệu tài khoản trên web đang chạy.

[PR169]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/169
[PR171]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/171
