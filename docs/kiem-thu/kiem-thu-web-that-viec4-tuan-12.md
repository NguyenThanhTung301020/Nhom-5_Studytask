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

## Thử trên điện thoại Android thật (việc 5 tuần 13)

**Tình trạng (29/12/2026): đã thử, đạt.** Nguyễn Thanh Tùng thao tác trên điện thoại và báo cả 16 bước đạt; Claude Code (`claude-opus-5-6`) soạn phiếu, đối chiếu ảnh với từng bước. Riêng bước 33-5 không có ảnh, ghi rõ trong bảng.

- **Phiên bản web (kiểm 29/12):** trang gọi `assets/index-CSSKKxAj.js`, trùng tên tệp khi dựng `master` `4830497` bằng `vite build`. Bản này có [PR169] và [PR171].
- **Bản cũ còn trong máy:** lần mở đầu lúc 8:36, Chrome trên điện thoại còn hiện bản cũ, không có ô "Mọi lớp" và hàng sắp xếp ([ảnh](anh/web-that-viec5-tuan-13/dt-00-ban-cu-chua-co-o-lop.jpg)), dù máy chủ đã trả bản mới. Đóng tab, mở tab mới và tải lại trang thì có bản mới.
- **Máy thử:** Samsung Galaxy A55, Android 17, Chrome 159.0.8154.112; tài khoản `admin`.
- **Thời gian thử:** 29/12/2026, 8:39–9:08 ở giao diện tối; 9:24–9:30 thử lại và chụp lại các bước 33-1, 33-2, 33-6, 33-8, 34-2, 34-4, 34-6, 34-7, 34-8 ở giao diện sáng (bước 34-8 chụp thêm lúc 9:35), kết quả như cũ (giờ theo đồng hồ trong ảnh).
- **Phạm vi:** chỉ xem, lọc, tìm và xuất CSV; không thêm, sửa hay xóa gì.
- **Số liệu ở cột "Phải thấy"** lấy từ lần thử 22/12; các số thấy được trong ảnh đều trùng.
- **Tệp CSV:** mở trên điện thoại bằng ứng dụng xem bảng tính, rồi chép cả 4 tệp sang máy tính để kiểm nội dung và mở bằng Excel (phiên bản 16.0, chỉ đọc): đúng tiếng Việt, mỗi giá trị đúng cột, có BOM UTF-8. Các tệp không đưa lên repo.

### Biên bản 33 trên điện thoại

Menu ☰ › Quản trị › tab "Quản lý tài khoản".

| Bước | Thao tác | Phải thấy | Kết quả | Ảnh |
|---|---|---|---|---|
| 33-1 | Bấm ô "Mọi lớp" | Bảng chọn của Android mở ra, cuộn được; có các lớp kèm số tài khoản, cuối danh sách có "Chưa có lớp (79)" | Đạt: bảng chọn mở và cuộn được; các lớp kèm số tài khoản, cuối danh sách là "Chưa có lớp (79)" | [ô "Mọi lớp"](anh/web-that-viec5-tuan-13/dt-33-1-o-moi-lop.jpg), [bảng chọn](anh/web-that-viec5-tuan-13/dt-33-1-bang-chon-lop.jpg) |
| 33-2 | Chọn `CNTT22-06` | `23/1.261 tài khoản`; ô sắp xếp ghi MSSV; dòng đầu là MSSV 2206001, dòng cuối 2206023 | Đạt: `23/1.261 tài khoản`, ô sắp xếp tự đổi sang MSSV; thứ tự 2206001 đến 2206023 thấy ở tệp CSV bước 33-4 | [ảnh](anh/web-that-viec5-tuan-13/dt-33-2-loc-cntt22-06.jpg) |
| 33-3 | Vuốt ngang ở phần tiêu đề trang, rồi vuốt ngang trong bảng | Cả trang không trượt ngang; chỉ bảng cuộn ngang bên trong khung | Đạt: bảng cuộn ngang trong khung, phần còn lại của trang đứng yên | [ảnh](anh/web-that-viec5-tuan-13/dt-33-3-bang-cuon-ngang.jpg) |
| 33-4 | Bấm "Xuất CSV (đã lọc)", mở tệp trong mục Tải xuống | Chrome tải được `tai-khoan-CNTT22-06-<ngày>.csv`; tiếng Việt đúng; có cột MSSV, Lớp, Khóa; 23 dòng dữ liệu | Đạt: tải và mở được; tiếng Việt đúng; có cột MSSV, Lớp, Khóa; 23 dòng dữ liệu, xếp theo MSSV từ 2206001 đến 2206023, đều thuộc CNTT22-06; tên tệp `tai-khoan-CNTT22-06-2026-12-29.csv`; không có cột mật khẩu | [ảnh](anh/web-that-viec5-tuan-13/dt-33-4-csv-cntt22-06.jpg) |
| 33-5 | Giữ `CNTT22-06`, chọn thêm Sinh viên và Còn hạn | `23/1.261 tài khoản` | Đạt theo người thử, **không có ảnh**. Tệp CSV bước 33-4 cho thấy cả 23 tài khoản đều là Sinh viên và Còn hạn, khớp với kết quả 23 | – |
| 33-6 | Đổi Sinh viên thành Giáo viên | `0/1.261 tài khoản`, "Không có tài khoản phù hợp.", nút xuất CSV mờ và bấm không có tác dụng | Đạt: `0/1.261 tài khoản`, "Không có tài khoản phù hợp.", nút xuất CSV mờ. Ảnh chụp khi ô trạng thái là "Mọi trạng thái", không phải "Còn hạn"; điều kiện rộng hơn đã ra 0 nên thêm "Còn hạn" cũng ra 0 | [bộ lọc](anh/web-that-viec5-tuan-13/dt-33-6-giao-vien-0-tai-khoan.jpg), [thông báo](anh/web-that-viec5-tuan-13/dt-33-6-thong-bao-khong-co.jpg) |
| 33-7 | Bấm "Xóa lọc", chọn "Chưa có lớp", bấm xuất CSV | `79/1.261 tài khoản`; tệp tên `tai-khoan-chua-co-lop-<ngày>.csv` | Đạt: `79/1.261 tài khoản`; tệp `tai-khoan-chua-co-lop-2026-12-29.csv` có 79 dòng (45 giáo viên, 31 sinh viên, 2 phòng ban, 1 quản trị), không dòng nào có lớp | [bộ lọc](anh/web-that-viec5-tuan-13/dt-33-7-chua-co-lop.jpg), [tệp CSV, đã che họ tên và tên đăng nhập](anh/web-that-viec5-tuan-13/dt-33-7-csv-79-dong.jpg) |
| 33-8 | Bấm "Xóa lọc" | Các ô về "Tất cả", "Mọi trạng thái", "Mọi lớp"; `1.261/1.261 tài khoản`; nút "Xóa lọc" ẩn đi | Đạt: các ô về mặc định, `1.261/1.261 tài khoản`, nút "Xóa lọc" ẩn đi | [ảnh](anh/web-that-viec5-tuan-13/dt-33-8-sau-xoa-loc.jpg) |

### Biên bản 34 trên điện thoại

Menu ☰ › "Xếp lịch học & thi". Thời khóa biểu thử ở tuần 14/12 – 20/12 như lần trước, vì tuần 21/12 – 27/12 là tuần thi.

| Bước | Thao tác | Phải thấy | Kết quả | Ảnh |
|---|---|---|---|---|
| 34-1 | Ở "Đến ngày", chọn 14/12/2026 | Bảng chọn ngày của Android mở được; trang chuyển sang tuần 14/12 – 20/12, 190 tiết học | Đạt: tuần 14/12 – 20/12, 190 tiết học, 40 lớp | [ảnh](anh/web-that-viec5-tuan-13/dt-34-1-tuan-14-12.jpg) |
| 34-2 | Chọn lớp `CNTT23-08`, gõ `oanh` | Bàn phím hiện mà ô tìm vẫn nhìn thấy; từ 4 còn 1 tiết, PGS.TS. Vũ Thu Oanh, phòng A4.401; chỉ hiện Thứ Hai | Đạt: còn 1 tiết, PGS.TS. Vũ Thu Oanh, phòng A4.401, chỉ hiện Thứ Hai. Bàn phím điện thoại tự viết hoa thành `Oanh`, kết quả không đổi. Ảnh chụp khi bàn phím đã ẩn | [ảnh](anh/web-that-viec5-tuan-13/dt-34-2-cntt23-08-tim-oanh.jpg) |
| 34-3 | Ẩn bàn phím, vuốt ngang ở phần tiêu đề trang | Ô tìm và các ô lọc nằm gọn trong màn hình; trang không trượt ngang | Đạt: các ô nằm gọn trong màn hình (thấy ở ảnh 34-2, 34-4); trang không trượt ngang theo người thử | – |
| 34-4 | Bấm tab "Lịch thi" | Giữ từ khóa `oanh` và lớp `CNTT23-08`; "1 lịch thi khớp" | Đạt: giữ từ khóa và lớp, "1 lịch thi khớp" | [ảnh](anh/web-that-viec5-tuan-13/dt-34-4-lich-thi-1-khop.jpg) |
| 34-5 | Bấm "Trích lục lịch thi", rồi "Trích lục lịch học" | Tải được `lich-thi.csv` và `thoi-khoa-bieu.csv`, mỗi tệp 1 dòng dữ liệu | Đạt: tải và mở được hai tệp, mỗi tệp 1 dòng dữ liệu (IT401, lớp CNTT23-08, PGS.TS. Vũ Thu Oanh) | [lịch thi](anh/web-that-viec5-tuan-13/dt-34-5-csv-lich-thi.jpg), [lịch học](anh/web-that-viec5-tuan-13/dt-34-5-csv-thoi-khoa-bieu.jpg) |
| 34-6 | Chọn "Tất cả lớp" | "13 lịch thi khớp" (học kỳ 1, 2026-2027) | Đạt: "13 lịch thi khớp" | [ảnh](anh/web-that-viec5-tuan-13/dt-34-6-tat-ca-lop-13-khop.jpg) |
| 34-7 | Đổi sang Học kỳ 2 · Năm học 2025-2026 | Còn "3 lịch thi khớp"; từ khóa `oanh` giữ nguyên; trang không trượt ngang | Đạt: "3 lịch thi khớp", từ khóa giữ nguyên | [ảnh](anh/web-that-viec5-tuan-13/dt-34-7-hoc-ky-2-3-khop.jpg) |
| 34-8 | Bấm "Xóa từ khóa", rồi "Về học kỳ hiện tại" | Ô tìm trống; danh sách về đủ lịch thi của học kỳ hiện tại | Đạt: bấm "Xóa từ khóa" thì ô tìm trống, về đủ 150 lịch thi của học kỳ 2, 2025-2026; bấm "Về học kỳ hiện tại" thì về học kỳ 1, 2026-2027, đủ 190 lịch thi, nút ẩn đi | [xóa từ khóa](anh/web-that-viec5-tuan-13/dt-34-8-xoa-tu-khoa.jpg), [về học kỳ hiện tại](anh/web-that-viec5-tuan-13/dt-34-8-ve-hoc-ky-hien-tai.jpg) |

**Ghi nhận khi thử (không sửa trong lần cập nhật này):** ở giao diện tối, chữ trên thẻ lịch học, lịch thi khó đọc (ảnh 34-1) và bảng tài khoản vẫn nền trắng (ảnh 33-3).

## Chưa thử

- ~~Mở các tệp CSV bằng Excel.~~ Đã mở ngày 29/12.
- ~~Điện thoại thật.~~ Đã thử ngày 29/12 trên Android, [kết quả](#thử-trên-điện-thoại-android-thật-việc-5-tuần-13).
- Biên bản 05 (gỡ email cá nhân ở hai tab): không thử vì sẽ thay đổi dữ liệu tài khoản trên web đang chạy.

[PR169]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/169
[PR171]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/171
