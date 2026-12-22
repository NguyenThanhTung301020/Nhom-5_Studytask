# Thử trên web thật bằng tài khoản đăng nhập (việc 6 tuần 12)

Ngày 21/12/2026, `https://sutdytask.io.vn`. Trần Đức Tùng đăng nhập và thao tác. Chỉ xem, không lưu: các lần bấm thử nút Điểm BT / Chuyên cần đều tải lại trang (F5) để bỏ, đã kiểm tra lại sau khi tải.

Cỡ màn hình: máy tính 1736 px; 1440 px và khổ hẹp khoảng 505 px bằng chế độ thiết bị của Chrome DevTools. Chưa thử trên điện thoại thật.

## Biên bản 20: Quy chế điểm, ô chọn môn ([PR145])

### Quản trị viên

| Nội dung thử | Kết quả | Ảnh |
|---|---|---|
| Ô chọn môn ở đầu trang, bấm để mở; danh sách cuộn trong khung | Đạt | [ảnh](anh/web-that-viec6-tuan-12/20-ad-02-o-chon-mo-180-mon.png) |
| Gõ không dấu `triet hoc` | Đạt: còn 6 môn Triết học Mác - Lênin | [ảnh](anh/web-that-viec6-tuan-12/20-ad-03-tim-triet-hoc-180-mon.png) |
| Gõ `abcxyx` | Đạt: báo "Không tìm thấy môn phù hợp." | [ảnh](anh/web-that-viec6-tuan-12/20-ad-03b-khong-tim-thay.png) |
| Phím ↓ chuyển dòng chọn; Enter chọn môn | Đạt: chọn Nhập môn Công nghệ thông tin, ô đóng, trang đổi theo môn | [ảnh ↓](anh/web-that-viec6-tuan-12/20-ad-05a-phim-mui-ten.png), [ảnh Enter](anh/web-that-viec6-tuan-12/20-ad-05b-enter-chon-mon.png) |
| Esc hoặc bấm ra ngoài thì ô đóng | Đạt | |
| Từ 1400 px: khung "Tỉ lệ điểm" và "Cột bài tập tính điểm" cạnh nhau; có nút "Lưu tỉ lệ" và "Lưu cột tính điểm" (không bấm) | Đạt (1736 px) | [ảnh](anh/web-that-viec6-tuan-12/20-ad-04-hai-khung-canh-nhau.png) |
| Chữ trên nút "Điểm BT", "Chuyên cần" | 1736 px: một dòng. **1440 px: vẫn xuống hai dòng** (giới hạn cũ còn) | [1736 px](anh/web-that-viec6-tuan-12/20-ad-05-nut-diem-bt-chuyen-can.png), [1440 px](anh/web-that-viec6-tuan-12/20-ad-06-nut-1440px.png) |
| Khổ hẹp: không cuộn ngang; ô chọn môn và thanh tỉ lệ ở màn hình đầu | Đạt | [ảnh](anh/web-that-viec6-tuan-12/20-ad-07-hep-man-dau.png) |
| Khổ hẹp: ô chọn mở không tràn màn hình; tìm `triet hoc` | Đạt | [ảnh](anh/web-that-viec6-tuan-12/20-ad-08-hep-o-chon-mo.png), [ảnh tìm](anh/web-that-viec6-tuan-12/20-ad-03c-hep-tim-triet-hoc.png) |
| Khổ hẹp: khung cột bài tập đứng trước khung tỉ lệ | Đạt | [ảnh](anh/web-that-viec6-tuan-12/20-ad-09-hep-khung-cot-truoc.png), [ảnh](anh/web-that-viec6-tuan-12/20-ad-10-hep-khung-ti-le-sau.png) |

### Phòng Đào tạo

| Nội dung thử | Kết quả | Ảnh |
|---|---|---|
| Có khung Tỉ lệ và nút "Lưu tỉ lệ"; khung cột ghi "Giáo viên dạy môn quyết định", nút Điểm BT / Chuyên cần bị khóa, không có nút lưu cột | Đạt | [ảnh](anh/web-that-viec6-tuan-12/20-dt-01-may-tinh.png) |
| Khổ hẹp: ô chọn môn mở không tràn màn hình | Đạt | [ảnh](anh/web-that-viec6-tuan-12/20-dt-03-hep-o-chon-mo.png) |
| Khổ hẹp: khung Tỉ lệ đứng trước khung cột | Đạt | [ảnh](anh/web-that-viec6-tuan-12/20-dt-04-hep-man-dau-ti-le-truoc.png), [ảnh](anh/web-that-viec6-tuan-12/20-dt-02-hep-khung-ti-le.png), [ảnh](anh/web-that-viec6-tuan-12/20-dt-05-hep-khung-cot-sau.png) |

### Giáo viên

| Nội dung thử | Kết quả | Ảnh |
|---|---|---|
| Ô chọn chỉ có môn được phân công | Đạt: 12/12 môn | [ảnh](anh/web-that-viec6-tuan-12/20-gv-02-o-chon-mon.png) |
| Không có khung Tỉ lệ; có nút "Lưu cột tính điểm" | Đạt | [ảnh](anh/web-that-viec6-tuan-12/20-gv-01-khung-cot.png) |
| Bấm thử Chuyên cần rồi tải lại trang | Đạt: không lưu, về lại như cũ | [ảnh](anh/web-that-viec6-tuan-12/20-gv-03-sau-f5-khong-luu.png) |

### Sinh viên

| Nội dung thử | Kết quả | Ảnh |
|---|---|---|
| Chỉ xem: không có khung Tỉ lệ, không có nút lưu, nút Điểm BT / Chuyên cần bị khóa | Đạt | [ảnh](anh/web-that-viec6-tuan-12/20-sv-01-may-tinh.png) |
| Khổ hẹp: không cuộn ngang, ô chọn môn và thanh tỉ lệ ở màn hình đầu | Đạt | [ảnh](anh/web-that-viec6-tuan-12/20-sv-02-hep.png) |

### Ghi nhận thêm, chưa sửa

- Có môn trùng tên và mã trong ô chọn: 6 dòng "Triết học Mác - Lênin" (GEN101); tài khoản giáo viên thấy 2 dòng GEN101 và 2 dòng GEN103. Ô chọn không có thông tin để phân biệt các dòng này.
- Số môn của Quản trị viên lúc đầu là 180, các lần mở sau là 160. Chưa rõ nguyên nhân.
- Môn Kiến trúc máy tính và Pháp luật đại cương báo "Cấu hình chưa hợp lệ" (Bài tập / TN 0%, ngoài giới hạn 10–35%). Đây là dữ liệu tỉ lệ của môn, nút lưu bị khóa đúng như thiết kế.
- Ở 1440 px, ô "Bỏ bài thấp nhất" và "Cách tính chuyên cần" trong khung Tỉ lệ bị cắt chữ.
- Khổ hẹp: nút tròn đổi giao diện che một phần ô Hệ số và dòng giải thích ở cuối màn hình.

## Biên bản 35: Lịch theo tháng, khung ngày cuộn được, ô tìm và thu gọn ([PR172])

### Quản trị viên

Trang **Thời khóa biểu theo tháng**, tháng 12/2026. Quản trị viên xem lịch toàn trường nên mỗi ngày có vài chục lịch (ngày 01/12 có 39, ngày 21/12 có 40).

| Nội dung thử | Kết quả | Ảnh |
|---|---|---|
| Máy tính: chọn ngày 21/12 (40 lịch) | Đạt: khung ngày cao bằng lưới tháng, danh sách cuộn bên trong khung, lưới tháng không bị kéo dài | [ảnh](anh/web-that-viec6-tuan-12/35-ad-01-khung-ngay-cao-bang-luoi.png) |
| Chọn ngày 01/12, gõ không dấu `Co so` | Đạt: còn 3 lớp "Cơ sở lập trình (C/C++)", huy hiệu cạnh ngày hiện `3/39` | [ảnh](anh/web-that-viec6-tuan-12/35-ad-02-tim-khong-dau.png) |
| Gõ `abcxyz` | Đạt: huy hiệu `0/39`, báo "Không có lịch nào khớp với từ khóa." | [ảnh](anh/web-that-viec6-tuan-12/35-ad-03-khong-khop.png) |
| Bấm nút mũi tên để thu gọn | Đạt: danh sách ẩn, khung hiện "39 lịch trong ngày. Bấm để mở danh sách.", bấm lại thì mở ra | [ảnh](anh/web-that-viec6-tuan-12/35-ad-04-thu-gon.png) |
| Khổ hẹp | Đạt: lưới tháng ở trên (mỗi ngày hiện số lịch), khung ngày xếp dưới, có ô tìm, không cuộn ngang | [ảnh](anh/web-that-viec6-tuan-12/35-ad-05-hep.png) |

## Biên bản 36: Tin tức và Thông báo, ô tìm kiếm ([PR173])

### Quản trị viên

| Nội dung thử | Kết quả | Ảnh |
|---|---|---|
| Ô tìm có kính lúp ở dưới hàng chuyên mục, gợi ý "Tìm theo tiêu đề, nội dung, đơn vị đăng, tệp đính kèm…" | Đạt | [ảnh](anh/web-that-viec6-tuan-12/36-01-o-tim.png) |
| Gõ không dấu `hoc phi` | Đạt: còn 2 tin, cạnh ô hiện "2/9 tin khớp" | [ảnh](anh/web-that-viec6-tuan-12/36-02-tim-hoc-phi.png) |
| Gõ `abcxyz` | Đạt: "0/9 tin khớp", báo *Không có tin nào khớp "abcxyz".* | [ảnh](anh/web-that-viec6-tuan-12/36-03-khong-khop.png) |
| Gõ `hoc phi` ở Tất cả, rồi bấm Học vụ | Đạt: ô tìm vẫn giữ `hoc phi`, đếm lại từ 2/10 thành 1/6 tin khớp | [Tất cả](anh/web-that-viec6-tuan-12/36-04a-tat-ca-hoc-phi.png), [Học vụ](anh/web-that-viec6-tuan-12/36-04b-hoc-vu-giu-tu-khoa.png) |
| Bấm tab Lưu trữ | Đạt: ô tìm tin ẩn, chỉ còn ô tìm tệp riêng "Tìm theo tên tệp hoặc tiêu đề tin…" | [ảnh](anh/web-that-viec6-tuan-12/36-05-tab-luu-tru.png) |
| Khổ hẹp: hàng chuyên mục xuống dòng, ô tìm vừa màn hình, không cuộn ngang | Đạt | [ảnh](anh/web-that-viec6-tuan-12/36-06-hep.png) |

### Ghi nhận thêm, chưa sửa

- Trong lúc thử có thêm 1 tin mới đăng nên tổng số tin đổi từ 9 thành 10; các ảnh trước và sau có số đếm khác nhau vì vậy.
- Tab Lưu trữ chưa có công văn, minh chứng nào ("Chưa có công văn, minh chứng nào."), nên chưa thử được ô tìm tệp với dữ liệu thật.

[PR145]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/145
[PR172]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/172
[PR173]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/173
