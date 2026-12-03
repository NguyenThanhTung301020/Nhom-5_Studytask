# Kiểm thử G4: trang Môn học cuộn ngang ở khổ hẹp

Việc 12 kế hoạch tuần 8 (nhóm B). Người thực hiện: Nguyễn Thanh Tùng. Ngày thử: 26/11/2026, nhánh `fix/tuan8-viec12-g4-cuon-ngang-kho-hep` tách từ `master` tại `dad0b39` (sau [PR89]).

Kết quả cần đạt theo kế hoạch: PR, thử ở khổ điện thoại.

## 1. Lỗi

Phát hiện khi thử [PR56] ([kiem-thu-pr56-r2-r7-web-that.md](kiem-thu-pr56-r2-r7-web-that.md), mục G4): trang Môn học ở khổ 512 px rộng 733 px, phải cuộn ngang.

Nguyên nhân (đo bằng `document.documentElement.scrollWidth` và tìm phần tử có cạnh phải vượt khung nhìn):

| # | Chỗ tràn | Vì sao |
|---|---|---|
| 1 | Hàng công cụ ở đầu trang Môn học (`pages/Subjects.js`): ô lọc khóa, ô lọc học kỳ, ô tìm 200 px, nút "Thêm môn học" | Hàng `d-flex` không có `flex-wrap`, nên các ô luôn nằm trên một dòng. Ô lọc học kỳ có nhãn dài ("Học kỳ 1 · Năm học 2026-2027 (hiện tại)", khoảng 330 px) |
| 2 | Dòng thống kê dưới tiêu đề (số học phần, tín chỉ, bài tập, tài liệu) | Cũng là `d-flex` không xuống dòng; ở 320 px dòng này dài hơn màn hình |
| 3 | Thanh trên cùng (`components/Navbar.js`), chỉ ở khổ dưới 360 px | Nút menu, tên StudyTask, chuông, nút bảng màu, ảnh đại diện và mũi tên cộng lại rộng khoảng 340 px. Lỗi này có ở **mọi trang** khi màn hình 320 px |

## 2. Cách sửa

| Tệp | Thay đổi |
|---|---|
| `pages/Subjects.js` | Hàng công cụ thêm `flex-wrap`; ô lọc khóa, ô lọc học kỳ và ô tìm thêm `maxWidth: '100%'` (ô không rộng quá khung chứa, nhãn dài bị cắt bớt trong ô chọn). Dòng thống kê thêm `flex-wrap` (khoảng cách dọc nhỏ `row-gap-1`) |
| `components/Navbar.js`, `style.css` | Ở khổ dưới 360 px: ẩn nút bảng màu trên thanh trên cùng và thu khoảng cách giữa các nút còn 4 px. Chức năng không mất vì nút nổi "Tùy chỉnh giao diện" (`.fab-settings`, góc dưới phải) luôn hiện và mở cùng một bảng cài đặt |

Khổ máy tính không đổi: hàng công cụ đủ chỗ nên vẫn nằm trên một dòng như cũ (ảnh 05).

## 3. Cách thử

- Môi trường: API Python (`server/studytask_api.py serve`) với dữ liệu tạm trong thư mục tạm của máy, cùng một proxy tĩnh chuyển `/api/` tới cổng 8787 như nginx. Không đụng máy chủ thật.
- Tài khoản: một tài khoản Phòng Đào tạo tạo riêng cho lần thử (`create-user ... training`).
- Dữ liệu: 5 môn ở 2 khóa và 2 học kỳ (để hiện cả hai ô lọc, giống lúc phát hiện lỗi), một môn có tên rất dài (`ZZ56A`), bài tập và tài liệu có tên tệp dài.
- Trình duyệt: trình duyệt trong ứng dụng Claude, giả lập khổ điện thoại (375 × 812 có giả lập thiết bị cảm ứng; 320, 412, 512 px đặt tay).
- Đo: `scrollWidth / clientWidth` của trang. Bằng nhau nghĩa là không cuộn ngang. Ở mỗi khổ đo 5 trạng thái: mới vào trang, mở khung Bài tập, Tài liệu, Trắc nghiệm của môn đầu tiên, và chọn "Tất cả học kỳ".
- Ảnh "trước khi sửa" chụp trên cùng dữ liệu, sau khi tạm cất thay đổi (`git stash`).

## 4. Kết quả

**Trang Môn học** (độ rộng trang / độ rộng màn hình, px):

| Khổ | Trước khi sửa | Sau khi sửa (cả 5 trạng thái) |
|---|---|---|
| 320 (iPhone SE đời 1) | 429 / 320 | 320 / 320 |
| 375 (iPhone 12 mini, SE 2–3) | 429 / 375 | 375 / 375 |
| 412 (Android phổ biến) | không đo | 412 / 412 |
| 512 (khổ lúc phát hiện lỗi, có cả 2 ô lọc) | **731 / 512** (biên bản PR56 ghi 733) | 512 / 512 |
| 1280 (máy tính) | không đo | 1274 / 1274, hàng công cụ vẫn một dòng |

Hai số "trước khi sửa" ở 320 và 375 px đo khi dữ liệu mới có một học kỳ (chỉ hiện ô lọc khóa); khi có thêm ô lọc học kỳ thì mã cũ còn tràn nhiều hơn, như ở 512 px.

**Các trang khác** (vai trò Phòng Đào tạo, sau khi sửa, ở 375 px và 320 px): Dashboard, Môn học, Xếp lịch học & thi, Lịch theo tháng, Quy chế điểm, Chương trình ĐT, Xét tốt nghiệp, Công bố khóa luận, Tin tức, Biểu mẫu, Hồ sơ SV-GV, Liên hệ đều **không cuộn ngang**. Bảng ở trang Xét tốt nghiệp rộng hơn màn hình nhưng chỉ cuộn bên trong khung bảng (`table-responsive`), đúng thiết kế.

`npm run test:logic`: 169/169 đạt.

Ảnh trong [`anh/g4-cuon-ngang/`](anh/g4-cuon-ngang/):

| Ảnh | Nội dung |
|---|---|
| [`01-truoc-sua-375px.jpg`](anh/g4-cuon-ngang/01-truoc-sua-375px.jpg) | Trước: nút "Thêm môn học" bị cắt ở mép phải |
| [`01b-truoc-sua-512px-hai-o-loc.jpg`](anh/g4-cuon-ngang/01b-truoc-sua-512px-hai-o-loc.jpg) | Trước: 512 px có hai ô lọc, trang rộng 731 px; ô tìm, nút Thêm, ảnh đại diện nằm ngoài màn hình |
| [`02-sau-sua-320px.jpg`](anh/g4-cuon-ngang/02-sau-sua-320px.jpg) | Sau: 320 px, các ô xuống dòng; thanh trên cùng không còn nút bảng màu (dùng nút nổi) |
| [`03-sau-sua-375px.jpg`](anh/g4-cuon-ngang/03-sau-sua-375px.jpg) | Sau: 375 px |
| [`04-sau-sua-512px-hai-o-loc.jpg`](anh/g4-cuon-ngang/04-sau-sua-512px-hai-o-loc.jpg) | Sau: 512 px có hai ô lọc |
| [`05-sau-sua-1280px-may-tinh.jpg`](anh/g4-cuon-ngang/05-sau-sua-1280px-may-tinh.jpg) | Sau: khổ máy tính, hàng công cụ vẫn một dòng |

## 5. Giới hạn và việc còn lại

| # | Nội dung | Tình trạng (03/12/2026) |
|---|---|---|
| 1 | Thử bằng giả lập khổ màn hình trên trình duyệt máy tính, chưa thử trên điện thoại thật. Sau khi gộp và triển khai, mở trang Môn học trên một điện thoại thật để xác nhận | Chờ thử; cách thử và bảng ghi kết quả ở [mục 7](#7-thử-trên-điện-thoại-thật) |
| 2 | Chỉ rà các trang của vai trò Phòng Đào tạo với dữ liệu mẫu ít. Các trang chỉ sinh viên, giáo viên hoặc Admin thấy (Trắc nghiệm, Học phí, Quản trị...) chưa rà ở khổ hẹp | **Đã rà** cả 5 vai trò, tìm thấy và sửa 3 chỗ tràn ([mục 6](#6-rà-tiếp-các-vai-trò-còn-lại-0312)) |
| 3 | Thay đổi chỉ ở giao diện (`pages/`, `components/`, `style.css`): cần chép giao diện lên máy chủ khi triển khai, không đổi `studytask_api.py` | Giữ nguyên, áp dụng cả cho PR sửa ở mục 6 |

## 6. Rà tiếp các vai trò còn lại (03/12)

Việc 12 tuần 8, phần còn lại. Người thực hiện: Nguyễn Thanh Tùng. Nhánh `fix/tuan8-viec12-g4-con-lai-kho-hep` tách từ `master` tại `5d1208c` (sau PR119; PR90 sửa G4 đã có trong `master`).

### 6.1. Cách rà

- Môi trường: API Python với dữ liệu tạm sinh bằng `scripts/seed_curriculum.py --preset small` (12 lớp, 292 sinh viên, 21 giáo viên, 148 học phần, 79 đề trắc nghiệm), giao diện chạy bằng `vite` (cổng 5500, chuyển `/api` tới 8787). Không đụng máy chủ thật.
- Tài khoản: sinh viên năm 4 `sv2303024`, giáo viên `gvlt01` (từ dữ liệu mẫu), cộng ba tài khoản tạo riêng `admin01`, `daotao01`, `taichinh01`.
- Dữ liệu bổ sung để có trạng thái thật: mở 4 đề trắc nghiệm của sinh viên thử (đề mẫu đều đã đóng); Phòng Tài chính lưu đơn giá 450.000 đ/TC, hạn nộp và ghi chú chuyển khoản dài.
- Đo: `scrollWidth / clientWidth` của trang, và tìm phần tử có cạnh phải vượt màn hình mà **không** nằm trong khung có thanh cuộn riêng (`table-responsive`, `overflow: auto`). Bảng rộng cuộn trong khung của nó là đúng thiết kế, không tính là lỗi.
- Mỗi vai trò: bấm lần lượt mọi mục trên thanh bên, rồi các thẻ con và hộp thoại chính (Quản trị: 7 thẻ, Nhập danh sách lớp, Thêm tài khoản; Quản lý lớp học: 3 thẻ, Từng sinh viên; Môn học: Bài tập, Tài liệu, Trắc nghiệm, Thêm môn học; Trắc nghiệm: Làm bài, Xem, Tạo đề mới; Xếp lịch: Lịch thi, Thêm tiết học; Tiện ích; Xét tốt nghiệp: Nộp phiếu...).
- Khổ: 320, 375, 412, 512 px (giả lập điện thoại trong trình duyệt của ứng dụng Claude). Đo lại và chụp ảnh bằng Edge chạy ẩn có giả lập thiết bị di động (`mobile: true`, tỉ lệ điểm ảnh 2).

### 6.2. Lỗi tìm thấy

| # | Vai trò, trang | Khổ bị tràn | Trước khi sửa | Nguyên nhân |
|---|---|---|---|---|
| G4-4 | Giáo viên, Admin: **Môn học** | 320 | 322 / 320 | Ô lọc học kỳ (nhãn "3 năm học gần đây (từ 2024-2025)") rộng 310 px. PR90 đã đặt `maxWidth: '100%'` cho ô này, nhưng khối bọc các ô lọc là phần tử flex với `min-width: auto` nên không co nhỏ hơn ô chọn; `maxWidth` vì thế không có tác dụng |
| G4-5 | Admin, Đào tạo: **Chương trình ĐT** | 320, 375, 412 | **492 / 320**, 491 / 375, 491 / 412 | Ô chọn CTĐT có tên dài ("Khung đào tạo Công nghệ thông tin (áp dụng từ khóa 2023)") chỉ có `width: auto`, nằm chung hàng không xuống dòng với nút "CTĐT mới" |
| G4-6 | Admin: **Quản trị › Bảng điểm**; Admin, giáo viên: **Quản lý lớp học › Bảng điểm & Chấm điểm** | 320, 375 | **462 / 320**, 437 / 375 | Ô chọn học phần ("Triết học Mác - Lênin · HK1 2026-2027 · ...") cùng nguyên nhân với G4-4, ở `components/GradeBook.js` |

Lần đo 26/11 không thấy G4-5 vì dữ liệu thử khi đó không có CTĐT tên dài.

### 6.3. Cách sửa

| Tệp | Thay đổi |
|---|---|
| `pages/Subjects.js` | Khối bọc ô lọc, ô tìm, nút Thêm: thêm `minWidth: 0, maxWidth: '100%'` |
| `pages/Curriculum.js` | Khối bọc ô chọn CTĐT và nút "CTĐT mới": thêm `flex-wrap`, `minWidth: 0, maxWidth: '100%'`; ô chọn thêm `maxWidth: '100%'` |
| `components/GradeBook.js` | Khối bọc nút "Nhập theo lớp / Từng sinh viên" và ô chọn học phần: thêm `minWidth: 0, maxWidth: '100%'` |

Ở khổ hẹp, ô chọn co bằng bề rộng màn hình, chữ dài bị cắt trong ô (bấm vào vẫn thấy đủ tên trong danh sách). Khổ máy tính không đổi: 1280 px đo 1274 / 1274 ở cả ba trang, hàng công cụ vẫn một dòng (ảnh 15).

### 6.4. Kết quả sau khi sửa

Độ rộng trang / độ rộng màn hình ở trạng thái rộng nhất của mỗi vai trò:

| Vai trò | Số trạng thái đo mỗi khổ | 320 px | 375 px | 412 px | 512 px | Trang có bảng cuộn trong khung (đúng thiết kế) |
|---|---|---|---|---|---|---|
| Sinh viên | 28 (17 trang + thẻ con, Làm bài trắc nghiệm, Nộp phiếu tốt nghiệp...) | 320 | 375 | 412 | 512 | không có |
| Giáo viên | 27 (16 trang + thẻ con, hộp thoại) | 320 | 375 | 412 | 512 | Quản lý lớp học (3 thẻ) |
| Admin | 37 (19 trang + 7 thẻ Quản trị, hộp thoại) | 320 | 375 | 412 | 512 | Học phí, Xét tốt nghiệp, Quản lý lớp học, Quản trị (tài khoản, Bảng điểm, Danh sách học phần, Ma trận phân quyền) |
| Phòng Đào tạo | 16 (12 trang + thẻ con) | 320 | 375 | 412 | 512 | Xét tốt nghiệp |
| Phòng Tài chính | 7 | 320 | 375 | 412 | 512 | Học phí |

Không trạng thái nào còn cuộn ngang cả trang. `npm run test:logic`: 260/260 đạt; `eslint` trên 3 tệp sửa: 0 lỗi (5 cảnh báo có sẵn từ trước, không ở dòng sửa).

Ảnh thêm trong [`anh/g4-cuon-ngang/`](anh/g4-cuon-ngang/):

| Ảnh | Nội dung |
|---|---|
| [`06-truoc-gv-mon-hoc-320px.jpg`](anh/g4-cuon-ngang/06-truoc-gv-mon-hoc-320px.jpg) | Trước (G4-4): giáo viên, Môn học, 320 px, trang rộng 322 px |
| [`07-truoc-admin-ctdt-375px.jpg`](anh/g4-cuon-ngang/07-truoc-admin-ctdt-375px.jpg) | Trước (G4-5): ô chọn CTĐT tràn qua mép phải, nút "CTĐT mới" nằm ngoài màn hình |
| [`08-truoc-admin-bang-diem-375px.jpg`](anh/g4-cuon-ngang/08-truoc-admin-bang-diem-375px.jpg) | Trước (G4-6): Quản trị › Bảng điểm, ô chọn học phần tràn |
| [`09-sau-gv-mon-hoc-320px.jpg`](anh/g4-cuon-ngang/09-sau-gv-mon-hoc-320px.jpg) | Sau: Môn học 320 px |
| [`10-sau-admin-ctdt-375px.jpg`](anh/g4-cuon-ngang/10-sau-admin-ctdt-375px.jpg) | Sau: ô chọn CTĐT vừa màn hình, nút "CTĐT mới" xuống dòng |
| [`11-sau-admin-bang-diem-375px.jpg`](anh/g4-cuon-ngang/11-sau-admin-bang-diem-375px.jpg) | Sau: ô chọn học phần vừa màn hình; bảng điểm cuộn trong khung |
| [`12-sv-hoc-phi-375px.jpg`](anh/g4-cuon-ngang/12-sv-hoc-phi-375px.jpg) | Sinh viên, Học phí có đơn giá, 375 px |
| [`13-sv-lam-trac-nghiem-375px.jpg`](anh/g4-cuon-ngang/13-sv-lam-trac-nghiem-375px.jpg) | Sinh viên đang làm bài trắc nghiệm, 375 px |
| [`14-admin-quan-tri-320px.jpg`](anh/g4-cuon-ngang/14-admin-quan-tri-320px.jpg) | Admin, Quản trị, 320 px |
| [`15-sau-1280px-ctdt.jpg`](anh/g4-cuon-ngang/15-sau-1280px-ctdt.jpg) | Sau: khổ máy tính, Chương trình ĐT vẫn một dòng |

## 7. Thử trên điện thoại thật

Chưa làm tại thời điểm ghi mục 6 (03/12/2026): cần người cầm điện thoại thật. Phải triển khai bản có PR sửa ở mục 6 trước, nếu không G4-4, G4-5, G4-6 vẫn còn trên web thật.

Cách thử (mỗi máy khoảng 10 phút):

1. Sau khi gộp PR và chạy `deploy/deploy.sh`, mở https://sutdytask.io.vn trên điện thoại. Nếu máy đã từng mở trang, tải lại trang (hoặc xóa dữ liệu duyệt web của trang) để không dùng bản cũ trong bộ nhớ đệm.
2. Đăng nhập lần lượt bằng tài khoản thử của từng vai trò (sinh viên, giáo viên, Admin; Đào tạo nếu có). Không dùng tài khoản của sinh viên thật.
3. Mở các trang theo bảng dưới. Ở mỗi trang, **vuốt ngang** trên phần nội dung (ngoài bảng): trang không được trượt sang trái/phải. Bảng rộng được phép cuộn trong khung của nó.
4. Xoay ngang điện thoại một lần ở trang Môn học và kiểm tra lại.
5. Chụp màn hình, đặt tên theo mẫu `16-dt-<máy>-<vai trò>-<trang>.jpg`, bỏ vào `docs/kiem-thu/anh/g4-cuon-ngang/`. Che hoặc cắt phần có tên, mã số của người thật nếu có.

| Máy (tên, trình duyệt, bề rộng*) | Vai trò | Trang | Có cuộn ngang? | Ảnh | Ghi chú |
|---|---|---|---|---|---|
| | Sinh viên | Môn học (mở Bài tập, Tài liệu) | | | |
| | Sinh viên | Trắc nghiệm › Làm bài | | | |
| | Sinh viên | Học phí | | | |
| | Giáo viên | Môn học (có ô lọc học kỳ) | | | G4-4 |
| | Giáo viên | Quản lý lớp học › Bảng điểm & Chấm điểm | | | G4-6 |
| | Admin | Chương trình ĐT | | | G4-5 |
| | Admin | Quản trị (tài khoản, Bảng điểm) | | | G4-6 |
| | Admin | Thanh trên cùng ở mọi trang | | | G4 (PR90) |

\* Bề rộng màn hình theo CSS px, tra theo tên máy (phần lớn Android 360–412, iPhone 375–430). Nên có ít nhất một máy Android và một iPhone; máy hẹp nhất có được là quan trọng nhất.

[PR56]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/56
[PR89]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/89
