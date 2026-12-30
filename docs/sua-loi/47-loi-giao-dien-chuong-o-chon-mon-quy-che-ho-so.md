# 47. Lỗi giao diện: chuông không tự hiện deadline mới, ô chọn môn trùng tên và mã, Quy chế điểm ở 1440 px và khổ hẹp, Hồ sơ đếm sai môn đang học

Người thực hiện: Trần Đức Tùng. Ngày: 29/12/2026. Công cụ AI: Claude Code (`claude-opus-5-5`). Nguồn: L36, L38, L40, L48 trong danh sách lỗi của việc 13 tuần 12; việc 2 tuần 13.

Nhánh `fix/tuan13-viec2-loi-giao-dien`, cắt từ `origin/master` `6c42420` (sau PR #204).

## Vấn đề

1. **L36.** Chuông không tự hiện deadline mới: giáo viên thêm deadline thì sinh viên phải tải lại trang mới thấy. Tin nhắn mới thì tự hiện. Nguồn: thử nghiệm người dùng (4 người báo), đã tái hiện ngày 24/12.
2. **L38.** Ô chọn môn (trang Quy chế điểm) có nhiều dòng trùng tên và mã, ví dụ ba dòng "Triết học Mác - Lênin · GEN101 · 3 TC", không phân biệt được. Nguồn: thử web thật việc 6 tuần 12.
3. **L40.** Trang Quy chế điểm ở 1440 px: nút "Điểm BT", "Chuyên cần" xuống hai dòng; ô "Bỏ bài thấp nhất" và "Cách tính chuyên cần" bị cắt chữ. Khổ hẹp (khoảng 505 px): nút tròn đổi giao diện che một phần ô Hệ số và dòng giải thích cuối trang. Nguồn: thử web thật việc 6 tuần 12.
4. **L48.** Trang Hồ sơ ghi "Môn đang học", "TC đang học" bằng mọi môn được gán, kể cả môn đã kết thúc (sinh viên đã học xong thấy "Môn đang học 37"). Nguồn: thử web thật, biên bản thử bổ sung ngày 24/12.

## Nguyên nhân

- **L36:** trang chỉ đọc deadline và lịch thi một lần khi mở (`loadAppData` trong `app.js`); chuông dựng từ dữ liệu đó. Phần tải lại mỗi 60 giây chỉ có tin nhắn.
- **L38:** dòng phụ của ô chọn môn (`components/SubjectPicker.js`) chỉ ghi mã và tín chỉ. Cùng một môn mở ở nhiều năm học có cùng tên, mã, tín chỉ.
- **L40:** từ 1400 px (mốc `xxl`) trang chia hai thẻ "Cột bài tập tính điểm" và "Tỉ lệ điểm" thành hai cột ngang nhau (`col-xxl-6`); ở 1440 px mỗi thẻ chỉ còn khoảng nửa màn hình. Khổ hẹp: khoảng trống cuối trang (72 px) nhỏ hơn nút tròn (cao 52 px, cách đáy 24 px).
- **L48:** `pages/Profile.js` đếm `subjects.length` và tổng tín chỉ mọi môn được gán.

## Cách sửa

| Lỗi | Tệp | Nội dung |
|---|---|---|
| L36 | `utils/sharedSync.js` | Thêm `refreshShared()`: đọc lại dữ liệu chung, chỉ đặt lại khóa có thay đổi; đánh dấu `echoGuard` trước để không gửi ngược bản vừa đọc; người dùng vừa sửa trong lúc chờ thì giữ bản đang sửa; đọc lỗi thì giữ dữ liệu cũ (giống biên bản 45) |
| L36 | `app.js` | Đọc lại `deadlines`, `exams` mỗi 60 giây khi tab đang hiện và khi quay lại tab; đăng xuất hoặc đổi tài khoản thì bỏ kết quả |
| L38 | `utils/scope.js`, `components/SubjectPicker.js` | Thêm `subjectNote()`: môn không trùng giữ "mã · tín chỉ" như cũ; trùng tên và mã thì thêm học kỳ ("HK1 · 2026-2027"); trùng cả học kỳ hoặc chưa có học kỳ thì thêm mã nội bộ ("#5") |
| L40 | `pages/GradingPolicy.js` | Hai thẻ luôn chiếm hết chiều ngang (bỏ `col-xxl-6`); nút "Điểm BT", "Chuyên cần" không xuống dòng (`text-nowrap`) |
| L40 | `style.css` | Khoảng trống cuối trang (`.app-main`) từ 72 px lên 96 px |
| L48 | `utils/transcript.js`, `pages/Profile.js` | `summarize()` trả thêm `inProgressCount` (môn đang học chưa có điểm đạt); Hồ sơ dùng `inProgressCount` và `inProgressCredits` của bảng điểm |

## Kiểm tra

### Kiểm thử tự động (chạy trong CI)

| Tệp | Ca mới | Kết quả |
|---|---|---|
| `tests/logic.test.mjs` | L48: 5 môn được gán, chỉ 1 môn đang học → `inProgressCount` 1, `inProgressCredits` 3; sửa ca cũ cho có `inProgressCount` | 330/330 đạt |
| `tests/logic.test.mjs` | L38: môn không trùng giữ nhãn cũ; trùng tên mã khác học kỳ thêm học kỳ; trùng cả học kỳ thêm `#id`, mọi dòng khác nhau | |
| `tests/logic.test.mjs` | L36: deadline mới được đặt vào và không gửi ngược; không có gì mới thì không đặt lại; đang sửa thì không ghi đè; máy chủ trả rỗng hoặc thiếu khóa thì không đổi; đọc lỗi thì giữ dữ liệu cũ | |

`npm run lint` không có lỗi ở mã của nhánh, `npm run build` đạt. `npm run test:coverage` đạt ngưỡng 75%: tổng 78,56% dòng; `utils/sharedSync.js`, `utils/transcript.js` 100%, `utils/scope.js` 99,69%.

L40 là lỗi bố cục nên kiểm bằng thử tay.

CI của PR: kết quả ở mục **Checks** của PR.

### Thử tay (máy cá nhân, API tạm, dữ liệu giả)

API tạm (`server/studytask_api.py serve`, thư mục dữ liệu tạm) và giao diện `npm run dev` chạy từ nhánh sửa. Tài khoản thử: Admin, một giáo viên, một sinh viên; môn học và deadline là dữ liệu giả; thư mục dữ liệu đã xóa sau khi thử.

| # | Lỗi | Thao tác | Kết quả | Ảnh |
|---|---|---|---|---|
| 1 | L48 | Sinh viên được gán 3 môn: 2 môn đang học (3 + 2 TC), 1 môn đã kết thúc (3 TC); mở Hồ sơ | "Môn đang học" 2, "TC đang học" 5 (cách cũ: 3 và 8) | [01](../kiem-thu/anh/loi-giao-dien-viec2-tuan-13/01-ho-so-mon-dang-hoc.jpg) |
| 2 | L36 | Sinh viên mở trang, mở chuông | Chuông 0, "Không có thông báo mới" | [02](../kiem-thu/anh/loi-giao-dien-viec2-tuan-13/02-chuong-truoc-khi-them-deadline.jpg) |
| 3 | L36 | Giáo viên thêm deadline "Nộp báo cáo đồ án giữa kỳ" (môn Lập trình Web); sinh viên không tải lại trang | Trong vòng 60 giây chuông lên 1, có deadline mới; tiêu đề tab "(1) StudyTask…" | [03](../kiem-thu/anh/loi-giao-dien-viec2-tuan-13/03-chuong-tu-hien-deadline-moi.jpg) |
| 4 | L36 | Admin (có quyền ghi dữ liệu chung) đang mở trang Quy chế điểm; giáo viên thêm deadline thứ hai | Chuông của Admin tự hiện đủ 2 deadline. Nhật ký API tạm chỉ có 3 lần ghi dữ liệu chung (tạo dữ liệu mẫu và 2 lần của giáo viên): trang không gửi ngược bản vừa đọc | [04](../kiem-thu/anh/loi-giao-dien-viec2-tuan-13/04-chuong-admin-du-hai-deadline.png) |
| 5 | L38 | Quy chế điểm: mở ô chọn môn, gõ "triet" (3 môn "Triết học Mác - Lênin", GEN101, 3 TC) | Ba dòng: "HK1 · 2025-2026", "HK1 · 2026-2027 · #5", "HK1 · 2026-2027 · #6" | [05](../kiem-thu/anh/loi-giao-dien-viec2-tuan-13/05-o-chon-mon-trung-ten-ma.png) |
| 6 | L40 | Quy chế điểm ở 1736 px | Hiện bình thường | [06](../kiem-thu/anh/loi-giao-dien-viec2-tuan-13/06-quy-che-1736px.jpg) |
| 7 | L40 | Quy chế điểm ở 1440 px | Nút "Điểm BT", "Chuyên cần" một dòng | [07](../kiem-thu/anh/loi-giao-dien-viec2-tuan-13/07-quy-che-1440px-nut-mot-dong.jpg) |
| 8 | L40 | Cùng 1440 px, phần Tỉ lệ điểm | Ô "Bỏ bài thấp nhất", "Cách tính chuyên cần" hiện đủ chữ | [08](../kiem-thu/anh/loi-giao-dien-viec2-tuan-13/08-quy-che-1440px-o-chon-du-chu.jpg) |
| 9 | L40 | Khổ 505 px, bảng Cột bài tập | Ô Hệ số không bị che | [09](../kiem-thu/anh/loi-giao-dien-viec2-tuan-13/09-quy-che-505px-o-he-so.jpg) |
| 10 | L40 | Khổ 505 px, kéo xuống cuối trang | Dòng giải thích và nút "Lưu tỉ lệ" nằm trên nút tròn, không bị che | [10](../kiem-thu/anh/loi-giao-dien-viec2-tuan-13/10-quy-che-505px-cuoi-trang.jpg) |

Cỡ 1736, 1440 và 505 px đặt bằng chế độ giả lập khung hình của trình duyệt; chưa thử trên điện thoại thật. Ở bước 3, 4 giáo viên thêm deadline bằng lệnh gửi lên API tạm (giống thao tác lưu của trang giáo viên trên máy khác).

## Giới hạn

- Chuông hiện deadline mới chậm nhất khoảng 60 giây, không tức thì như tin nhắn (tin nhắn có kênh realtime riêng). Tab bị ẩn thì không đọc lại; khi quay lại tab thì đọc ngay.
- Chỉ đọc lại `deadlines` và `exams` (hai nguồn của chuông); các dữ liệu chung khác vẫn đọc khi mở trang.
- Phát hiện khi thử tay, chưa sửa: khung "Môn học đang theo học" ở trang Hồ sơ vẫn liệt kê môn đã kết thúc. L48 chỉ nói về số liệu thống kê, đã đúng.
- Đã cài lên máy chủ ngày 30/12/2026 (commit `235850b`, 02:24 UTC): tệp khớp mã băm, `smoke_live.py` đạt. Chưa thử tay lại trên web thật sau khi cài.