# Mô phỏng các nhiệm vụ thử nghiệm N1–N9 (tuần 10)

> **Đây là mô phỏng kỹ thuật do nhóm và AI thực hiện, không có sinh viên tham gia.** Kết quả chỉ cho biết các nhiệm vụ có làm được trên web thật không; **không tính vào K1–K7, B1–B6** của [biên bản](bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md) và không thay cho phản hồi của người dùng.

Việc 8 kế hoạch tuần 10. Nguyễn Thanh Tùng (24TX810027) đăng nhập; AI thao tác. Lượt mô phỏng đầu chỉ xem, không sửa dữ liệu; phần bổ sung dữ liệu và nộp thử ghi ở mục 6.

## 1. Kết luận

Chạy ngày 10/12/2026, từ 08:53 đến 08:55. Lúc chạy, dữ liệu của `sv2610019` **chưa đủ** cho hai nhiệm vụ:

- **N4 (nộp bài):** cả 22 bài tập đều đã qua hạn, không có bài còn hạn để nộp.
- **N3 (tài liệu, thông báo):** có tài liệu, nhưng không môn nào có thông báo của giáo viên.

Cùng ngày, hai dữ liệu này **đã được bổ sung** trên tài khoản giáo viên (mục 6). Kiểm lại bằng `sv2610019`: **N3 và N4 đều đạt** (mục 6). Như vậy N1–N6 và N8 đều làm được trên web thật.

N2, N5, N6, N8 làm được. N5 làm được nhưng khó thấy (mục 5). N9 đạt. N7 **đạt một phần**: xem điểm được, chưa làm đề mới vì cả 5 đề đều hết hạn (mục 8).

## 2. Điều kiện

| Mục | Nội dung |
|---|---|
| Web | https://sutdytask.io.vn, commit `6c28080` (nhóm xác nhận ngày 10/12/2026) |
| Tài khoản | `sv2610019` (mô phỏng), `gvtoan05` (bổ sung dữ liệu); người dùng tự nhập mật khẩu, AI không nhận và không ghi mật khẩu |
| Lượt chạy | MP1: khổ máy tính 1280 × 800; MP2: khổ điện thoại 375 × 812, **giả lập trên trình duyệt**, không phải điện thoại thật |

## 3. Kết quả lượt mô phỏng đầu

N3 và N4 ở bảng này là kết quả **trước khi** bổ sung dữ liệu; kết quả kiểm lại ở mục 6.

"Đạt": làm được theo đúng đường đi trong [hướng dẫn](huong-dan-thu-nghiem-nhom-sinh-vien.md). Không ghi thời gian, vì thời gian AI thao tác không đại diện cho người dùng.

| # | Nhiệm vụ | MP1 máy tính | MP2 điện thoại | Ghi chú |
|---|---|---|---|---|
| N1 | Đăng nhập | Đạt | Không thử lại | Người dùng tự đăng nhập một lần, lượt MP2 dùng tiếp phiên đó |
| N2 | Đọc số việc sắp đến hạn | Đạt | Đạt | Số deadline (5) khớp trang Deadline; số bài tập hiện sai, xem lỗi 1 |
| N3 | Tìm tài liệu, thông báo của môn | **Đạt một phần** | **Đạt một phần** | Giải tích 1 có 5 tài liệu; cả 5 môn không có thông báo của giáo viên. Ở MP2 chỉ kiểm tra trang mở được, không mở danh sách tài liệu |
| N4 | Nộp PDF | **Chưa làm được** | **Chưa làm được** | Mở được khung nộp bài ở cả hai khổ, nút hiện đủ; không có bài còn hạn nên không nộp thử |
| N5 | Tìm deadline gần nhất | Đạt, khó thấy | Đạt, khó thấy | Xem lỗi 3 |
| N6 | Tìm lịch thi | Đạt | Đạt | Thẻ "Lịch thi" và "Lịch học theo tháng" khớp nhau cả 5 môn (đối chiếu ở MP1) |
| N7 | Trắc nghiệm | **Đạt một phần** | – | Xem điểm được; không còn đề để làm (mục 8) |
| N8 | Xem thông báo | Đạt | Đạt | Chuông có 2 thông báo lịch thi |
| N9 | Cài lên điện thoại | – | Đạt | Giả lập chỉ kiểm được điều kiện cài; cài thật đã đạt trên Android ngày 09/12 (mục 8) |

Các trang Dashboard, Môn học, Deadline, Lịch học & Lịch thi, Lịch học theo tháng đều không bị cuộn ngang ở khổ 375.

## 4. Đáp án ngày 10/12/2026

Đáp án đổi theo ngày; phải lấy lại đúng ngày thử thật.

| # | Đáp án |
|---|---|
| N2 | Dashboard ghi "5 deadline sắp tới, 4 bài tập cần làm" |
| N3 | Giải tích 1: "Giáo trình Giải tích 1", hai slide chương 1 và 2, "Bài tập Giải tích 1 – Phần 1", "Đề thi mẫu Giải tích 1". Không có thông báo |
| N5 | Thi cuối kỳ Cơ sở lập trình (C/C++), 21/12/2026 |
| N8 | "Lịch thi: Cơ sở lập trình (C/C++)", còn 11 ngày, 10:00, A1.105 |

N6, lịch thi:

| Môn | Ngày | Giờ | Phòng |
|---|---|---|---|
| Cơ sở lập trình (C/C++) | 21/12/2026 | 10:00–11:30 | A1.105 |
| Nhập môn Công nghệ thông tin | 23/12/2026 | 15:15–16:45 | A1.102 |
| Triết học Mác - Lênin | 25/12/2026 | 15:15–16:45 | A1.103 |
| Đại số tuyến tính | 28/12/2026 | 15:15–16:45 | A1.102 |
| Giải tích 1 | 29/12/2026 | 07:30–09:00 | A1.104 |

## 5. Lỗi và điểm khó dùng phát hiện được

Cả bốn lỗi **đã sửa ở [PR 144](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/144)**, chưa gộp và chưa triển khai lên web thật. Số dòng dưới đây theo commit `6c28080`.

| # | Vấn đề | Nguyên nhân | Ảnh hưởng |
|---|---|---|---|
| 1 | Dashboard ghi "4 bài tập cần làm" trong khi còn 8 bài chưa nộp | `pages/Dashboard.js` dòng 112 cắt danh sách còn 4 mục rồi dòng 305 đếm danh sách đã cắt. Dòng 111 làm tương tự với deadline, tối đa 5 | **Sai số liệu**; người tham gia N2 đọc phải số sai. Khung này ưu tiên bài cũ nhất, nên 4 bài đã quá hạn lâu **che mất bài còn hạn duy nhất** (bài thử tạo ở mục 6 không hiện trên Dashboard) |
| 2 | Sinh viên thấy nút "Thêm deadline" ở Dashboard, bấm vào chỉ mở trang Deadline, trang này không có nút thêm | `pages/Dashboard.js` dòng 306 hiện nút cho sinh viên; `pages/Deadlines.js` dòng 152 lại ẩn nút với sinh viên | Nút dẫn tới chỗ không làm được |
| 3 | Trang Deadline mặc định xếp theo ngày, lẫn cả việc đã xong, nên deadline gần nhất nằm ở dòng 11/15: cách đầu trang khoảng 2 màn hình ở máy tính, 3,6 màn hình ở điện thoại | `pages/Deadlines.js` dòng 80, 120. Bấm thẻ lọc "Chưa làm" thì thấy ngay | Khó tìm đúng chức năng lõi của đề tài |
| 4 | Trang Trắc nghiệm ghi "5 đề đang mở, Chưa làm: 1" trong khi cả 5 đề hết hạn từ 27/11/2026 | `pages/Quiz.js` chỉ xét trạng thái đề, không xét hạn | Tưởng còn đề để làm nhưng không có nút "Làm bài" |

## 6. Dữ liệu đã bổ sung ngày 10/12/2026

Tạo bằng tài khoản `gvtoan05`, môn Giải tích 1; tải lại trang thì dữ liệu vẫn còn.

| Cho | Dữ liệu |
|---|---|
| N4 | Bài tập "[Thử nghiệm] Bài nộp thử tuần 10", hạn 19/12/2026, có bật nộp bài, nhận `.pdf`, `.doc`, `.docx` |
| N3 | Ghi chú của môn: "[Thử nghiệm StudyTask] Bài nộp thử tuần 10 mở đến hết ngày 19/12/2026, không tính điểm. Sinh viên không tham gia buổi thử thì bỏ qua." |

Bài tập và ghi chú gắn với **cả môn Giải tích 1**, nên sinh viên các lớp khác học môn này cũng thấy, không riêng CNTT26-10. Vì vậy cả hai đều ghi rõ là thử nghiệm, không tính điểm. **Phải xóa sau buổi thử** (hướng dẫn mục A5): khi còn đó, bài tập thử là một cột điểm của môn. Nếu giáo viên đã cấu hình cột điểm cho Giải tích 1 thì cột mới tính vào "Chuyên cần", nên có thể kéo giảm điểm tham gia của người không nộp; chưa kiểm tra môn này đã cấu hình chưa.

### Kiểm lại bằng `sv2610019`

Ở khung trình duyệt rộng 518 điểm ảnh; người dùng tự chọn tệp và bấm "Nộp bài".

| Kiểm | Kết quả |
|---|---|
| N3: thấy thông báo | **Đạt.** Hiện ở thẻ môn Giải tích 1 và ở chuông |
| N4: nộp một tệp PDF trước hạn | **Đạt.** Hiện "Đã nộp ngày 10/12/2026" và tên tệp; mở tệp trả về 200, `application/pdf`; tiến độ từ 14/23 lên 15/23 |
| Dọn: bấm "Hủy nộp", tải lại trang | **Đạt.** Bài về "chưa nộp", tiến độ về 14/23, liên kết tệp cũ trả về 404 |

## 7. Việc cần làm trước khi thử thật

1. Dùng đúng tệp `thu-nghiem-NTxx.pdf` cho người tham gia: tệp nộp lên thì giáo viên môn xem được.
2. Triển khai bản sửa lỗi lên web thật trước buổi thử, rồi ghi commit mới vào biên bản mục 1.
3. Lấy lại đáp án mục 4 đúng ngày thử. Sau khi bổ sung dữ liệu, chuông (N8) đã có 3 mục: thêm "Thông báo: Giải tích 1"; Dashboard ghi 14/23 bài tập. Triển khai bản sửa lỗi 1 thì đáp án N2 đổi.

## 8. N7 và N9 (10/12/2026, tài khoản `sv2610019`)

**N7, trắc nghiệm: đạt một phần.**

- Xem điểm: được. Đề Giải tích 1 đã nộp ngày 26/11/2026 hiện 4/10 điểm, đúng 4/10 câu, không lộ đáp án đúng.
- Làm đề mới: chưa thử. Cả 5 đề đã hết hạn từ 27/11/2026; 4 đề đã nộp, 1 đề chưa nộp không còn nút "Làm bài".
- Muốn thử phải nhờ giáo viên mở một đề mới. Việc này **không dọn sạch được**: máy chủ không cho ai, kể cả Admin, xóa đề đã mở (`guard_quizzes` trong `server/studytask_api.py`); đề hiện cho mọi sinh viên học môn đó và mặc định thành một cột điểm của môn.

**N9, cài lên điện thoại: đạt.**

- Web thật ngày 10/12/2026, khổ 375 giả lập: HTTPS; `manifest.json` và 3 biểu tượng tải được; `display: standalone`; service worker đang chạy; có biểu tượng cho iPhone. Trình duyệt giả lập không hỗ trợ nút cài nên bảng "Tùy chỉnh giao diện" hiện hướng dẫn cài bằng menu, đúng thiết kế.
- Cài trên máy thật: đã đạt ngày 09/12/2026 (Samsung Galaxy A55 5G, Chrome 158, có ảnh), xem [kiểm thử PWA](kiem-thu-pwa-toi-thieu.md) mục 6.3. iPhone chưa thử.
