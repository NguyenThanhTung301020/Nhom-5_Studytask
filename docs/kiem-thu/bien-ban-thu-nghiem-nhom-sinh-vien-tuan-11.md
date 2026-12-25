# Biên bản thử nghiệm StudyTask với nhóm sinh viên và đo KPI, tuần 11 ([D3] mục 18)

> **Tình trạng (chốt 18/12/2026): đạt một phần, dừng ở phạm vi hiện tại.**
>
> Đã tổ chức lần thử mới ngày 17/12/2026. Có 15 phiếu phản hồi (Google Form), cả 15 đồng ý tham gia.
>
> Đã có:
> - tỉ lệ hoàn thành từng nhiệm vụ, **theo tự khai** trên phiếu;
> - điểm SUS, mức hữu ích, phản hồi.
>
> **Chưa đo:**
> - thời gian thao tác (K5), thời gian tra cứu (K6), số thao tác sai (B2): người điều phối chỉ ghi giờ bắt đầu của người tham gia, không bấm giờ từng nhiệm vụ;
> - tỉ lệ nộp đúng hạn đối chiếu trên tài khoản (K7);
> - thời lượng mỗi phiên (K2): không có minh chứng giờ bắt đầu, giờ kết thúc phiên.
>
> **Minh chứng có:** phiếu Google Form (tệp tải về và bảng tính gốc, đã đối chiếu). Theo Nguyễn Thanh Tùng, bài nộp (N4) và kết quả trắc nghiệm (N7) của 15 tài khoản thử có trên web, khớp khung giờ hai đợt; biên bản không trích các dữ liệu này. Không có giờ bắt đầu, phiếu quan sát hay ảnh chụp buổi thử (Nguyễn Thanh Tùng xác nhận ngày 18/12/2026).
>
> **Phạm vi:** nhóm dừng ở mức hiện tại, không tổ chức đợt thử bổ sung vì không đủ thời gian (đồ án tốt nghiệp hệ không chính quy, 3 sinh viên). Các mục chưa đo ở trên ghi nhận là giới hạn phạm vi, không phải lỗi phát sinh (mục 9.3).
>
> Kết quả tuần 10 giữ nguyên ở [biên bản tuần 10](bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md); biên bản này không thay thế.

Việc 10 tuần 11. Người thực hiện: Nguyễn Thanh Tùng (24TX810027). Người review: ____________

Tài liệu đi kèm:

- **minh chứng:** [kết quả khảo sát ngày 17/12/2026](ket-qua-khao-sat-thu-nghiem-17-12.md), toàn bộ 15 phiếu, ẩn danh KS01–KS15;
- [hướng dẫn 9 nhiệm vụ](huong-dan-thu-nghiem-nhom-sinh-vien.md) (tuần 10, giữ nguyên);
- [kịch bản, biểu mẫu và cách tính KPI tuần 11](thu-nghiem-nguoi-dung.md#kich-ban-thu-nghiem-tuan-11);
- công cụ tổng hợp `scripts/kiem-thu/tong-hop-thu-nghiem.py`.

Mọi số trong biên bản chạy lại được bằng công cụ này trên tệp Google Form (giữ ngoài repo).

## 1. Mục tiêu

Có số liệu thực tế về tính khả thi ([Bảng 2] mục 3, [D3] mục 18) từ **một lần thử mới**, theo đúng 9 nhiệm vụ đã thống nhất ở tuần 10. Cụ thể:

- số người, thời gian, phản hồi, như GVHD yêu cầu ở báo cáo tuần 9, Phần 3;
- các KPI thao tác còn thiếu ở tuần 10: tỉ lệ hoàn thành, thời gian thao tác, thời gian tra cứu.

Lần thử này không dùng lại số liệu khảo sát ngày 26/11/2026.

## 2. Thời gian tổ chức thực tế

| Mục | Nội dung |
|---|---|
| Ngày | 17/12/2026 |
| Giờ gửi phiếu phản hồi | 14:05 đến 14:37 (dấu thời gian của Google Form, 15 phiếu) |
| Đợt thử (theo giờ gửi phiếu) | **Đợt 1:** phiếu gửi 14:05–14:15, 8 người (KS01–KS08: 5 trực tiếp, 1 gọi video, 2 tự làm; 6 máy tính, 2 điện thoại). **Đợt 2:** phiếu gửi 14:26–14:37, 7 người (KS09–KS15: 2 trực tiếp, 2 gọi video, 3 tự làm; 3 máy tính, 4 điện thoại). Giữa hai đợt không có phiếu nào trong 10 phút (14:16–14:26) (Nguyễn Thanh Tùng xác nhận ngày 18/12/2026) |
| Địa điểm | Không ghi, theo thỏa thuận tham gia ẩn danh giữa nhóm và người tham gia; không phải điều kiện bắt buộc của việc này (Nguyễn Thanh Tùng xác nhận ngày 18/12/2026) |
| Giờ bắt đầu từng người | **Không có minh chứng**, không đưa vào biên bản và không dùng để tính. Bảng tính Google của biểu mẫu chỉ có một trang câu trả lời, 54 cột như tệp `.xlsx`, **không có cột giờ bắt đầu**. Giới hạn phạm vi, không phải lỗi phát sinh (mục 9.3) |
| Thời lượng mỗi phiên (K2) | **Không tính**: không có giờ bắt đầu, giờ kết thúc từng người; giờ gửi phiếu gồm cả thời gian điền phiếu. Chỉ có khung giờ hai đợt ở trên |
| Phiên bản web | Giao diện **`bc4f71e`** (merge PR #171, 11:35 ngày 17/12). Cách xác định, tra lúc 19:04 ngày 17/12: `index.html` trên https://sutdytask.io.vn gọi `assets/index-CsC7j2sw.js` và `assets/index-D061tSg4.css`; dựng lại bằng `vite build` thì chỉ `bc4f71e` ra đúng tệp JS này (`a4ada9c`, `09b10fc`, `c733581` ra tệp khác). Máy chủ báo `index.html` sửa lần cuối lúc 11:47 ngày 17/12 (`Last-Modified: 04:47 GMT`), trước giờ thử, nên buổi thử chạy bản này. Phiên bản API máy chủ không có tuyến để tra; chưa xác nhận |
| Tài khoản | **15 tài khoản sinh viên giả lập riêng, `sv2603001` đến `sv2603015`**, mỗi người một tài khoản (Nguyễn Thanh Tùng xác nhận ngày 18/12/2026). Khác [hướng dẫn](huong-dan-thu-nghiem-nhom-sinh-vien.md) mục A1 của tuần 10 (một tài khoản dùng chung), nên giới hạn "mỗi tài khoản nộp một đề một lần" ở A1 không ảnh hưởng buổi thử này. Không dùng tài khoản thật, không ghi mật khẩu |

## 3. Số người tham gia thực tế (K1)

**15 người**, cả 15 chọn "Tôi đồng ý tham gia và cho phép nhóm dùng câu trả lời ẩn danh". Mã KS01–KS15 theo thứ tự gửi phiếu. Không thu họ tên, MSSV, email. Câu trả lời từng phiếu: [minh chứng](ket-qua-khao-sat-thu-nghiem-17-12.md) mục 2.

| Đặc điểm | Số người |
|---|---|
| Hình thức thử | Trực tiếp, có người điều phối quan sát: 7; qua gọi video, chia sẻ màn hình: 3; tự làm, không có người quan sát: 5 |
| Thiết bị | Máy tính: 9; điện thoại: 6 |
| Trình duyệt | Chrome: 10; Edge: 2; Firefox: 1; Cốc Cốc: 1; Safari: 1 |
| Năm học (tự khai) | Năm 1: 2; năm 2: 3; năm 3: 5; năm 4: 1; "Khác": 4 |
| Trước buổi thử đã dùng StudyTask | Rồi: 9; chưa: 6 |
| Công cụ đang dùng để theo dõi deadline (chọn nhiều) | Zalo nhóm lớp: 7; LMS của trường: 6; trang LMS do giáo viên tự cung cấp: 2; ghi tay: 1; ghi chú trên điện thoại: 1 |

Không ai bỏ dở phiếu. Theo thỏa thuận ẩn danh, nhóm không thu thêm thông tin người tham gia; vì vậy phiếu không cho biết ai trong 4 người chọn năm học "Khác" là sinh viên, hay ai đã trả lời khảo sát tuần 10. Ghi nhận là giới hạn phạm vi, không phải lỗi phát sinh (mục 9.3).

## 4. Phương pháp thực hiện

- Theo [hướng dẫn](huong-dan-thu-nghiem-nhom-sinh-vien.md) Phần B (9 nhiệm vụ): mỗi người làm N1–N9 trên **tài khoản riêng** (mục 2), rồi điền phiếu phản hồi Google Form ([kịch bản](thu-nghiem-nguoi-dung.md#kich-ban-thu-nghiem-tuan-11) mục 4). Chia 2 đợt (mục 2).
- Trạng thái từng nhiệm vụ do **người tham gia tự khai** trên phiếu, theo mã ở [kịch bản](thu-nghiem-nguoi-dung.md#kich-ban-thu-nghiem-tuan-11) mục 3.3:
  - 1 = Tự làm được ngay;
  - 2 = Làm được nhưng phải mò;
  - 3 = Làm được khi có người hỗ trợ;
  - 4 = Không làm được;
  - 5 = Không được giao / bỏ qua.
- **Không bấm giờ từng nhiệm vụ**, không ghi số thao tác sai; giờ bắt đầu từng người không có minh chứng (mục 2).
- Tổng hợp bằng `scripts/kiem-thu/tong-hop-thu-nghiem.py` theo công thức ở [kịch bản](thu-nghiem-nguoi-dung.md#kich-ban-thu-nghiem-tuan-11) mục 5. Lượt được giao là các lượt mã 1–4; mã 5 không tính vào mẫu số.
- Thời gian tối đa trước khi trợ giúp: **không ghi lại** trước buổi thử; không có trên web hay phiếu.

**Dữ liệu dùng cho nhiệm vụ** (môn nêu cho N3, N6, bài tập N4, đề N7, đáp án N2, N5, N8): **không ghi lại** trước buổi thử và không tra lại trên 15 tài khoản thử; dừng ở phạm vi hiện tại.

## 5. Danh sách 9 nhiệm vụ

Giữ nguyên [hướng dẫn](huong-dan-thu-nghiem-nhom-sinh-vien.md) Phần B, không thêm nhiệm vụ.

| # | Nhiệm vụ | Chức năng |
|---|---|---|
| N1 | Mở trang web, đăng nhập bằng tài khoản được cấp | Đăng nhập |
| N2 | Cho biết trên Dashboard hiện có bao nhiêu việc sắp đến hạn | Dashboard |
| N3 | Mở một môn học, tìm tài liệu và thông báo của giáo viên | Môn học |
| N4 | Nộp tệp PDF cho một bài tập, kiểm tra bài đã được ghi nhận | Nộp bài trực tiếp |
| N5 | Tìm deadline gần nhất (tên, ngày hết hạn) | Deadline (tra cứu) |
| N6 | Tìm ngày, giờ, phòng thi của một môn | Lịch học & lịch thi (tra cứu) |
| N7 | Làm đề trắc nghiệm được chỉ định, xem điểm | Trắc nghiệm |
| N8 | Mở chuông, chỉ ra một thông báo về deadline hoặc lịch thi | Chuông thông báo |
| N9 | Cài StudyTask lên màn hình chính điện thoại (tùy chọn) | PWA |

## 6. Kết quả từng nhiệm vụ (tự khai, 15 phiếu)

| Nhiệm vụ | 1. Tự làm ngay | 2. Phải mò | 3. Có hỗ trợ | 4. Không làm được | 5. Không giao / bỏ qua | Được giao | Hoàn thành (K4) | Không hỗ trợ (B1) | Có hỗ trợ |
|---|---|---|---|---|---|---|---|---|---|
| N1 | 14 | 0 | 1 | 0 | 0 | 15 | 15/15 = 100% | 14/15 = 93,3% | 1/15 = 6,7% |
| N2 | 3 | 10 | 2 | 0 | 0 | 15 | 15/15 = 100% | 13/15 = 86,7% | 2/15 = 13,3% |
| N3 | 9 | 5 | 1 | 0 | 0 | 15 | 15/15 = 100% | 14/15 = 93,3% | 1/15 = 6,7% |
| N4 | 6 | 7 | 2 | 0 | 0 | 15 | 15/15 = 100% | 13/15 = 86,7% | 2/15 = 13,3% |
| N5 | 0 | 8 | 7 | 0 | 0 | 15 | 15/15 = 100% | 8/15 = 53,3% | 7/15 = 46,7% |
| N6 | 0 | 6 | 9 | 0 | 0 | 15 | 15/15 = 100% | 6/15 = 40,0% | 9/15 = 60,0% |
| N7 | 0 | 11 | 4 | 0 | 0 | 15 | 15/15 = 100% | 11/15 = 73,3% | 4/15 = 26,7% |
| N8 | 0 | 8 | 7 | 0 | 0 | 15 | 15/15 = 100% | 8/15 = 53,3% | 7/15 = 46,7% |
| N9 | 0 | 3 | 10 | 0 | 2 | 13 | 13/13 = 100% | 3/13 = 23,1% | 10/13 = 76,9% |
| **Chung** | **32** | **58** | **43** | **0** | **2** | **133** | **133/133 = 100%** | **90/133 = 67,7%** | **43/133 = 32,3%** |

Phân theo trạng thái:

- **Hoàn thành không hỗ trợ (mã 1–2):** 90 lượt. Trong đó chỉ 32 lượt tự làm được ngay, tập trung ở N1, N3, N4, N2.
- **Hoàn thành có hỗ trợ (mã 3):** 43 lượt. Nhiều nhất ở N9 (10/13), N6 (9/15), N5 và N8 (cùng 7/15).
- **Không hoàn thành (mã 4):** 0 lượt.
- **Bỏ qua / không được giao (mã 5):** 2 lượt, đều ở N9. Hai người này (KS01, KS08) cũng chọn "Không thử" ở câu hữu ích của chức năng cài lên màn hình. Không tách được "không giao" hay "bỏ qua".

Nhiệm vụ người tham gia chọn là **khó nhất**: N8 6 người; N9 5; N7 3; "không có nhiệm vụ nào khó" 1.

Các nhiệm vụ không ai tự làm được ngay là N5, N6 (tra cứu), N7, N8, N9.

## 7. KPI

| Mã | KPI | Kết quả tuần 11 (17/12/2026) | Tuần 10 (đối chiếu, [biên bản tuần 10](bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md)) |
|---|---|---|---|
| K1 | Số người tham gia | **15** (7 trực tiếp, 3 gọi video, 5 tự làm) | 12 lượt khảo sát ngày 26/11, không theo 9 nhiệm vụ |
| K2 | Thời gian thử nghiệm | **17/12/2026**, phiếu gửi 14:05–14:37. Thời lượng mỗi phiên: chưa tính được (mục 2) | 26/11/2026, 14:57–15:19 |
| K3 | Phản hồi | Mục 8 | Có, ít góp ý cụ thể |
| K4 | Tỉ lệ hoàn thành (chung) | **133/133 = 100%** theo tự khai; từng nhiệm vụ ở mục 6 | Chưa đo |
| B1 | Tự hoàn thành không hỗ trợ (chung) | **90/133 = 67,7%** theo tự khai | Chưa đo |
| K5 | Thời gian thao tác | **Chưa đo** (không bấm giờ từng nhiệm vụ) | Chưa đo |
| K6 | Thời gian tra cứu (N5, N6) | **Chưa đo** (không bấm giờ) | Chưa đo |
| K7 | Tỉ lệ nộp đúng hạn | **Chưa đo**: 15/15 tự khai làm được N4. Theo Nguyễn Thanh Tùng, bài nộp của 15 tài khoản có trên web, khớp khung giờ hai đợt; chưa trích để tính tỉ lệ | Chưa đo |
| B2 | Thao tác sai trung bình | **Chưa đo** | Chưa đo |
| B3 | Điểm SUS (0–100) | **Trung bình 64,3**; trung vị 67,5; thấp nhất 52,5; cao nhất 77,5 (n = 15) | Không dùng thang SUS |
| B4 | Mức hữu ích (1–5) | Mục 7.1 | Không hỏi |
| B5 | Muốn dùng tiếp | **Có 11/15 = 73,3%**; chưa chắc 4/15; không 0 | Câu hỏi khác: 10/11 sinh viên "Có thể" dùng lâu dài hoặc giới thiệu |
| B6 | Lỗi website được báo | 7 người báo 2 loại lỗi, chưa tái hiện (mục 9) | 0 |

Theo [biên bản tuần 10](bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md) mục 5.3, nhóm không đặt ngưỡng cho các KPI; bảng trên chỉ ghi kết quả đo, không kết luận đạt/chưa đạt từng KPI.

### 7.1. Đánh giá các mặt và mức hữu ích (thang 1–5)

| Mục | Số người chấm | Trung bình | Số người chọn 3 / 4 / 5 |
|---|---|---|---|
| Giao diện | 15 | 3,73 | 5 / 9 / 1 |
| Tốc độ tải trang, độ ổn định | 15 | 3,73 | 7 / 5 / 3 |
| Hiển thị trên điện thoại | 15 | 3,80 | 6 / 6 / 3 |
| Tên menu, nội dung dễ hiểu | 15 | 4,00 | 4 / 7 / 4 |
| Thông báo nhắc deadline, lịch thi | 15 | 3,87 | 5 / 7 / 3 |
| Hữu ích: Dashboard | 15 | 3,87 | 5 / 7 / 3 |
| Hữu ích: Môn học | 15 | 3,73 | 5 / 9 / 1 |
| Hữu ích: Nộp bài trực tiếp | 15 | 4,20 | 4 / 4 / 7 |
| Hữu ích: Deadline | 15 | 4,07 | 4 / 6 / 5 |
| Hữu ích: Lịch học, lịch thi, lịch tháng | 15 | 4,13 | 3 / 7 / 5 |
| Hữu ích: Trắc nghiệm | 15 | 4,00 | 3 / 9 / 3 |
| Hữu ích: Chuông thông báo | 15 | 4,13 | 5 / 3 / 7 |
| Hữu ích: Cài lên màn hình | 13 (2 "Không thử") | 3,92 | 4 / 6 / 3 |
| Mức phù hợp nếu lớp, trường dùng thật | 15 | 3,73 | 7 / 5 / 3 |

Không ai chấm 1 hoặc 2 ở các câu trên.

Các câu khác về dùng thật:

- **So với công cụ đang dùng:** 11/15 chọn "dùng song song", 4/15 chọn "thay thế hoàn toàn".
- **Giới thiệu cho bạn bè:** 13/15 "có thể", 2/15 "chắc chắn có".

### 7.2. SUS theo từng câu (trung bình 1–5)

| Câu | Nội dung | TB |
|---|---|---|
| C1 | Muốn dùng thường xuyên | 3,93 |
| C2 | Phức tạp không cần thiết | 2,53 |
| C3 | Dễ dùng | 4,13 |
| C4 | Cần người kỹ thuật hỗ trợ | 3,47 |
| C5 | Chức năng gắn kết tốt | 4,13 |
| C6 | Nhiều chỗ không nhất quán | 2,33 |
| C7 | Mọi người học dùng rất nhanh | 4,00 |
| C8 | Rườm rà | 2,53 |
| C9 | Tự tin khi dùng | 4,27 |
| C10 | Cần học nhiều thứ trước khi dùng | 3,87 |

C4 và C10 là câu ý phủ định, càng thấp càng tốt. Điểm trung bình của hai câu này khá cao (3,47 và 3,87), trong khi C3 "dễ dùng" và C9 "tự tin" cũng cao. Điều này kéo điểm SUS xuống. Có thể người trả lời hiểu nhầm câu phủ định, hoặc tỉ lệ cần hỗ trợ cao ở N5–N9 (mục 6) phản ánh vào hai câu này; dữ liệu hiện có không phân biệt được hai khả năng.

## 8. Phản hồi (K3)

Trích nguyên văn ngắn, mã KSxx theo thứ tự gửi phiếu. Toàn bộ câu trả lời mở: [minh chứng](ket-qua-khao-sat-thu-nghiem-17-12.md) mục 3.

### 8.1. Khó khăn, thao tác gây nhầm lẫn

| Nhóm ý | Người nêu | Số người | Trích |
|---|---|---|---|
| Chuông thông báo: khó thấy, khó phân biệt thông báo deadline với lịch thi | KS01, KS06, KS08, KS11, KS13, KS14 | 6 | "không biết biểu tượng đó bấm vào được"; "Biểu tượng chuông nhỏ"; "nhiều thông báo trộn lẫn khó phân biệt" |
| Cài lên màn hình điện thoại: không biết nút ở đâu | KS03, KS05, KS07, KS09, KS15 | 5 | "phải mò mới ra"; "nó nằm trong menu ba chấm"; "cần người chỉ mới làm được" |
| Trắc nghiệm: không thấy chỗ nộp bài, xem điểm | KS04, KS10, KS12 | 3 | "nút nằm cuối trang nên phải lướt xuống"; "không chắc đã nộp chưa nên bấm lại vài lần" |
| Không có chỗ khó | KS02 | 1 | "không có chỗ nào khó cả" |

### 8.2. Hữu ích nhất

| Nhóm ý | Người nêu | Số người |
|---|---|---|
| Deadline, Dashboard: thấy ngay việc sắp đến hạn | KS03, KS04, KS06, KS09, KS10, KS12 | 6 |
| Chuông nhắc deadline | KS02, KS11, KS13, KS14 | 4 |
| Nộp bài trực tiếp | KS01, KS07 | 2 |
| Lịch thi ở một chỗ | KS05, KS11 | 2 |
| Tài liệu, thông báo của môn học | KS08, KS15 | 2 |

### 8.3. Lý do muốn hoặc chưa chắc dùng tiếp

| Nhóm ý | Người nêu | Số người |
|---|---|---|
| Có: nhắc lịch thi tiện | KS05, KS09, KS10, KS11 | 4 |
| Có: gom mọi thứ một chỗ | KS03, KS14 | 2 |
| Có: tiện theo dõi deadline | KS12, KS13 | 2 |
| Có: không nêu lý do | KS01, KS04, KS07 | 3 |
| Chưa chắc: chưa rõ giáo viên có cập nhật đều không | KS02, KS08, KS15 | 3 |
| Chưa chắc: cần thêm thời gian dùng thử | KS06 | 1 |

### 8.4. Đề xuất

| Loại | Nhóm ý | Người nêu | Số người |
|---|---|---|---|
| Thêm | Nhắc deadline qua email hoặc Zalo | KS01, KS09, KS10 | 3 |
| Thêm | Nền tối; lọc theo môn; ghi chú cá nhân theo môn | KS02; KS03; KS14 | 1 mỗi ý |
| Thêm | Không cần thêm | 9 người còn lại | 9 |
| Sửa | Tải trang nhanh hơn | KS01, KS02, KS12 | 3 |
| Sửa | Chữ to, rõ hơn (nhất là trên điện thoại) | KS03, KS09 | 2 |
| Sửa | Hướng dẫn nhanh cho người mới | KS04, KS13 | 2 |
| Sửa | Nút cài lên màn hình dễ thấy hơn; nút nộp bài nổi bật hơn; chỗ xem điểm trắc nghiệm nổi bật hơn; màu tươi hơn | KS05; KS07; KS10; KS11 | 1 mỗi ý |
| Gộp | Gộp Lịch học với Lịch thi thành một trang | KS01, KS03, KS13 | 3 |
| Xóa | Không có chức năng nào cần xóa | 12 người còn lại | 12 |

Ý kiến khác: mong phát triển thêm chức năng (KS01, KS04, KS12, KS14); có bản ứng dụng điện thoại (KS03); thông báo nhắc lịch thi rõ hơn (KS07); mong trường áp dụng (KS08).

## 9. Các lỗi và vấn đề phát hiện

### 9.1. Lỗi website do người tham gia báo (B6), chưa tái hiện

| # | Lỗi được báo | Người báo | Số người | Trạng thái |
|---|---|---|---|---|
| L1 | Trang lịch thi tải chậm, đơ vài giây rồi mới hiện | KS03, KS05, KS12 | 3 | **Chưa tái hiện, chưa xác định nguyên nhân**. Cần đo thời gian tải trang Lịch học & Lịch thi bằng tài khoản dùng chung |
| L2 | Chuông không hiện thông báo mới ngay, phải tải lại trang | KS06, KS08, KS13, KS15 | 4 | **Chưa tái hiện**. Cần kiểm tra chuông có tự cập nhật khi dữ liệu thay đổi không, hay chỉ cập nhật khi tải lại |

8 người ghi không gặp lỗi. Không ai báo lỗi làm hỏng thao tác (mã 4 = 0).

### 9.2. Sai sót và vấn đề dữ liệu

| # | Vấn đề | Ảnh hưởng | Ghi chú (nếu thử lại) |
|---|---|---|---|
| 1 | Trạng thái nhiệm vụ do người tham gia tự khai | K4, B1 chưa được người quan sát xác nhận | Người điều phối ghi trạng thái trên phiếu ghi nhận |
| 2 | 5 người "tự làm, không có người quan sát" khai 19/45 lượt "có người hỗ trợ" | Chưa rõ ai hỗ trợ (bạn bè, người điều phối qua tin nhắn…); số "có hỗ trợ" của nhóm này kém tin cậy | Ghi rõ hình thức hỗ trợ; tách nhóm tự làm khi báo cáo |
| 3 | **Sai sót của nhóm:** N9 (cài lên điện thoại) có 13 người khai đã làm, trong đó 7 người dùng máy tính; một số người chỉ thử trên máy tính, không chuyển sang điện thoại (Nguyễn Thanh Tùng xác nhận ngày 18/12/2026) | Kết quả N9 (10/13 lượt cần hỗ trợ; 5 người chọn là nhiệm vụ khó nhất) phản ánh cả việc thử sai thiết bị, không chỉ độ khó của chức năng; không dùng N9 để kết luận về chức năng cài lên màn hình | Ghi nhận |
| 4 | Mã 5 gộp "không được giao" và "bỏ qua" | Không tách được nhiệm vụ bị bỏ qua | Tách lựa chọn ([kịch bản](thu-nghiem-nguoi-dung.md#kich-ban-thu-nghiem-tuan-11) mục 3.3) |
| 5 | Nhiều câu trả lời mở trùng nguyên văn giữa các phiếu (vd "Có nhắc lịch thi rất tiện" 4 phiếu, "Chưa rõ giáo viên có cập nhật đều không" 3 phiếu) | Có thể do người tham gia trao đổi với nhau, hoặc chép câu của nhau; giảm độ độc lập của phản hồi | Ghi nhận; đợt sau cho điền phiếu riêng từng người |
| 6 | Trước buổi thử không ghi phiên bản web, môn và đáp án dùng cho nhiệm vụ, thời gian tối đa trước khi trợ giúp | Phiên bản đã xác định lại được (mục 2); các mục còn lại không khôi phục được | Ghi nhận |

### 9.3. Giới hạn phạm vi, không phải lỗi phát sinh

Nhóm ghi nhận các mục sau là giới hạn của một sản phẩm nhỏ (đồ án tốt nghiệp hệ không chính quy, 3 sinh viên), không phát sinh lỗi, và **không làm thêm** vì không đủ thời gian (Nguyễn Thanh Tùng xác nhận ngày 18/12/2026):

- **Người tham gia:** tham gia ẩn danh, không thu thông tin nhận dạng, không ghi địa điểm; không xác định được năm học của 4 người chọn "Khác", người trùng với khảo sát tuần 10; 9/15 người đã dùng StudyTask trước buổi thử.
- **Thời gian:** không có giờ bắt đầu, giờ kết thúc từng người (phiếu không có ô mã người tham gia để ghép); không bấm giờ từng nhiệm vụ. Vì vậy K2 chỉ có khung giờ hai đợt; K5, K6, B2 không đo.
- **Nộp đúng hạn (K7):** dữ liệu có trên web nhưng không trích vào biên bản.

## 10. Kết luận và hạn chế

### Kết luận (theo số liệu, cỡ mẫu 15)

- **Đã có lần thử mới** ngày 17/12/2026, 15 người tham gia, có số người, thời gian (giờ gửi phiếu) và phản hồi.
- **Theo tự khai**, cả 133 lượt được giao đều hoàn thành, không lượt nào không làm được. Nhưng chỉ 67,7% lượt hoàn thành không cần hỗ trợ, và chỉ 24,1% lượt tự làm được ngay.
- Các nhiệm vụ **khó nhất** là cài lên màn hình (N9), tra lịch thi (N6), tra deadline (N5) và chuông thông báo (N8). Không ai tự làm ngay được các nhiệm vụ này, và tỉ lệ cần hỗ trợ từ 46,7% đến 76,9%. Phản hồi mở khớp với điều này: 6 người nêu khó ở chuông, 5 người ở cài lên màn hình, 3 người ở trắc nghiệm. Riêng N9 có sai sót của nhóm khi thử (mục 9.2), nên tỉ lệ cần hỗ trợ của N9 không phản ánh riêng độ khó của chức năng.
- **Đăng nhập, Môn học, nộp bài, Dashboard** (N1–N4) dễ nhất: 86,7–93,3% lượt không cần hỗ trợ.
- **Điểm SUS trung bình 64,3/100.** Mức phù hợp nếu dùng thật 3,73/5. 73,3% muốn dùng tiếp, 0 người không muốn. Đa số (11/15) muốn dùng song song với công cụ hiện có (Zalo, LMS), không thay thế.
- Chức năng được chấm hữu ích cao nhất là nộp bài trực tiếp (4,20), lịch học/lịch thi và chuông thông báo (cùng 4,13). Như vậy chuông được đánh giá hữu ích nhưng khó dùng.

### Hạn chế

- **Cỡ mẫu nhỏ (15 người)**, không chọn ngẫu nhiên, nhiều người quen web (9/15 đã dùng trước). Kết quả **không đại diện cho toàn bộ sinh viên**, chỉ là minh chứng bước đầu cho [Bảng 2] mục 3.
- **K4, B1 là tự khai**, chưa được người quan sát xác nhận; 5 phiếu tự làm không có người quan sát.
- **K5, K6, K7, B2 không đo; K2 chỉ có ngày và khung giờ hai đợt.** Biên bản không ước lượng các chỉ số này từ giờ gửi phiếu. Đây là giới hạn phạm vi nhóm chấp nhận (mục 9.3).
- Minh chứng trong repo chỉ gồm phiếu Google Form; không có phiếu quan sát, giờ bắt đầu hay ảnh chụp buổi thử. Môn dùng cho N3, N6 và thời gian tối đa trước khi trợ giúp không ghi lại (mục 4).
- **N9 không dùng để kết luận:** một số người chỉ thử trên máy tính, không chuyển sang điện thoại (mục 9.2, sai sót của nhóm).
- Chưa thử với một lớp học phần thật trong một học kỳ. Mỗi người dùng một tài khoản sinh viên giả lập riêng, không phải tài khoản thật.
- Hai lỗi được báo (mục 9.1) chưa tái hiện, nên chưa khẳng định là lỗi của website.
- Các vấn đề dữ liệu ở mục 9.2 (câu trả lời trùng nguyên văn, mâu thuẫn hình thức, thiết bị) làm giảm độ tin cậy của phản hồi.

### Phạm vi dừng lại

Nhóm dừng Việc 10 ở mức hiện tại: không tổ chức đợt thử bổ sung, không đo thêm K5, K6, K7, B2 (mục 9.3). Các mục dưới đây chỉ ghi nhận để tham khảo, không thuộc việc này:

- Hai lỗi người dùng báo L1, L2 (mục 9.1) chưa tái hiện.
- Các điểm khó dùng: chuông (phân loại thông báo), nút cài lên màn hình, nút nộp và xem điểm trắc nghiệm.
- Nếu sau này thử lại: dùng phiếu ghi nhận có bấm giờ và thêm ô mã người tham gia vào Google Form ([kịch bản](thu-nghiem-nguoi-dung.md#kich-ban-thu-nghiem-tuan-11) mục 3, 4).

[Bảng 2]: ../phan-tich/01-nhan-xet-gvhd-gvpb.md
[D3]: ../phan-tich/03-giu-bo-sua-them.md
