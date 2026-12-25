# Biên bản thử nghiệm StudyTask với nhóm sinh viên và đo KPI ([D3] mục 18)

> **Tình trạng (10/12/2026):** đã có đủ số người, thời gian và phản hồi theo yêu cầu của GVHD, từ khảo sát ngày 26/11/2026 (mục 6.4) với 12 lượt trả lời, gồm 11 người tự khai là sinh viên. Thành viên nhóm cũng chạy thử trên web thật, có ảnh (mục 6.6). KPI thao tác K4–K7 **chưa đo**; nhóm sẽ làm thêm phiếu khảo sát vận hành để đối chiếu (mục 12.2). Kết luận ở mục 12.
>
> Các bảng 6.1–6.3, 7.1, 7.2 chỉ dùng khi tổ chức buổi thử có quan sát, **không bắt buộc trong tuần 10**.

Việc 8 kế hoạch tuần 10. Người thực hiện: Nguyễn Thanh Tùng (24TX810027). Người review: ____________

Cách tổ chức từng phiên, nhiệm vụ cho người tham gia và phiếu khảo sát: [hướng dẫn thử nghiệm](huong-dan-thu-nghiem-nhom-sinh-vien.md).

## 1. Thông tin chung

| Mục | Nội dung |
|---|---|
| Tên đề tài | StudyTask – Website quản lý deadline học tập cho sinh viên (tiểu luận nhóm 5, GVHD: TS. Huỳnh Xuân Phụng) |
| Mục đích | Thử bản thu nhỏ với một nhóm sinh viên để có số liệu thực tế bước đầu về tính khả thi ([Bảng 2] mục 3, [D3] mục 18). GVHD chấp nhận làm minh chứng bước đầu, yêu cầu ghi rõ số người tham gia, thời gian và phản hồi (báo cáo tuần 9, Phần 3) |

Phần đã làm là khảo sát người dùng; cột cuối chỉ dùng nếu nhóm tổ chức thêm:

| Mục | Khảo sát người dùng (đã làm) | Buổi thử có quan sát (tùy chọn, chưa làm) |
|---|---|---|
| Thời gian | 26/11/2026, phiếu gửi từ 14:57 đến 15:19; không ghi lại giờ bắt đầu dùng thử | Chưa có lịch: tuần 10 nhóm chưa mời được người trực tiếp |
| Số người | 12 lượt trả lời: 11 người tự khai là sinh viên, 1 người tự khai là giảng viên | – |
| Đối tượng | Nhóm bạn của Nguyễn Thanh Tùng, không thuộc lớp học phần nào | Sinh viên đại học, không thuộc nhóm 5 |
| Hình thức | Tự dùng web rồi điền Google Form, không có người quan sát | Trực tiếp hoặc gọi video có chia sẻ màn hình |
| Người tổ chức | Nguyễn Thanh Tùng | – |
| Phiên bản web | 58/60 tệp giao diện trong ngày 26/11 trùng `d45f229`; không ghi phiên bản đúng giờ khảo sát | `6c28080` ngày 10/12/2026; kiểm tra lại trước buổi thử |
| Tài khoản | `sv2601001` (sinh viên), `gvllct01` (giáo viên) | Một tài khoản dùng chung `sv2610019` (dữ liệu giả lập, lớp CNTT26-10) |
| Thiết bị | Không có dữ liệu | Ghi ở bảng 6.1 |

Không dùng tài khoản thật của người tham gia, không ghi mật khẩu trong tài liệu.

## 2. Chức năng đưa vào thử

Chỉ chọn các chức năng sinh viên đang dùng được trên web thật; không bắt buộc đủ mọi chức năng ([D3] mục 19 liệt kê nghiệp vụ lõi).

| # | Nhiệm vụ | Chức năng (trang) | Có thử? |
|---|---|---|---|
| N1 | Đăng nhập | Đăng nhập | ☐ Có ☐ Không |
| N2 | Đọc số việc sắp đến hạn | Dashboard | ☐ Có ☐ Không |
| N3 | Tìm tài liệu, thông báo của giáo viên trong một môn | Môn học | ☐ Có ☐ Không |
| N4 | Nộp tệp PDF cho một bài tập | Môn học › Bài tập (nộp tệp trực tiếp, [D3] mục 15) | ☐ Có ☐ Không |
| N5 | Tra deadline gần nhất | Deadline | ☐ Có ☐ Không |
| N6 | Tra ngày, giờ, phòng thi một môn | Lịch học & Lịch thi; Lịch theo tháng ([D3] mục 16) | ☐ Có ☐ Không |
| N7 | Làm một đề trắc nghiệm, xem điểm | Trắc nghiệm ([D3] mục 6) | ☐ Có ☐ Không. Nhóm xác định sau (10/12/2026) |
| N8 | Chỉ ra một thông báo deadline / lịch thi | Chuông thông báo | ☐ Có ☐ Không |
| N9 | Cài lên màn hình điện thoại | PWA ([D3] mục 17) | ☐ Có ☐ Không. Nhóm xác định sau (10/12/2026) |

N7 chỉ làm khi mỗi người tham gia có một đề riêng: máy chủ chỉ cho một tài khoản nộp một đề một lần, và đề đã mở thì không xóa được ([hướng dẫn](huong-dan-thu-nghiem-nhom-sinh-vien.md) mục A1).

## 3. Các bước thử nghiệm

1. Chuẩn bị (hướng dẫn mục A2): xác nhận phiên bản trên máy chủ; chọn bài tập còn hạn cho N4; ghi đáp án đúng của N2, N5, N6, N8 trong ngày thử (mục 4); chuẩn bị tệp PDF thử, phiếu quan sát, phiếu khảo sát.
2. Với từng người tham gia (hướng dẫn mục A3): cấp mã NTxx; hỏi đồng ý tham gia; giao lần lượt các nhiệm vụ, bấm giờ, ghi phiếu quan sát (bảng 6.2); người tham gia điền phiếu khảo sát (hướng dẫn Phần C).
3. Dọn dữ liệu sau mỗi phiên (hướng dẫn mục A4): "Hủy nộp" bài ở N4, đăng xuất.
4. Sau buổi thử (hướng dẫn mục A5): kiểm tra không còn bài nộp thử; xử lý kết quả trắc nghiệm thử nếu có làm N7; đặt lại mật khẩu `sv2610019`; tổng hợp số liệu theo công thức ở mục 5.

## 4. Dữ liệu dùng cho nhiệm vụ (điền trước buổi thử)

| Nhiệm vụ | Dữ liệu đã chọn | Đáp án đúng ngày thử |
|---|---|---|
| N2 | – | Số việc sắp đến hạn trên Dashboard: ____ |
| N3 | Môn: Giải tích 1 | Tài liệu: 5 mục, vd "Giáo trình Giải tích 1"; thông báo: "[Thử nghiệm StudyTask] Bài nộp thử tuần 10 mở đến hết ngày 19/12/2026…" |
| N4 | Môn: Giải tích 1; bài tập: "[Thử nghiệm] Bài nộp thử tuần 10" (hạn 19/12/2026, nhận PDF và Word) | Sau khi nộp hiện "Đã nộp ngày …" và tên tệp |
| N5 | – | Deadline gần nhất: ____________, hạn ___/___/2026 |
| N6 | Môn: ____________ | Thi ngày ___/___/2026, ___:___, phòng ____ |
| N7 | Đề riêng cho NT01: ____; NT02: ____; … | Xem được điểm sau khi nộp |
| N8 | – | Thông báo: ____________ |
| N9 | – | Biểu tượng StudyTask xuất hiện trên màn hình chính |

Thời gian tối đa cho mỗi nhiệm vụ trước khi người điều phối trợ giúp: ____ giây (nhóm chốt trước buổi thử, dùng chung cho mọi phiên).

## 5. KPI và công thức

### 5.1. KPI đã quy định trong tài liệu

| Mã | KPI | Nơi quy định | Công thức | Nguồn dữ liệu |
|---|---|---|---|---|
| K1 | Số người tham gia | GVHD (báo cáo tuần 9, Phần 3) | Số người hoàn thành phiên; ghi riêng số người bỏ dở | Bảng 6.1 |
| K2 | Thời gian thử nghiệm | GVHD (báo cáo tuần 9, Phần 3) | Ngày, giờ bắt đầu và kết thúc buổi thử; thời lượng mỗi phiên = giờ kết thúc − giờ bắt đầu | Bảng 6.1 |
| K3 | Phản hồi của người tham gia | GVHD (báo cáo tuần 9, Phần 3) | Gom các ý trả lời câu hỏi mở (C4) thành nhóm ý; đếm số người nêu mỗi nhóm ý | Phiếu khảo sát C4 |
| K4 | Tỉ lệ hoàn thành thao tác | Báo cáo tuần 8, xin ý kiến 2 | Theo từng nhiệm vụ: số lượt hoàn thành ÷ số lượt được giao × 100%. Chung: tổng số lượt hoàn thành ÷ tổng số lượt được giao × 100%. Lượt có trợ giúp vẫn tính là hoàn thành, nhưng tách riêng ở B1 | Bảng 6.2, đối chiếu trên tài khoản (bài nộp, điểm trắc nghiệm) |
| K5 | Thời gian thao tác | Báo cáo tuần 8, xin ý kiến 2 | Theo từng nhiệm vụ, chỉ tính lượt hoàn thành: trung vị, nhỏ nhất, lớn nhất (giây) | Bảng 6.2 |
| K6 | Thời gian tra cứu | [Bảng 5] TC1 ("thời gian tra cứu") | Như K5, riêng N5 (deadline) và N6 (lịch thi) | Bảng 6.2 |
| K7 | Tỉ lệ nộp đúng hạn | [Bảng 5] TC1 ("tỉ lệ nộp đúng hạn") | Số người nộp được bài N4 trước hạn của bài ÷ số người được giao N4 × 100% | Bảng 6.2; trạng thái bài trên tài khoản |

Hạn chế của K7: buổi thử chỉ có một lần nộp, trước hạn bài; chỉ số này gần như trùng K4 của N4, không cho biết thói quen nộp bài của sinh viên trong cả học kỳ.

### 5.2. Chỉ số đề xuất bổ sung (không có trong tài liệu trước)

| Mã | Chỉ số | Công thức | Nguồn dữ liệu |
|---|---|---|---|
| B1 | Tỉ lệ tự hoàn thành không cần trợ giúp | Số lượt hoàn thành không trợ giúp ÷ số lượt được giao × 100% (từng nhiệm vụ và chung) | Bảng 6.2 |
| B2 | Số thao tác sai trung bình | Tổng số thao tác sai ÷ số lượt được giao (từng nhiệm vụ) | Bảng 6.2 |
| B3 | Điểm SUS | Mỗi người: câu lẻ (1, 3, 5, 7, 9) lấy điểm − 1; câu chẵn (2, 4, 6, 8, 10) lấy 5 − điểm; cộng 10 câu rồi nhân 2,5 (thang 0–100). Cả nhóm: trung bình, nhỏ nhất, lớn nhất. Phiếu thiếu câu nào thì không tính SUS cho người đó | Phiếu khảo sát C2 |
| B4 | Mức hữu ích từng chức năng | Trung bình thang 1–5 và số người chọn mỗi mức; không tính "Không thử" | Phiếu khảo sát C3 |
| B5 | Tỉ lệ muốn dùng tiếp | Số người chọn "Có" ÷ K1 × 100%; ghi riêng số "Không", "Chưa chắc" | Phiếu khảo sát C4 câu 1 |
| B6 | Lỗi hệ thống phát sinh | Số lỗi do website (không phải do thao tác người dùng), có mô tả | Bảng 6.2 cột Ghi chú; mục 9 |

### 5.3. Ngưỡng đạt

Tài liệu của nhóm và nhận xét của GVHD **chưa đặt ngưỡng số** cho các KPI trên.

☑ Không đặt ngưỡng: mục 7 chỉ ghi kết quả đo, không kết luận đạt/chưa đạt từng KPI (Nguyễn Thanh Tùng chốt ngày 10/12/2026: KPI chỉ dùng để đo).
☐ Đặt ngưỡng trước buổi thử.

## 6. Dữ liệu thu thập

Bảng 6.1–6.3 dành cho buổi thử có quan sát (tùy chọn), **chưa có phiên nào**. Số liệu thật hiện có ở mục 6.4.

### 6.1. Danh sách phiên (không ghi họ tên, MSSV)

| Mã | Ngày | Bắt đầu | Kết thúc | Thời lượng (phút) | Hình thức | Thiết bị, trình duyệt | Năm học (C1) | Đã từng dùng StudyTask (C1) | Hoàn thành phiên? |
|---|---|---|---|---|---|---|---|---|---|
| NT01 | | | | | | | | | |
| NT02 | | | | | | | | | |
| NT03 | | | | | | | | | |

Thêm hoặc bớt dòng theo số người thực tế.

### 6.2. Phiếu quan sát

C/K: Có/Không. Thời gian tính bằng giây. Nhiệm vụ không giao thì để "–".

| Mã | Nhiệm vụ | Hoàn thành (C/K) | Thời gian (s) | Số thao tác sai | Trợ giúp (C/K) | Ghi chú (kẹt ở đâu, người tham gia nói gì, lỗi hệ thống) |
|---|---|---|---|---|---|---|
| NT01 | N1 | | | | | |
| NT01 | N2 | | | | | |
| NT01 | N3 | | | | | |
| NT01 | N4 | | | | | |
| NT01 | N5 | | | | | |
| NT01 | N6 | | | | | |
| NT01 | N7 | | | | | |
| NT01 | N8 | | | | | |
| NT01 | N9 | | | | | |

Chép khối 9 dòng trên cho từng người tham gia.

### 6.3. Phiếu khảo sát

| Mã | SUS C2 (10 câu, 1–5) | Điểm SUS (B3) | Hữu ích C3 (Dashboard / Môn học / Nộp bài / Deadline / Lịch / Trắc nghiệm / Thông báo / Cài lên màn hình) | Muốn dùng tiếp (C4.1) |
|---|---|---|---|---|
| NT01 | | | | |
| NT02 | | | | |
| NT03 | | | | |

Phiếu gốc (giấy hoặc Google Form) giữ ngoài repo. Nơi lưu: ____________

### 6.4. Khảo sát ngày 26/11/2026 (đã có số liệu)

Khảo sát bằng Google Form, làm trước việc 8 và không theo các nhiệm vụ N1–N9. Chi tiết: [kết quả khảo sát](thu-nghiem-nguoi-dung.md#ket-qua-khao-sat-nguoi-dung-26-11).

| Nội dung | Kết quả |
|---|---|
| Số người | 12 lượt trả lời: 11 người tự khai là sinh viên, 1 người tự khai là giảng viên |
| Đối tượng, tài khoản | Nhóm bạn của Nguyễn Thanh Tùng, không thuộc lớp học phần nào; dùng `sv2601001` và `gvllct01` |
| Thời gian | 26/11/2026, phiếu gửi từ 14:57 đến 15:19 |
| Điểm trung bình của sinh viên (thang 1–5) | Giao diện 4,36; dễ sử dụng 4,27; tốc độ và độ ổn định 4,55; mức phù hợp nếu dùng thật 3,91 |
| Dùng lâu dài hoặc giới thiệu (sinh viên) | 10 "Có thể", 1 "Chưa chắc" |
| Phản hồi chính | Hữu ích nhất là Môn học và việc học tập; không ai báo lỗi; ít góp ý cụ thể |
| Không đo được | K4–K7, B1–B3: không có người quan sát, không bấm giờ, không dùng thang SUS |

Mục 7 chỉ lấy K1–K3, B5 và B6 từ khảo sát này; khảo sát này không đo được các chỉ số còn lại.

### 6.5. Mô phỏng kỹ thuật (không phải người tham gia)

Nhóm chạy thử các nhiệm vụ để kiểm tra web trước khi mời sinh viên, ghi ở [kết quả mô phỏng](thu-nghiem-nguoi-dung.md#mo-phong-nhiem-vu-thu-nghiem-tuan-10) ngày 10/12/2026: N1–N6 và N8 đều làm được (N3, N4 đạt sau khi bổ sung dữ liệu; bài nộp thử đã hủy); N9 đạt; N7 đạt một phần (xem điểm được, không còn đề để làm); phát hiện 4 lỗi hoặc điểm khó dùng, đã sửa ở [PR144], chưa triển khai. **Không tính vào K1–K7, B1–B6.**

### 6.6. Thành viên nhóm chạy thử ngày 10/12/2026 (có ảnh)

Thành viên nhóm chạy thử trên web thật bằng máy tính, tài khoản `sv2610019`; đồng hồ trong ảnh từ 09:55 đến 10:10. Đây là minh chứng các chức năng chạy được, **không tính là người dùng tham gia** (K1).

| # | Kết quả theo ảnh | Ảnh |
|---|---|---|
| N1 | Làm được: đã vào tài khoản | [1](anh/thu-nghiem-tuan-10/01-dashboard.jpg) |
| N2 | Mở được Dashboard ("5 deadline sắp tới, 4 bài tập cần làm"); ảnh không ghi câu trả lời | [1](anh/thu-nghiem-tuan-10/01-dashboard.jpg) |
| N3 | Làm được: thấy thông báo của Giải tích 1, mở được giáo trình | [2](anh/thu-nghiem-tuan-10/02-mon-hoc-thong-bao.jpg), [3](anh/thu-nghiem-tuan-10/03-tai-lieu.jpg) |
| N4 | Làm được: nộp PDF ngày 10/12/2026, hạn 19/12/2026 | [4](anh/thu-nghiem-tuan-10/04-nop-bai.jpg) |
| N5 | **Chưa rõ:** ảnh chỉ có đầu trang Deadline với các việc đã xong, chưa thấy deadline gần nhất | [5](anh/thu-nghiem-tuan-10/05-deadline.jpg) |
| N6 | Làm được: thấy ngày, giờ thi ở Lịch học theo tháng; phòng thi không có trong ảnh | [6](anh/thu-nghiem-tuan-10/06-lich-thang.jpg) |
| N7 | Làm được: nộp đề "De test 2" của Đại số tuyến tính, đối chiếu trên web thật được 10/10 (1 câu); xem được điểm đề cũ | [7](anh/thu-nghiem-tuan-10/07-ket-qua-trac-nghiem.jpg), [8](anh/thu-nghiem-tuan-10/08-lam-trac-nghiem.jpg) |
| N8 | Làm được: mở chuông, thấy 3 thông báo | [2](anh/thu-nghiem-tuan-10/02-mon-hoc-thong-bao.jpg) |
| N9 | Không có ảnh | – |

Ảnh đã cắt thanh trình duyệt và che tên tệp có mã số.

Kiểm lại web thật lúc 10:31 cùng ngày, sau khi nhóm đóng đề "De test 2": đề không còn trong danh sách của sinh viên; các trang Dashboard, Môn học, Deadline, Lịch học & Lịch thi, Lịch học theo tháng, Trắc nghiệm, Bảng điểm đều mở được. Bài nộp thử ở N4 vẫn còn, chưa hủy.

## 7. Kết quả KPI

| Mã | KPI | Kết quả | Ngưỡng (nếu có, mục 5.3) | Đạt? (chỉ điền khi có ngưỡng) |
|---|---|---|---|---|
| K1 | Số người tham gia | Khảo sát: **12 lượt trả lời** (11 sinh viên, 1 giảng viên, theo tự khai). Buổi thử có quan sát: chưa tổ chức | Không đặt | – |
| K2 | Thời gian thử nghiệm | Khảo sát: **26/11/2026, 14:57–15:19** (giờ gửi phiếu). Thời lượng mỗi người: không có dữ liệu | Không đặt | – |
| K3 | Phản hồi | Xem mục 8 | – | – |
| K4 | Tỉ lệ hoàn thành thao tác (chung) | **Chưa đo** | Không đặt | – |
| K5 | Thời gian thao tác | **Chưa đo** | Không đặt | – |
| K6 | Thời gian tra cứu (N5, N6) | **Chưa đo** | Không đặt | – |
| K7 | Tỉ lệ nộp đúng hạn | **Chưa đo** | Không đặt | – |
| B1 | Tỉ lệ tự hoàn thành không trợ giúp (chung) | Chưa đo | Không đặt | – |
| B2 | Số thao tác sai trung bình | Chưa đo | Không đặt | – |
| B3 | Điểm SUS (trung bình; nhỏ nhất – lớn nhất) | Chưa đo: khảo sát không dùng thang SUS | Không đặt | – |
| B4 | Mức hữu ích | Chưa đo: khảo sát không hỏi mức hữu ích từng chức năng | Không đặt | – |
| B5 | Tỉ lệ muốn dùng tiếp | Khảo sát hỏi câu khác nên không tính tỉ lệ: sẵn sàng dùng lâu dài hoặc giới thiệu, 10/11 sinh viên chọn "Có thể", 1 chọn "Chưa chắc" | Không đặt | – |
| B6 | Số lỗi hệ thống | Khảo sát: 0 lỗi được báo (7 phiếu ghi không gặp lỗi, 5 phiếu bỏ trống) | Không đặt | – |

K4–K7 và B1–B2 chưa đo vì khảo sát không có người quan sát và không bấm giờ.

### 7.1. Theo từng nhiệm vụ

Chưa có số liệu; chỉ điền nếu tổ chức buổi thử có quan sát.

| Nhiệm vụ | Số lượt giao | K4 hoàn thành (%) | B1 không trợ giúp (%) | K5 thời gian: trung vị (min – max), giây | B2 thao tác sai TB |
|---|---|---|---|---|---|
| N1 | | | | | |
| N2 | | | | | |
| N3 | | | | | |
| N4 | | | | | |
| N5 | | | | | |
| N6 | | | | | |
| N7 | | | | | |
| N8 | | | | | |
| N9 | | | | | |

### 7.2. Mức hữu ích từng chức năng (B4)

Chưa có số liệu; chỉ điền nếu tổ chức buổi thử có quan sát.

| Chức năng | Số người đánh giá | Trung bình | Số người chọn 1 / 2 / 3 / 4 / 5 |
|---|---|---|---|
| Dashboard | | | |
| Môn học | | | |
| Nộp bài tập | | | |
| Deadline | | | |
| Lịch học, lịch thi, lịch tháng | | | |
| Trắc nghiệm | | | |
| Chuông thông báo | | | |
| Cài lên màn hình | | | |

## 8. Phản hồi thực tế của người tham gia

Lấy từ khảo sát ngày 26/11/2026, mã KS01–KS12 theo thứ tự gửi phiếu; trích nguyên văn. Phản hồi của buổi thử có quan sát sẽ bổ sung với mã NTxx.

| Nhóm ý | Mã người nêu | Số người | Trích ý |
|---|---|---|---|
| Khó hiểu, khó làm | – | 0 | 7 phiếu ghi không gặp lỗi ("Không", "ko", "không mắc lỗi"…), 5 phiếu bỏ trống. KS05, KS07, KS08 chấm độ dễ sử dụng 3/5 nhưng không nói lý do |
| Hữu ích: môn học, học tập | KS01, KS02, KS07, KS08 | 4 | "Học tập"; "Chức năng môn học là hữu ích nhất. StydyTask rất tốt"; "Môn học"; "Học tập" |
| Hữu ích: chức năng khác | KS03, KS04, KS06 | 3 | "Chức năng tìm kiếm"; "Trắc nghiệm"; "Xem lịch học, thống kê, thanh toán" |
| Khen chung | KS05, KS09, KS11, KS12 | 4 | "ổn"; "Rất tốt và dễ thao tác"; "tiện"; "tốt" |
| Không nêu chức năng cụ thể | KS10 (giảng viên) | 1 | "cái nào cũng vậy" |
| Đề nghị thêm, sửa | KS04, KS11 | 2 | KS04: "Tất cả đều ổn không cần sửa"; KS11: "chỉnh sửa" (không rõ ý). Không ai nêu đề nghị cụ thể |
| Lý do muốn / không muốn dùng tiếp | – | 0 | Không ai trả lời câu về điều kiện để dùng thật |

## 9. Vấn đề phát sinh

| # | Thời điểm | Vấn đề | Do website / do tổ chức / do người dùng | Xử lý |
|---|---|---|---|---|
| 1 | 26/11/2026, khảo sát | Một số câu trả lời không khớp với cách tổ chức: 10/11 sinh viên ghi biết qua giảng viên hoặc lớp học, 4 phiếu ghi dùng tài khoản của chính mình | Tổ chức | Giữ nguyên câu trả lời, chỉ để tham khảo ([khảo sát](thu-nghiem-nguoi-dung.md#ket-qua-khao-sat-nguoi-dung-26-11) mục 2) |
| 2 | 26/11/2026, khảo sát | Chỉ 2/11 sinh viên thử trang Deadline, là chức năng lõi của đề tài | Tổ chức | Đưa trang Deadline vào phiếu khảo sát vận hành |
| 3 | 10/12/2026, mô phỏng | 4 lỗi hoặc điểm khó dùng ở Dashboard, Deadline, Trắc nghiệm | Website | Đã sửa ở [PR144], chờ gộp và triển khai |
| 4 | 10/12/2026, mô phỏng | 5 đề trắc nghiệm của tài khoản thử đều hết hạn; đề mới mở thì không xóa được | Tổ chức | Bỏ N7, hoặc nhóm chấp nhận giữ lại đề thử (hướng dẫn mục A1) |
| 5 | Tuần 10 | Chưa mời được người tham gia trực tiếp | Tổ chức | Nhóm sẽ làm phiếu khảo sát vận hành (mục 12.2) |
| 6 | 10/12/2026, chạy thử | Tệp nộp có mã số trong tên, trái với hướng dẫn | Người dùng | Cần "Hủy nộp"; trong ảnh đã che |
| 7 | 10/12/2026, chạy thử | Đề "De test 2" mở ở Đại số tuyến tính không xóa được | Tổ chức | Đã đóng đề, kiểm lại trên web thật |

## 10. Đánh giá

Chỉ dựa trên khảo sát ngày 26/11/2026; bổ sung khi có phiếu khảo sát vận hành.

- **Thao tác làm được không cần trợ giúp, thao tác gây khó khăn:** chưa đánh giá được vì không có người quan sát.
- **Điểm đánh giá của 11 sinh viên (thang 1–5):** cao nhất là tốc độ và độ ổn định 4,55; thấp nhất là mức phù hợp nếu dùng thật 3,91.
- **Chức năng được nhắc là hữu ích nhất:** môn học, học tập (4/12 phiếu). Không ai nêu chức năng ít hữu ích.
- **Việc cần làm sau thử nghiệm:** gộp và triển khai [PR144]; làm phiếu khảo sát vận hành, trong đó có trang Deadline.

## 11. Hạn chế

Dòng đầu là hạn chế của khảo sát đã làm; các dòng sau chỉ áp dụng nếu tổ chức buổi thử có quan sát:

- Khảo sát ngày 26/11: người tham gia là bạn của thành viên nhóm, không chọn ngẫu nhiên, nên điểm có thể cao hơn thực tế; phiếu ẩn danh, tự nguyện; làm trước khi việc 8 được giao nên không theo các nhiệm vụ N1–N9.
- Đây là bản thu nhỏ với một nhóm sinh viên trong một buổi, không phải thử với cả một lớp học phần trong một học kỳ như hướng khắc phục ban đầu ở [Bảng 2] mục 3; số người ít nên kết quả chỉ là minh chứng bước đầu, không suy rộng cho mọi sinh viên.
- Mọi người dùng chung một tài khoản có dữ liệu giả lập (`sv2610019`), không phải dữ liệu môn học thật của chính họ; mức hữu ích người tham gia đánh giá là trên dữ liệu đó.
- K7 (tỉ lệ nộp đúng hạn) chỉ đo được một lần nộp trong buổi thử (mục 5.1).
- Phiên không có người quan sát (nếu có): thời gian do người tham gia tự ghi, kém tin cậy hơn.
- Có người điều phối ngồi cạnh và người tham gia biết mình đang được quan sát, có thể làm khác lúc dùng thật.

## 12. Kết luận

Biên bản có đủ ba thông tin GVHD yêu cầu:

- **Số người:** 12 lượt trả lời khảo sát, gồm 11 người tự khai là sinh viên và 1 người tự khai là giảng viên.
- **Thời gian:** 26/11/2026, phiếu gửi từ 14:57 đến 15:19.
- **Phản hồi:** điểm trung bình của sinh viên từ 3,91 đến 4,55 trên 5; 10/11 sinh viên "Có thể" dùng lâu dài hoặc giới thiệu; không ai báo lỗi; ít góp ý cụ thể.
- **KPI:** có K1–K3. K4–K7 (tỉ lệ hoàn thành, thời gian thao tác, thời gian tra cứu, tỉ lệ nộp đúng hạn) **chưa đo**.

Phản hồi bước đầu là tích cực, dùng được làm **minh chứng bước đầu**. Kết quả chưa đủ để kết luận chắc chắn về tính khả thi, vì nhóm người tham gia nhỏ, quen với thành viên nhóm, và chưa có số đo thao tác.

### 12.1. Việc đã làm theo phân công việc 8

| Yêu cầu (kế hoạch tuần 10) | Đã làm | Nơi ghi |
|---|---|---|
| Biên bản ghi rõ số người | 12 lượt trả lời khảo sát: 11 sinh viên, 1 giảng viên (theo tự khai) | Mục 6.4 |
| Biên bản ghi rõ thời gian | 26/11/2026, 14:57–15:19 | Mục 6.4 |
| Biên bản ghi rõ phản hồi | Điểm đánh giá và ý kiến của người tham gia | Mục 8, [khảo sát](thu-nghiem-nguoi-dung.md#ket-qua-khao-sat-nguoi-dung-26-11) |
| Đo KPI | Có K1–K3; K4–K7 chưa đo | Mục 7 |
| [D3] mục 18 dẫn link biên bản | Đã cập nhật | [D3] mục 18 |
| Làm thêm: hướng dẫn thử nghiệm | 9 nhiệm vụ và phiếu khảo sát | [Hướng dẫn](huong-dan-thu-nghiem-nhom-sinh-vien.md) |
| Làm thêm: chạy thử trên web thật | Mô phỏng kỹ thuật; thành viên nhóm chạy thử, có 8 ảnh | Mục 6.5, 6.6 |
| Làm thêm: sửa lỗi phát hiện khi chạy thử | Đã sửa, chờ gộp và triển khai | [PR144] |

### 12.2. Việc bổ sung sau

Nhóm sẽ làm thêm **một phiếu khảo sát vận hành, dự kiến khoảng 12 người tham gia**, để đối chiếu với khảo sát ngày 26/11. Phiếu này **chưa thực hiện**; kết quả và minh chứng sẽ cập nhật vào biên bản sau.

## 13. Cập nhật [D3] mục 18

| Thời điểm | Nội dung ghi vào [D3] mục 18 |
|---|---|
| Tuần 10, khi chuẩn bị | **Chưa hoàn thành**: đã soạn hướng dẫn và biên bản, chưa tổ chức thử, chưa có số liệu |
| Tuần 10, ngày 10/12/2026 | **Đạt một phần**: có số người, thời gian, phản hồi từ khảo sát thật ngày 26/11 (mục 6.4, 12); chưa có KPI thao tác |
| Sau phiếu khảo sát vận hành | Bổ sung số người, thời gian, phản hồi và so sánh với lần một |

[Bảng 2]: ../phan-tich/01-nhan-xet-gvhd-gvpb.md
[Bảng 5]: ../phan-tich/02-doi-chieu-tieu-chi-tc1-tc6.md
[D3]: ../phan-tich/03-giu-bo-sua-them.md
[PR144]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/144
