# Hướng dẫn thử nghiệm StudyTask với nhóm sinh viên ([D3] mục 18)

Việc 8 kế hoạch tuần 10. Người tổ chức: Nguyễn Thanh Tùng (24TX810027). Kết quả ghi vào [biên bản thử nghiệm](bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md).

Tài liệu gồm hai phần:
- **Phần A** dành cho người điều phối (thành viên nhóm): chuẩn bị, chạy từng phiên, dọn dữ liệu.
- **Phần B** dành cho người tham gia: các nhiệm vụ cần làm, gửi kèm **Phiếu khảo sát** (Phần C).

Căn cứ: [Bảng 2] mục 3 ("Tính khả thi áp dụng trong thực tế còn hạn chế"); [D3] mục 18; báo cáo tuần 8 (xin ý kiến 2: thử bản thu nhỏ với một nhóm sinh viên, đo tỉ lệ hoàn thành thao tác, thời gian, ghi phản hồi) và báo cáo tuần 9 Phần 3 (thầy chấp nhận làm minh chứng bước đầu, yêu cầu ghi rõ **số người, thời gian, phản hồi**).

---

## Phần A. Dành cho người điều phối

### A1. Tài khoản dùng chung và hệ quả

Mọi người tham gia dùng **một tài khoản sinh viên có sẵn: `sv2610019`** (tài khoản thuộc dữ liệu giả lập, lớp CNTT26-10; đã dùng ở các ca T1–T7, xem [rà soát mục 15, 16](ra-soat-d3-muc-15-16-tuan-8.md)). Không tạo tài khoản mới, không dùng tài khoản thật của người tham gia. Mật khẩu do người điều phối đưa trực tiếp cho người tham gia, **không ghi vào repo, biên bản hay phiếu khảo sát**.

Hệ quả khi dùng chung một tài khoản (đã đối chiếu mã `server/studytask_api.py` trên `master` `c678eb2`):

| Phần | Hệ quả | Cách làm |
|---|---|---|
| Phiên thử | Hai người dùng cùng lúc sẽ thấy và ghi đè thao tác của nhau | Mỗi lần **một người**; người sau bắt đầu khi người trước đã dọn xong (A4) |
| Nộp bài (N4) | Bài nộp ghi vào tài khoản `sv2610019`; giáo viên môn đó thấy bài nộp | Sau mỗi người, bấm **"Hủy nộp"**: máy chủ xóa bài nộp, tệp và sự kiện trong `activities` (hàm `cancel_submission`, tuyến `DELETE /api/homework/<id>/submission`). Người sau làm lại được |
| Trắc nghiệm (N7) | Máy chủ chỉ cho **mỗi tài khoản nộp một đề một lần** (khóa `quizResults/<đề>_<uid>`; lần hai báo "Bạn đã nộp bài này rồi."). Kết quả vào Bảng điểm của `sv2610019`; sinh viên không tự xóa được | **Chỉ làm N7 khi có một đề riêng cho mỗi người tham gia** (giáo viên môn tạo trước, không gắn với lịch thi trực tuyến). **Đề đã mở và điểm đã nộp không xóa được, kể cả bằng tài khoản Admin**; mỗi đề còn mặc định thành một cột điểm cho mọi sinh viên học môn đó. Vì vậy nên bỏ N7, trừ khi nhóm chấp nhận để lại các đề này. Không có đề riêng thì bỏ N7, ghi vào biên bản |
| Chuông thông báo (N8) | Trạng thái "đã xem" lưu trên trình duyệt (`st_notif_seen`), không lưu trên máy chủ | Không dùng số trên chuông để chấm; chỉ hỏi người tham gia chỉ ra một thông báo cụ thể |
| Đăng nhập (N1) | Máy chủ khóa tạm 5 phút khi một địa chỉ IP nhập sai 10 lần trong 5 phút (`too_many_attempts`) | Nếu nhiều người ngồi chung một mạng, nhắc gõ cẩn thận; bị khóa thì chờ 5 phút, ghi vào "Vấn đề phát sinh" |
| Hồ sơ, Xét tốt nghiệp, Học phí… | Người tham gia có thể sửa số điện thoại, nộp phiếu xét tốt nghiệp… trên tài khoản dùng chung | Dặn không làm việc ngoài danh sách nhiệm vụ; người điều phối theo dõi |
| Sau buổi thử | Nhiều người đã biết mật khẩu | Nhờ Admin đặt lại mật khẩu `sv2610019` (A5) |

### A2. Chuẩn bị trước buổi thử

1. Xác nhận với Trương Thanh Vui: máy chủ đang chạy commit nào (lấy từ biên bản triển khai gần nhất hoặc hỏi trực tiếp). Ghi vào biên bản mục 1 ("Phiên bản ứng dụng").
2. Đăng nhập `sv2610019`, chọn và **ghi vào biên bản mục 4** (bảng "Dữ liệu dùng cho nhiệm vụ"):
   - một bài tập **còn hạn, có bật nộp bài**, nhận tệp PDF (cho N4); dùng bài "[Thử nghiệm] Bài nộp thử tuần 10" của Giải tích 1, hạn 19/12/2026 ([kết quả mô phỏng](thu-nghiem-nguoi-dung.md#mo-phong-nhiem-vu-thu-nghiem-tuan-10) mục 6); thử sau ngày đó thì nhờ giáo viên dời hạn;
   - một môn có tài liệu **và thông báo của giáo viên** (cho N3): dùng Giải tích 1;
   - đáp án đúng cho N2 (số việc sắp đến hạn hiện trên Dashboard ngày thử), N5 (deadline gần nhất: tên, hạn), N6 (môn, ngày, giờ, phòng thi), N8 (một thông báo cụ thể trong chuông). Đáp án có thể đổi theo ngày, nên ghi lại **đúng ngày thử**;
   - nếu làm N7: tên đề riêng của từng người.
3. Chuẩn bị một tệp PDF nhỏ không chứa thông tin cá nhân, đặt tên `thu-nghiem-NTxx.pdf` (`xx` là mã người tham gia). Gửi kèm cho người tham gia hoặc để sẵn trên máy dùng thử.
4. In hoặc mở sẵn **phiếu quan sát** (biên bản mục 6, bảng 6.2) và **phiếu khảo sát** (Phần C; có thể chép sang Google Form).
5. Chuẩn bị đồng hồ bấm giờ (điện thoại).

### A3. Chạy một phiên (cho từng người tham gia)

1. Cấp mã người tham gia NT01, NT02… theo thứ tự. **Không ghi họ tên, MSSV, số điện thoại, email** vào biên bản, phiếu quan sát hay phiếu khảo sát.
2. Đọc cho người tham gia đoạn "Trước khi bắt đầu" ở Phần B; hỏi họ có đồng ý tham gia và cho dùng câu trả lời ẩn danh trong báo cáo môn học không. Không đồng ý thì không thử, không ghi.
3. Ghi giờ bắt đầu phiên, thiết bị (điện thoại/máy tính), trình duyệt.
4. Giao lần lượt N1 → N9 (Phần B). Mỗi nhiệm vụ:
   - đọc nhiệm vụ, bấm giờ khi người tham gia bắt đầu thao tác, dừng khi họ báo xong hoặc bỏ cuộc;
   - **không chỉ cách làm**. Chỉ trợ giúp khi người tham gia hỏi hoặc bị kẹt quá **[thời gian tối đa mỗi nhiệm vụ do nhóm chốt trước, ghi vào biên bản mục 5]**; có trợ giúp thì đánh dấu cột "Trợ giúp";
   - ghi kết quả vào bảng 6.2: Hoàn thành (C/K), Thời gian (giây), Số thao tác sai, Trợ giúp (C/K), Ghi chú (người tham gia nói gì, kẹt ở đâu, lỗi hệ thống nếu có).
   - Thao tác sai: bấm vào trang hoặc nút không dẫn tới kết quả, phải quay lại. Ghi cách đếm thống nhất cho mọi phiên.
5. Sau nhiệm vụ cuối, để người tham gia tự điền **Phiếu khảo sát** (Phần C). Người điều phối không gợi ý câu trả lời.
6. Ghi giờ kết thúc phiên.

Phiên thử qua gọi video có chia sẻ màn hình cũng làm theo các bước trên. Nếu người tham gia tự làm không có người quan sát, thời gian do họ tự ghi: đánh dấu phiên đó ở cột "Hình thức" và ghi vào phần hạn chế.

### A4. Dọn dữ liệu sau mỗi phiên

1. Môn học → bài tập dùng cho N4 → **"Hủy nộp"**; tải lại trang, kiểm tra bài về "chưa nộp".
2. Nếu người tham gia đã sửa gì ngoài danh sách (hồ sơ, phiếu…), ghi lại và khôi phục ngay.
3. Đăng xuất (menu tài khoản → "Đăng xuất") trước khi đưa máy cho người sau.

### A5. Sau buổi thử

1. Kiểm tra lại bài tập ở N4 trên tài khoản `sv2610019` không còn bài nộp thử; nếu làm N7, giáo viên đóng các đề thử (không xóa được, mục A1). Đừng chuyển cột của các đề này sang "Chuyên cần", vì sẽ kéo giảm điểm tham gia của sinh viên không làm.
2. Giáo viên Giải tích 1 xóa bài "[Thử nghiệm] Bài nộp thử tuần 10" và xóa ghi chú thử nghiệm của môn (menu của thẻ môn → "Sửa môn học").
3. Nhờ Admin đặt lại mật khẩu `sv2610019`.
4. Tổng hợp số liệu vào biên bản mục 7–9 theo công thức ở mục 5 của biên bản.
5. Phiếu khảo sát giấy hoặc tệp Google Form: giữ ngoài repo; trong repo chỉ đưa số liệu tổng hợp và trích ý kiến đã ẩn danh.

---

## Phần B. Dành cho người tham gia

### Trước khi bắt đầu

- Bạn đang giúp nhóm 5 thử website **StudyTask** (https://sutdytask.io.vn): website quản lý học tập, deadline, lịch học, lịch thi cho sinh viên.
- Đây là thử **website**, không phải kiểm tra bạn. Làm sai hay không làm được cũng là thông tin có ích.
- Bạn dùng một **tài khoản thử chung** do người điều phối đưa. Thông tin trên tài khoản (tên, môn học, điểm) là **dữ liệu giả lập**, không phải của ai thật.
- Nhóm **không ghi tên, MSSV** của bạn. Bạn được gọi bằng mã (NT01, NT02…). Câu trả lời của bạn được dùng ẩn danh trong báo cáo môn học.
- Chỉ làm các nhiệm vụ dưới đây; không đổi mật khẩu, hồ sơ, không nộp phiếu hay biểu mẫu khác.
- Khi làm, bạn cứ nói to điều mình đang nghĩ ("mình đang tìm…", "chỗ này khó hiểu…"). Làm xong một nhiệm vụ thì báo "xong"; không làm được thì báo "bỏ qua".
- Bạn có thể dừng bất cứ lúc nào.

### Các nhiệm vụ

| # | Nhiệm vụ | Gợi ý nơi tìm (chỉ đọc khi được người điều phối cho phép) |
|---|---|---|
| N1 | Mở https://sutdytask.io.vn và đăng nhập bằng tài khoản được cấp | Trang đăng nhập |
| N2 | Trên trang đầu tiên sau khi đăng nhập, cho biết hiện có bao nhiêu việc sắp đến hạn | Dashboard |
| N3 | Mở môn học người điều phối nêu tên, tìm tài liệu và thông báo của giáo viên môn đó | Menu "Môn học" |
| N4 | Nộp tệp PDF được đưa cho bài tập người điều phối nêu tên. Sau khi nộp, kiểm tra bài đã được ghi nhận | Menu "Môn học" → môn → bài tập → "Nộp bài" |
| N5 | Tìm deadline gần nhất của bạn: tên và ngày hết hạn | Menu "Deadline" |
| N6 | Tìm ngày, giờ và phòng thi của môn người điều phối nêu tên | Menu "Lịch học & Lịch thi" hoặc "Lịch học theo tháng" |
| N7 | *(Chỉ khi người điều phối giao)* Làm đề trắc nghiệm được chỉ định và xem điểm | Menu "Trắc nghiệm" → "Làm bài" |
| N8 | Mở thông báo của website, chỉ ra một thông báo về deadline hoặc lịch thi | Biểu tượng chuông ở thanh trên cùng |
| N9 | *(Tùy chọn, trên điện thoại)* Cài StudyTask lên màn hình chính | Android (Chrome/Edge): menu tài khoản → "Tùy chỉnh giao diện" → "Cài StudyTask lên màn hình". iPhone (Safari): nút Chia sẻ → "Thêm vào MH chính" |

Làm xong, bạn điền **Phiếu khảo sát** ở Phần C.

---

## Phần C. Phiếu khảo sát sau khi thử

Mã người tham gia: NT____   Thiết bị: ☐ Điện thoại ☐ Máy tính   Ngày: ___/___/2026

### C1. Thông tin chung (không bắt buộc)

1. Bạn là sinh viên năm: ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ Khác
2. Trước buổi thử, bạn đã từng dùng StudyTask chưa? ☐ Chưa ☐ Rồi
3. Bạn đang dùng công cụ nào để theo dõi deadline, lịch học? (vd: LMS của trường, Google Calendar, ghi tay, không dùng) ____________

### C2. Mức dễ dùng (thang SUS)

Khoanh một số: 1 = Hoàn toàn không đồng ý … 5 = Hoàn toàn đồng ý.

| # | Câu | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 | Tôi nghĩ tôi muốn dùng website này thường xuyên | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2 | Tôi thấy website phức tạp không cần thiết | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3 | Tôi thấy website dễ dùng | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4 | Tôi nghĩ tôi cần người kỹ thuật hỗ trợ mới dùng được website này | ☐ | ☐ | ☐ | ☐ | ☐ |
| 5 | Tôi thấy các chức năng của website gắn kết tốt với nhau | ☐ | ☐ | ☐ | ☐ | ☐ |
| 6 | Tôi thấy website có quá nhiều chỗ không nhất quán | ☐ | ☐ | ☐ | ☐ | ☐ |
| 7 | Tôi nghĩ phần lớn mọi người sẽ học cách dùng website này rất nhanh | ☐ | ☐ | ☐ | ☐ | ☐ |
| 8 | Tôi thấy website rất rườm rà khi dùng | ☐ | ☐ | ☐ | ☐ | ☐ |
| 9 | Tôi cảm thấy tự tin khi dùng website | ☐ | ☐ | ☐ | ☐ | ☐ |
| 10 | Tôi cần học nhiều thứ trước khi dùng được website này | ☐ | ☐ | ☐ | ☐ | ☐ |

### C3. Mức hữu ích của từng chức năng

1 = Không hữu ích … 5 = Rất hữu ích. Chức năng bạn không thử thì đánh "Không thử".

| Chức năng | 1 | 2 | 3 | 4 | 5 | Không thử |
|---|---|---|---|---|---|---|
| Dashboard (tổng quan việc cần làm) | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Môn học (tài liệu, thông báo của giáo viên) | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Nộp bài tập trực tiếp | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Deadline | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Lịch học, lịch thi, lịch theo tháng | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Trắc nghiệm | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Chuông thông báo | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Cài lên màn hình điện thoại | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |

### C4. Câu hỏi mở

1. Nếu lớp bạn dùng StudyTask, bạn có muốn dùng tiếp không? ☐ Có ☐ Không ☐ Chưa chắc. Vì sao? ____________
2. Điều gì bạn thấy **khó hiểu hoặc khó làm nhất** khi thử? ____________
3. Điều gì bạn thấy **hữu ích nhất**? ____________
4. Bạn muốn website thêm hoặc sửa gì? ____________

*Câu C2 dịch từ thang System Usability Scale (SUS, John Brooke, 1986). Cách tính điểm ghi ở biên bản mục 5.*

[Bảng 2]: ../phan-tich/01-nhan-xet-gvhd-gvpb.md
[D3]: ../phan-tich/03-giu-bo-sua-them.md
