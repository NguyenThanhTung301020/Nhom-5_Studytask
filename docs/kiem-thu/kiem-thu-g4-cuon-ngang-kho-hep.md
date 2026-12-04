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
| 1 | Thử bằng giả lập khổ màn hình trên trình duyệt máy tính, chưa thử trên điện thoại thật. Sau khi gộp và triển khai, mở trang Môn học trên một điện thoại thật để xác nhận | **Đã thử** trên Android và iPhone (03/12, 18 ảnh). 7 trên 9 mục đạt. Chương trình ĐT và Quản trị › Bảng điểm còn tràn, nhưng ảnh chụp khi máy còn chạy mã cũ, trước bản sửa PR #124. **Cập nhật 04/12:** chụp lại cả hai trang trên bản đã sửa, **đạt 9 trên 9** trên cả hai máy ([mục 7](#7-thử-trên-điện-thoại-thật), 7.5 đến 7.7) |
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

**Tình trạng (04/12/2026): đạt. Đã thử trên 2 máy, cả 9 mục ở 7.5 không cuộn ngang; hai trang Admin đã chụp lại trên bản đã sửa (7.6, 7.7).** PR #124 (sửa G4-4, G4-5, G4-6) đã gộp vào `master`. Buổi chiều, web thật vẫn chạy bản cũ (`/assets/index-BqiCPZh8.js`, không có chỗ sửa nào). Người thực hiện việc 12 không có quyền vào máy chủ, nên phải chờ người có quyền đồng bộ. Đến tối, web thật đã chạy bản có sửa (`index-k62D2FeE.js`). Đã chụp 18 ảnh trên một máy Android và một iPhone (kết quả ở 7.5). Hai trang Admin còn tràn được chụp khi điện thoại vẫn chạy mã cũ (7.6). Sáng 04/12 đã chụp lại cả hai trang trên bản đã sửa, đều đạt.

### 7.1. Triển khai và kiểm tra web thật đã có bản sửa

Người có quyền máy chủ chạy trong thư mục repo trên máy chủ:

```bash
git pull origin master && sudo bash deploy/deploy.sh
```

Sau đó, từ bất kỳ máy Windows nào, kiểm tra bản trên web thật. Kết quả phải là `2` rồi `1`; nếu ra `0` và `0` thì web vẫn chạy bản cũ:

```powershell
$h=(iwr -UseBasicParsing https://sutdytask.io.vn/).Content; $f=([regex]::Match($h,'/assets/[^"]+\.js')).Value; $js=(iwr -UseBasicParsing "https://sutdytask.io.vn$f").Content; $b=[char]96; ([regex]::Matches($js,[regex]::Escape("gap-2$b,style:{minWidth:0,maxWidth:$($b)100%$b}"))).Count; ([regex]::Matches($js,[regex]::Escape("flex-wrap$b,style:{minWidth:0,maxWidth:$($b)100%$b}"))).Count
```

(Đã đối chiếu: bản dựng từ `master` sau PR #124 cho `2` và `1`, bản `index-BqiCPZh8.js` cho `0` và `0`. Sáng 04/12, bản `index-iowvz8Oj.js` triển khai sau PR #127 vẫn cho `2` và `1`.)

### 7.2. Chuẩn bị

- **Máy:** ít nhất một Android và một iPhone. Máy càng hẹp càng tốt (iPhone SE/mini, Android màn nhỏ). Ghi tên máy và trình duyệt.
- **Tài khoản:** tài khoản thử, không dùng tài khoản của sinh viên thật. Các lần thử trước dùng `gvllct01` (giáo viên) và `sv2602003` (sinh viên), cùng một tài khoản Admin của nhóm. Mật khẩu hỏi người giữ tài khoản.
- **Mở bằng tab ẩn danh** (Chrome: ⋮ › Tab ẩn danh mới; Safari: Tab › Riêng tư) để chắc chắn tải bản mới và không để lại phiên đăng nhập. Service worker thêm ở PR #127 không lưu đệm trang, nên tải lại trang là đủ.

### 7.3. Cách nhận biết cuộn ngang

Đặt ngón tay lên phần chữ hoặc nút (**ngoài bảng**) rồi vuốt mạnh sang trái:

- **Đạt:** trang đứng yên, không lộ dải trắng bên phải, không có ô hay nút nào bị cắt ở mép phải.
- **Không đạt:** cả trang trượt sang trái (thanh trên cùng trượt theo) hoặc lộ dải trắng bên phải. Thêm một cách nữa: chụm hai ngón để thu nhỏ, nếu trang thu nhỏ được hơn bề rộng màn hình là còn tràn.
- **Không tính là lỗi:** bảng rộng tự cuộn trong khung của nó (Bảng điểm, danh sách tài khoản, Học phí...), miễn phần còn lại của trang đứng yên.

### 7.4. Các bước (mỗi máy khoảng 10 phút)

1. Mở https://sutdytask.io.vn trong tab ẩn danh, đăng nhập lần lượt từng vai trò.
2. Mở các trang theo bảng ở 7.5 và vuốt ngang như 7.3. Các dòng có ghi G4-4, G4-5, G4-6 là chỗ đã sửa, **bắt buộc có ảnh**: ô lọc học kỳ (Môn học), ô chọn học phần (Bảng điểm), ô chọn CTĐT phải nằm gọn trong màn hình, và nút "CTĐT mới" phải xuống dòng chứ không nằm ngoài màn hình.
3. Xoay ngang điện thoại một lần ở trang Môn học và kiểm tra lại.
4. Chụp màn hình (Android: Nguồn + Giảm âm lượng; iPhone: Nút sườn + Tăng âm lượng). Đặt tên theo mẫu `16-dt-<máy>-<vai trò>-<trang>.jpg` (ví dụ `16-dt-iphone13-gv-mon-hoc.jpg`, `16-dt-a52-admin-ctdt.jpg`), bỏ vào `docs/kiem-thu/anh/g4-cuon-ngang/`. Che hoặc cắt phần có tên, mã số của người thật nếu có.
5. Điền bảng 7.5. Dòng nào còn cuộn ngang thì ghi rõ trang nào, ô hay nút nào lòi ra mép phải, và mở PR sửa. Nếu tất cả đạt, chuyển dòng 1 ở mục 5 thành "Đã thử".

### 7.5. Bảng kết quả

| Máy (tên, trình duyệt, bề rộng*) | Vai trò | Trang | Có cuộn ngang? | Ảnh | Ghi chú |
|---|---|---|---|---|---|
| A: Android, Chrome, khoảng 393 px · I: iPhone (ảnh 1170×2532, dòng iPhone 12–14), Safari, 390 px | Sinh viên | Môn học (mở Bài tập) | Không (A, I) | [A](anh/g4-cuon-ngang/16-dt-android-sv-mon-hoc.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-sv-mon-hoc.jpg) | |
| A, I | Sinh viên | Trắc nghiệm | Không (A, I) | [A](anh/g4-cuon-ngang/16-dt-android-sv-trac-nghiem.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-sv-trac-nghiem.jpg) | Tài khoản không còn đề chưa làm ("Chưa làm: 0"), nên chỉ thử trang danh sách đề. Màn hình Làm bài đã thử bằng giả lập (ảnh 13) |
| A, I | Sinh viên | Học phí | Không (A, I) | [A](anh/g4-cuon-ngang/16-dt-android-sv-hoc-phi.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-sv-hoc-phi.jpg) | Bảng chi tiết nằm gọn. Số tiền dài ở cột cuối xuống hai dòng ("8.000.000" / "đ") và nút đổi giao diện nổi che một phần. Chỉ là hình thức, không cuộn ngang |
| A, I | Giáo viên | Môn học (có ô lọc học kỳ) | Không (A, I) | [A](anh/g4-cuon-ngang/16-dt-android-gv-mon-hoc.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-gv-mon-hoc.jpg) | G4-4: ô lọc học kỳ, ô tìm, nút Thêm xuống dòng gọn |
| A, I | Giáo viên | Môn học, xoay ngang | Không (A, I) | [A](anh/g4-cuon-ngang/16-dt-android-gv-mon-hoc-xoay-ngang.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-gv-mon-hoc-xoay-ngang.jpg) | |
| A, I | Giáo viên | Quản lý lớp học › Bảng điểm & Chấm điểm | Không (A, I) | [A](anh/g4-cuon-ngang/16-dt-android-gv-bang-diem.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-gv-bang-diem.jpg) | G4-6. Tên học phần ngắn nên ô chọn vừa màn hình. Bảng điểm cuộn trong khung |
| A, I | Admin | Chương trình ĐT | **Không (A, I), chụp lại 04/12 trên bản đã sửa**. Trên bản cũ (03/12): có | Sau: [A](anh/g4-cuon-ngang/16-dt-android-admin-ctdt.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-admin-ctdt.jpg). Trước: [A](anh/g4-cuon-ngang/16-dt-android-admin-ctdt-ban-cu.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-admin-ctdt-ban-cu.jpg) | G4-5: ô chọn CTĐT một dòng, nút "CTĐT mới" xuống dòng, tiêu đề và thanh trên cùng nằm đủ trong màn hình (xem 7.6) |
| A, I | Admin | Quản trị › Quản lý tài khoản | Không (A, I) | [A](anh/g4-cuon-ngang/16-dt-android-admin-quan-tri.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-admin-quan-tri.jpg) | |
| A, I | Admin | Quản trị › Bảng điểm | **Không (A, I), chụp lại 04/12 trên bản đã sửa**. Trên bản cũ (03/12): có | Sau: [A](anh/g4-cuon-ngang/16-dt-android-admin-bang-diem.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-admin-bang-diem.jpg). Trước: [A](anh/g4-cuon-ngang/16-dt-android-admin-bang-diem-ban-cu.jpg) · [I](anh/g4-cuon-ngang/16-dt-iphone-admin-bang-diem-ban-cu.jpg) | G4-6: ô chọn học phần "Triết học Mác - Lênin · HK1 2026-2027" nằm gọn trong khung, thanh trên cùng đủ bề rộng. Bảng điểm cuộn trong khung (xem 7.6) |
| A, I | Admin | Thanh trên cùng ở mọi trang | Không (A, I) | (trong các ảnh trên) | G4 (PR90). Trên bản cũ, thanh trên cùng ngắn hơn trang ở hai trang G4-5, G4-6 vì trang bị kéo rộng; ảnh chụp lại 04/12 đã đủ bề rộng |

\* Bề rộng màn hình theo CSS px. Máy Android không ghi tên: ước tính từ ảnh, so cỡ chữ với ảnh iPhone (tỉ lệ khoảng 2,75), ra khoảng 393 px.

Ảnh chụp ngày 03/12/2026 từ 19:31 đến 19:54; bốn ảnh chụp lại trên bản đã sửa chụp sáng 04/12/2026 (Chương trình ĐT: iPhone 08:40, Android 08:43; Quản trị › Bảng điểm: Android 09:26, iPhone 09:28). Hai ảnh Bảng điểm gửi qua khung chat nên đã bị thu nhỏ (Android 591×1280, iPhone 924×2000), vẫn đủ rõ để đối chiếu. Dữ liệu trên web thật là dữ liệu kiểm tải sinh tự động (tài khoản `sv26…`, `gvllct01`; xem `docs/van-hanh/10-du-lieu-kiem-tai-tu-khung-dao-tao.md`), không phải người thật, nên không che tên.

### 7.6. Nhận xét: hai trang còn tràn được chụp trên bản cũ

Ảnh Chương trình ĐT và Quản trị › Bảng điểm có **cùng bố cục với ảnh "trước" ở mục 6**. Ô chọn CTĐT cao bất thường, và nút "CTĐT mới" nằm cùng hàng, bị cắt ở mép phải (so ảnh 07 với ảnh 10). Ở bản đã sửa, ô chọn có chiều cao bình thường và nút "CTĐT mới" xuống dòng.

Kiểm tra tối 03/12 (khoảng 21:30) cho thấy web thật đang chạy `/assets/index-k62D2FeE.js`. Tệp này **trùng tên băm và dung lượng** với bản dựng `master` sau PR #124 trên máy. Bản dựng đó chính là bản đã rà ở mục 6, không còn trang nào cuộn ngang. Lệnh ở 7.1 cũng ra `2` và `1`.

Như vậy, lúc chụp, điện thoại vẫn chạy mã cũ. Có hai khả năng: máy chủ được cập nhật sau khi chụp, hoặc tab đã mở từ trước khi cập nhật. Trang web chạy một lần rồi giữ mã trong bộ nhớ, nên không tự lấy bản mới khi chưa tải lại trang. Đây **không phải lỗi mới**, không cần PR sửa.

Việc còn lại (đã làm xong sáng 04/12, xem hai phần cập nhật bên dưới):
1. Mở **tab mới** (tốt nhất là tab ẩn danh), chạy lệnh ở 7.1 để chắc chắn ra `2` và `1`.
2. Đăng nhập Admin và chụp lại hai trang trên cả hai máy:
   - `16-dt-android-admin-ctdt.jpg`, `16-dt-iphone-admin-ctdt.jpg`
   - `16-dt-android-admin-bang-diem.jpg`, `16-dt-iphone-admin-bang-diem.jpg`
3. Cập nhật hai dòng tương ứng ở 7.5. Nếu đạt, chuyển dòng 1 mục 5 thành "Đã thử". Giữ ảnh `-ban-cu` làm ảnh "trước" trên điện thoại thật.

**Cập nhật sáng 04/12/2026: Chương trình ĐT đã chụp lại, đạt.** Trước khi chụp, đã kiểm tra web thật: tệp chạy là `/assets/index-k62D2FeE.js`, băm SHA-256 bắt đầu bằng `ebcb98915bbda432` (trùng bản dựng `master` sau PR #124), lệnh ở 7.1 ra `2` rồi `1`. Hai ảnh mới, cùng tài khoản Admin, cùng CTĐT "Khung đào tạo Công nghệ thông tin (áp dụng từ khóa 2023)":

| | Bản cũ (03/12) | Bản đã sửa (04/12) |
|---|---|---|
| Ô chọn CTĐT | Cao hai dòng, nút "CTĐT mới" cùng hàng và bị cắt ở mép phải | Một dòng, nút "CTĐT mới" xuống dòng bên dưới |
| Thanh trên cùng, tiêu đề | Trang bị kéo sang trái; thanh trên cùng ngắn hơn trang; mất chữ đầu tiêu đề | Thanh trên cùng đủ bề rộng, thấy đủ logo, tiêu đề, "Tên CTĐT", "Ngành", "Tổng TC yêu cầu" |
| Nút "Thêm module" | Nằm lệch, cạnh phải ngoài màn hình | Nằm gọn ở mép phải, cùng hàng với "Module (5)" |

Ghi chú nhỏ, không phải cuộn ngang: trên Android, nút bảng màu nổi che một phần biểu tượng xóa của dòng module đầu (cùng kiểu với ghi chú trang Học phí ở 7.5). Hộp xanh "đáp ứng đủ chương trình" có một câu màu đỏ "Tổng tín chỉ các module khác tổng TC yêu cầu" (120/116); đây là nội dung dữ liệu, có sẵn ở cả ảnh bản cũ, nằm ngoài phạm vi G4.

Hai ảnh chỉ chụp phần đầu trang; việc vuốt ngang theo 7.3 chưa có ảnh riêng, kết luận "không cuộn ngang" dựa vào việc bố cục nằm đủ trong màn hình.

**Cập nhật 04/12/2026 (09:26–09:28): Quản trị › Bảng điểm đã chụp lại, đạt.** Lúc này web thật chạy `/assets/index-iowvz8Oj.js` (bản triển khai sau PR #127); lệnh ở 7.1 vẫn ra `2` rồi `1`, tức vẫn có bản sửa PR #124. Hai ảnh mới cùng tài khoản Admin, cùng tab "Nhập theo lớp", cùng học phần với ảnh bản cũ:

| | Bản cũ (03/12) | Bản đã sửa (04/12) |
|---|---|---|
| Ô chọn học phần "Triết học Mác - Lênin · HK1 2026-2027" | Rộng hơn khung thẻ, lòi ra mép phải màn hình | Nằm gọn trong thẻ, mũi tên chọn thấy đủ |
| Thanh trên cùng | Ngắn hơn trang (trang bị kéo rộng), để lộ dải trắng bên phải | Đủ bề rộng màn hình |
| Thẻ "Bảng điểm sinh viên" | Hẹp hơn ô chọn bên trong | Đủ bề rộng, ô chọn và nút "Xuất tất cả" nằm trong thẻ |
| Bảng điểm (246 sinh viên) | Cuộn trong khung | Cuộn trong khung; cột "[KIỂM THỬ V3] Đề A" bị cắt ở mép khung là do bảng cuộn bên trong, đúng như 7.3 (không tính là lỗi) |

Như vậy cả hai trang từng tràn ở ảnh 03/12 đều do điện thoại còn chạy mã cũ, đúng nhận định ở trên. Không cần PR sửa mã.

### 7.7. Kết quả việc 12 tuần 8: Đạt

Tối 03/12, người thực hiện (Nguyễn Thanh Tùng) định để hai trang Chương trình ĐT và Quản trị › Bảng điểm sang tuần 10. Sáng 04/12 đã chụp lại xong cả hai trang (7.6), nên **không cần chuyển sang tuần 10**, và việc 12 tuần 8 chuyển từ "đạt một phần" thành **đạt**:

- Rà khổ hẹp 5 vai trò (mục 6), PR #124 sửa 3 chỗ tràn (G4-4, G4-5, G4-6).
- 18 ảnh trên điện thoại thật ngày 03/12 và 4 ảnh chụp lại ngày 04/12, trên một máy Android (Chrome, khoảng 393 px) và một iPhone (Safari, 390 px). Cả 9 mục ở 7.5 không cuộn ngang trên bản đã sửa.
- Giữ 4 ảnh `-ban-cu` làm ảnh "trước" trên điện thoại thật.

Ghi chú hình thức, không thuộc G4 và không cần sửa ngay: nút đổi giao diện nổi ở góc phải dưới che một phần nội dung (trang Học phí, dòng module đầu ở Chương trình ĐT, câu hướng dẫn ở Bảng điểm trên iPhone).

Nếu sau này web thật bị triển khai lại từ bản cũ, chạy lệnh ở 7.1: ra `0` và `0` thì báo người giữ máy chủ triển khai lại.

[PR56]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/56
[PR89]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/89
