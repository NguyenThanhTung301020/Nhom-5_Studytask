# Biên bản thử nghiệm StudyTask với nhóm sinh viên và đo KPI ([D3] mục 18)

> **Tình trạng: CHƯA THỰC HIỆN.** Tài liệu đã chuẩn bị, chưa tổ chức buổi thử, chưa có số liệu. Các bảng dưới đây để trống; chỉ điền bằng số liệu thật thu được ở buổi thử. Ô nào không có dữ liệu thì ghi "không có" kèm lý do, không ước lượng.

Việc 8 kế hoạch tuần 10. Người thực hiện: Nguyễn Thanh Tùng (24TX810027). Người review: ____________

Cách tổ chức từng phiên, nhiệm vụ cho người tham gia và phiếu khảo sát: [hướng dẫn thử nghiệm](huong-dan-thu-nghiem-nhom-sinh-vien.md).

## 1. Thông tin chung

| Mục | Nội dung |
|---|---|
| Tên đề tài | StudyTask – Website quản lý deadline học tập cho sinh viên (tiểu luận nhóm 5, GVHD: TS. Huỳnh Xuân Phụng) |
| Mục đích | Thử bản thu nhỏ với một nhóm sinh viên để có số liệu thực tế bước đầu về tính khả thi ([Bảng 2] mục 3, [D3] mục 18). GVHD chấp nhận làm minh chứng bước đầu, yêu cầu ghi rõ số người tham gia, thời gian và phản hồi (báo cáo tuần 9, Phần 3) |
| Thời gian bắt đầu | ___/___/2026, ___:___ |
| Thời gian kết thúc | ___/___/2026, ___:___ |
| Địa điểm / hình thức | ☐ Trực tiếp, tại: ____________ ☐ Gọi video có chia sẻ màn hình ☐ Tự làm, không có người quan sát (ghi số phiên mỗi loại ở bảng 6.1) |
| Người điều phối, quan sát | ____________ |
| Số người tham gia thực tế | ____ người hoàn thành phiên; ____ người bỏ dở (lý do: ____________) |
| Đối tượng | Sinh viên đại học, không thuộc nhóm 5. Năm học, ngành: tổng hợp từ phiếu khảo sát C1 ở mục 6.1 |
| Phiên bản ứng dụng | Web thật https://sutdytask.io.vn, commit đang chạy trên máy chủ: `________` (nguồn: ____________) |
| Tài khoản dùng | Một tài khoản sinh viên dùng chung `sv2610019` (dữ liệu giả lập, lớp CNTT26-10). Không tạo tài khoản mới, không dùng tài khoản thật của người tham gia. Mật khẩu không ghi trong tài liệu |
| Thiết bị | Điện thoại: ____ phiên; máy tính: ____ phiên. Trình duyệt: ____________ |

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
| N7 | Làm một đề trắc nghiệm, xem điểm | Trắc nghiệm ([D3] mục 6) | ☐ Có ☐ Không. Lý do nếu không: ____________ |
| N8 | Chỉ ra một thông báo deadline / lịch thi | Chuông thông báo | ☐ Có ☐ Không |
| N9 | Cài lên màn hình điện thoại | PWA ([D3] mục 17) | ☐ Có ☐ Không |

N7 chỉ làm khi mỗi người tham gia có một đề riêng: máy chủ chỉ cho một tài khoản nộp một đề một lần ([hướng dẫn](huong-dan-thu-nghiem-nhom-sinh-vien.md) mục A1).

## 3. Các bước thử nghiệm

1. Chuẩn bị (hướng dẫn mục A2): xác nhận phiên bản trên máy chủ; chọn bài tập còn hạn cho N4; ghi đáp án đúng của N2, N5, N6, N8 trong ngày thử (mục 4); chuẩn bị tệp PDF thử, phiếu quan sát, phiếu khảo sát.
2. Với từng người tham gia (hướng dẫn mục A3): cấp mã NTxx; hỏi đồng ý tham gia; giao lần lượt các nhiệm vụ, bấm giờ, ghi phiếu quan sát (bảng 6.2); người tham gia điền phiếu khảo sát (hướng dẫn Phần C).
3. Dọn dữ liệu sau mỗi phiên (hướng dẫn mục A4): "Hủy nộp" bài ở N4, đăng xuất.
4. Sau buổi thử (hướng dẫn mục A5): kiểm tra không còn bài nộp thử; xử lý kết quả trắc nghiệm thử nếu có làm N7; đặt lại mật khẩu `sv2610019`; tổng hợp số liệu theo công thức ở mục 5.

## 4. Dữ liệu dùng cho nhiệm vụ (điền trước buổi thử)

| Nhiệm vụ | Dữ liệu đã chọn | Đáp án đúng ngày thử |
|---|---|---|
| N2 | – | Số việc sắp đến hạn trên Dashboard: ____ |
| N3 | Môn: ____________ | Tài liệu: ____________; thông báo: ____________ |
| N4 | Môn: ____________; bài tập: ____________ (id ____, hạn ___/___/2026) | Sau khi nộp hiện "Đã nộp ngày …" và tên tệp |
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

☐ Không đặt ngưỡng: mục 7 chỉ ghi kết quả đo, không kết luận đạt/chưa đạt từng KPI.
☐ Đặt ngưỡng trước buổi thử (ghi người chốt, ngày chốt): ____________

## 6. Dữ liệu thu thập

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

## 7. Kết quả KPI

| Mã | KPI | Kết quả | Ngưỡng (nếu có, mục 5.3) | Đạt? (chỉ điền khi có ngưỡng) |
|---|---|---|---|---|
| K1 | Số người tham gia | | | |
| K2 | Thời gian thử nghiệm | | | |
| K3 | Phản hồi | Xem mục 8 | – | – |
| K4 | Tỉ lệ hoàn thành thao tác (chung) | | | |
| K5 | Thời gian thao tác | Xem bảng 7.1 | | |
| K6 | Thời gian tra cứu (N5, N6) | | | |
| K7 | Tỉ lệ nộp đúng hạn | | | |
| B1 | Tỉ lệ tự hoàn thành không trợ giúp (chung) | | | |
| B2 | Số thao tác sai trung bình | Xem bảng 7.1 | | |
| B3 | Điểm SUS (trung bình; nhỏ nhất – lớn nhất) | | | |
| B4 | Mức hữu ích | Xem bảng 7.2 | | |
| B5 | Tỉ lệ muốn dùng tiếp | | | |
| B6 | Số lỗi hệ thống | | | |

### 7.1. Theo từng nhiệm vụ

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

Trích hoặc tóm tắt đúng ý người tham gia, ghi mã NTxx; không sửa ý.

| Nhóm ý | Mã người nêu | Số người | Trích ý (nguyên văn hoặc tóm tắt) |
|---|---|---|---|
| Khó hiểu, khó làm | | | |
| Hữu ích | | | |
| Đề nghị thêm, sửa | | | |
| Lý do muốn / không muốn dùng tiếp | | | |

## 9. Vấn đề phát sinh

| # | Thời điểm, mã phiên | Vấn đề | Do website / do tổ chức / do người dùng | Xử lý |
|---|---|---|---|---|
| 1 | | | | |

## 10. Đánh giá

Viết sau khi có số liệu ở mục 7, 8; chỉ dựa trên số liệu đó.

- Những thao tác người tham gia làm được mà không cần trợ giúp: ____________
- Những thao tác gây khó khăn (tỉ lệ hoàn thành thấp, thời gian dài, cần trợ giúp): ____________
- Chức năng được đánh giá hữu ích nhất / ít hữu ích nhất: ____________
- Việc cần sửa sau thử nghiệm (nếu có, mỗi việc một dòng, ghi sẽ làm ở PR hoặc tuần nào): ____________

## 11. Hạn chế

Các hạn chế đã biết trước khi thử (bổ sung thêm nếu phát sinh):

- Đây là bản thu nhỏ với một nhóm sinh viên trong một buổi, không phải thử với cả một lớp học phần trong một học kỳ như hướng khắc phục ban đầu ở [Bảng 2] mục 3; số người ít nên kết quả chỉ là minh chứng bước đầu, không suy rộng cho mọi sinh viên.
- Mọi người dùng chung một tài khoản có dữ liệu giả lập (`sv2610019`), không phải dữ liệu môn học thật của chính họ; mức hữu ích người tham gia đánh giá là trên dữ liệu đó.
- K7 (tỉ lệ nộp đúng hạn) chỉ đo được một lần nộp trong buổi thử (mục 5.1).
- Phiên không có người quan sát (nếu có): thời gian do người tham gia tự ghi, kém tin cậy hơn.
- Có người điều phối ngồi cạnh và người tham gia biết mình đang được quan sát, có thể làm khác lúc dùng thật.
- ____________

## 12. Kết luận

Viết sau khi có số liệu thật. Kết luận phải nêu đủ: số người tham gia (K1), thời gian thử nghiệm (K2), tóm tắt KPI (mục 7), phản hồi chính (mục 8), và trả lời: kết quả có đủ làm minh chứng bước đầu cho tính khả thi không, còn thiếu gì.

____________

## 13. Cập nhật [D3] mục 18

| Thời điểm | Nội dung ghi vào [D3] mục 18 |
|---|---|
| Tuần 10, khi chuẩn bị | **Chưa hoàn thành**: đã soạn hướng dẫn và biên bản, chưa tổ chức thử, chưa có số liệu |
| Sau buổi thử | Ghi đã thử nghiệm, tuần thực hiện, số người, thời gian, tóm tắt KPI, phản hồi chính, liên kết biên bản này |

[Bảng 2]: ../phan-tich/01-nhan-xet-gvhd-gvpb.md
[Bảng 5]: ../phan-tich/02-doi-chieu-tieu-chi-tc1-tc6.md
[D3]: ../phan-tich/03-giu-bo-sua-them.md
