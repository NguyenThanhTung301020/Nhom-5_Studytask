# Thử nghiệm với người dùng và khảo sát

Gộp từ 3 tài liệu; nội dung giữ nguyên, bản riêng lẻ xem trong lịch sử git.

## Mục lục

- [Kịch bản, biểu mẫu và cách tính KPI cho buổi thử nghiệm với nhóm sinh viên (tuần 11)](#kich-ban-thu-nghiem-tuan-11)
- [Mô phỏng các nhiệm vụ thử nghiệm N1–N9 (tuần 10)](#mo-phong-nhiem-vu-thu-nghiem-tuan-10)
- [Kết quả khảo sát trải nghiệm StudyTask ngày 26/11/2026 (D3 mục 18)](#ket-qua-khao-sat-nguoi-dung-26-11)

---

<a id="kich-ban-thu-nghiem-tuan-11"></a>

## Kịch bản, biểu mẫu và cách tính KPI cho buổi thử nghiệm với nhóm sinh viên (tuần 11)

Việc 10 tuần 11 ([D3] mục 18, [Bảng 2] mục 3). Người phụ trách: Nguyễn Thanh Tùng (24TX810027). Kết quả ghi vào [biên bản tuần 11](bien-ban-thu-nghiem-nhom-sinh-vien-tuan-11.md).

Tài liệu này **không thay** [hướng dẫn 9 nhiệm vụ](huong-dan-thu-nghiem-nhom-sinh-vien.md) của tuần 10. Các phần sau vẫn giữ nguyên ở đó:

- tài khoản dùng chung và hệ quả (mục A1);
- chuẩn bị dữ liệu (A2);
- dọn dữ liệu (A4, A5);
- nhiệm vụ N1–N9 (Phần B).

Tài liệu này chỉ bổ sung các phần tuần 10 còn thiếu để đo được KPI thao tác:

- kịch bản điều phối có bấm giờ;
- phiếu ghi nhận có giờ bắt đầu, giờ kết thúc và thời gian tra cứu;
- mã trạng thái thống nhất;
- công thức;
- công cụ tổng hợp.

### 1. Kịch bản điều phối một buổi thử

| Bước | Người điều phối làm | Thời lượng gợi ý |
|---|---|---|
| 0. Trước buổi | Làm theo [hướng dẫn](huong-dan-thu-nghiem-nhom-sinh-vien.md) mục A2: xác nhận phiên bản web, chọn dữ liệu cho N4–N8, ghi đáp án đúng trong ngày vào biên bản mục 4. Chuẩn bị phiếu ghi nhận (mục 3), đồng hồ bấm giờ, tệp PDF thử. Chốt **thời gian tối đa mỗi nhiệm vụ** trước khi trợ giúp, dùng chung cho mọi phiên | – |
| 1. Đón, giới thiệu | Đọc nguyên văn mục 2 ("Lời dặn người tham gia"). Hỏi đồng ý; không đồng ý thì dừng, không ghi gì | 2 phút |
| 2. Cấp mã | Cấp mã NT01, NT02… theo thứ tự đến. Ghi mã, giờ bắt đầu phiên, hình thức, thiết bị, trình duyệt vào bảng 3.1. **Không ghi họ tên, MSSV, số điện thoại, email** | 1 phút |
| 3. Giao nhiệm vụ | Giao lần lượt N1 → N9 (Phần B của hướng dẫn), đọc đúng câu nhiệm vụ, không gợi ý chỗ tìm | – |
| 4. Bấm giờ | Bấm **bắt đầu** khi người tham gia bắt đầu thao tác sau khi nghe nhiệm vụ. Bấm **kết thúc** khi họ báo "xong" (hoặc "bỏ qua", hoặc hết thời gian tối đa). Riêng N5, N6, ghi thêm giờ **bắt đầu tra cứu** (lúc bắt đầu tìm thông tin) và giờ **tìm thấy** (lúc họ đọc đúng đáp án) | – |
| 5. Trợ giúp | Chỉ trợ giúp khi họ hỏi hoặc kẹt quá thời gian tối đa. Có trợ giúp thì trạng thái là 3. Ghi họ kẹt ở đâu | – |
| 6. Ghi trạng thái | Chọn mã 1–5 (mục 3.3) ngay sau mỗi nhiệm vụ; ghi số thao tác sai và ghi chú | – |
| 7. Phiếu phản hồi | Đưa đường dẫn Google Form (mục 4); nhắc nhập **đúng mã NTxx** ở câu đầu; không gợi ý câu trả lời | 5–7 phút |
| 8. Dọn dữ liệu | Theo hướng dẫn mục A4: "Hủy nộp" bài ở N4, đăng xuất. Ghi giờ kết thúc phiên | 2 phút |
| 9. Sau buổi | Theo hướng dẫn mục A5. Nhập phiếu ghi nhận vào tệp CSV (mục 3.2), tải tệp Google Form về máy, chạy công cụ tổng hợp (mục 6). Không đưa phiếu gốc vào repo | – |

Phiên qua gọi video có chia sẻ màn hình thì làm giống hệt. Phiên **tự làm, không có người quan sát** thì:

- không đo được K5, K6 và số thao tác sai;
- không có trạng thái 3 (không có người hỗ trợ);
- trạng thái do người tham gia tự khai.

Ghi rõ hình thức phiên và tách riêng các phiên này khi tổng hợp.

### 2. Lời dặn người tham gia (đọc nguyên văn)

> Cảm ơn bạn đã giúp nhóm 5 thử website StudyTask. Mục đích là tìm chỗ website còn khó dùng, không phải kiểm tra bạn; làm sai hay không làm được cũng là thông tin có ích.
> Bạn dùng một tài khoản thử chung, dữ liệu trên đó là giả lập. Nhóm không ghi tên hay mã số sinh viên của bạn; bạn được gọi bằng mã NT__. Câu trả lời được dùng ẩn danh trong báo cáo môn học.
> Mình sẽ đọc từng nhiệm vụ và bấm giờ. Bạn cứ nói to điều mình đang nghĩ. Làm xong thì báo "xong", không làm được thì báo "bỏ qua". Bạn có thể dừng bất cứ lúc nào.
> Chỉ làm các nhiệm vụ được giao; không đổi mật khẩu, hồ sơ, không nộp phiếu khác. Bạn có đồng ý tham gia không?

Danh sách nhiệm vụ cho người tham gia: [hướng dẫn](huong-dan-thu-nghiem-nhom-sinh-vien.md) Phần B (N1–N9, không thêm nhiệm vụ).

### 3. Phiếu ghi nhận (người điều phối điền)

#### 3.1. Danh sách phiên

| Mã | Ngày | Giờ bắt đầu phiên | Giờ kết thúc phiên | Hình thức (trực tiếp / video / tự làm) | Thiết bị | Trình duyệt | Người điều phối | Hoàn thành phiên? |
|---|---|---|---|---|---|---|---|---|
| NT__ | | | | | | | | |

#### 3.2. Từng nhiệm vụ

Mỗi người 9 dòng (N1–N9). Nhập vào tệp [mau/phieu-ghi-nhan-thu-nghiem.csv](mau/phieu-ghi-nhan-thu-nghiem.csv), mở được bằng Excel (lưu lại dạng CSV UTF-8). Giờ ghi dạng `HH:MM:SS`.

| Cột CSV | Nội dung | Bắt buộc |
|---|---|---|
| `ma` | NT01, NT02… | Có |
| `nhiem_vu` | N1 … N9 | Có |
| `trang_thai` | Mã 1–5 (mục 3.3) | Có |
| `bat_dau` | Giờ bắt đầu thao tác | Khi được giao (1–4) |
| `ket_thuc` | Giờ báo "xong" / "bỏ qua" / hết giờ | Khi được giao (1–4) |
| `bat_dau_tra_cuu` | Giờ bắt đầu tìm thông tin | Chỉ N5, N6 |
| `tim_thay` | Giờ đọc đúng đáp án | Chỉ N5, N6, khi tìm được |
| `so_thao_tac_sai` | Số lần bấm vào trang hoặc nút không dẫn tới kết quả, phải quay lại | Khi có người quan sát |
| `ghi_chu` | Kẹt ở đâu, người tham gia nói gì, lỗi website | Không |

#### 3.3. Mã trạng thái nhiệm vụ

Dùng chung cho phiếu ghi nhận và câu "Bạn làm từng nhiệm vụ thế nào?" của Google Form (nhóm xác nhận ngày 17/12/2026).

| Mã | Trạng thái | Tính là |
|---|---|---|
| 1 | Tự làm được ngay | Hoàn thành, không hỗ trợ |
| 2 | Làm được nhưng phải mò | Hoàn thành, không hỗ trợ |
| 3 | Làm được khi có người hỗ trợ | Hoàn thành **có hỗ trợ** |
| 4 | Không làm được | Không hoàn thành |
| 5 | Không được giao / bỏ qua | Không tính vào số lượt được giao, báo riêng |

Mã 5 đang gộp hai trường hợp "không được giao" (vd N9 khi làm trên máy tính) và "người tham gia bỏ qua". Đợt sau nên tách: trên phiếu ghi nhận ghi rõ ở `ghi_chu`; trên Google Form thêm lựa chọn riêng. Khi tách được, lượt **bỏ qua** tính là được giao nhưng không hoàn thành (như mã 4).

### 4. Biểu mẫu phản hồi sau khi thử (Google Form)

Biểu mẫu đã dùng ngày 17/12/2026 có tên "Phiếu khảo sát sau khi thử StudyTask", gồm các nhóm câu sau. Tệp trả lời giữ **ngoài repo**.

| Nhóm câu | Nội dung | Dùng cho |
|---|---|---|
| Đồng ý | Đồng ý tham gia, cho dùng câu trả lời ẩn danh | Điều kiện để tính |
| Thông tin phiên | Hình thức thử; thiết bị; trình duyệt; năm học (không bắt buộc); đã từng dùng StudyTask; công cụ đang dùng | Mô tả mẫu, K1 |
| Từng nhiệm vụ | "Bạn làm từng nhiệm vụ thế nào?" N1–N9, mã 1–5 (mục 3.3); nhiệm vụ khó nhất; kẹt ở bước nào | K4, B1 (tự khai) |
| SUS | 10 câu, thang 1–5 (như hướng dẫn Phần C2) | B3 |
| Đánh giá các mặt | Giao diện; tốc độ, độ ổn định; hiển thị trên điện thoại; tên menu, nội dung; thông báo nhắc | Phản hồi |
| Hữu ích | 8 chức năng, thang 1–5 hoặc "Không thử" | B4 |
| Dùng thật | Mức phù hợp (1–5); dùng song song hay thay thế; muốn dùng tiếp (Có / Không / Chưa chắc) và lý do; giới thiệu cho bạn bè | B5 |
| Câu hỏi mở | Lỗi gặp phải; điều khó hiểu nhất; hữu ích nhất; muốn thêm, sửa, xóa; ý kiến khác | K3, B6 |

**Cần sửa biểu mẫu trước đợt sau:**

1. Thêm câu đầu "Mã người tham gia (NTxx, người điều phối đưa)". Đợt 17/12 thiếu câu này, nên không ghép được phiếu với giờ bắt đầu do người điều phối ghi.
2. Tách mã 5 như mục 3.3.
3. Ghi rõ ở câu N9 là chỉ làm trên điện thoại.

### 5. KPI và công thức

Giữ nguyên mã KPI của [biên bản tuần 10](bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md) mục 5 để đối chiếu. Thêm các quy ước dưới đây.

**Lượt được giao** của một nhiệm vụ: số người có trạng thái 1–4. Mã 5 không tính vào số lượt được giao.

| Mã | KPI | Công thức | Nguồn |
|---|---|---|---|
| K1 | Số người tham gia | Số người đồng ý và có ít nhất một nhiệm vụ được giao; ghi riêng số người bỏ dở và tách theo hình thức | Bảng 3.1, Google Form |
| K2 | Thời gian thử nghiệm | Ngày; giờ bắt đầu, kết thúc buổi; thời lượng mỗi phiên = giờ kết thúc phiên − giờ bắt đầu phiên | Bảng 3.1 |
| K3 | Phản hồi | Gom ý trả lời câu mở thành nhóm ý, đếm số người nêu từng nhóm | Google Form |
| K4 | Tỉ lệ hoàn thành | Từng nhiệm vụ: số lượt mã 1–3 ÷ số lượt được giao × 100%. Chung: tổng lượt mã 1–3 ÷ tổng lượt được giao. Báo kèm: hoàn thành có hỗ trợ (mã 3), không hoàn thành (mã 4), bỏ qua/không giao (mã 5) | Phiếu ghi nhận; Google Form (tự khai) |
| B1 | Tỉ lệ tự hoàn thành không hỗ trợ | Số lượt mã 1–2 ÷ số lượt được giao × 100% | Như K4 |
| K5 | Thời gian thao tác | Mỗi lượt hoàn thành (mã 1–3): `ket_thuc − bat_dau` (giây). Từng nhiệm vụ: trung bình, trung vị, nhỏ nhất, lớn nhất. **Không tính lượt mã 4, 5**; lượt mã 3 tính nhưng báo riêng nếu khác nhiều | Phiếu ghi nhận |
| K6 | Thời gian tra cứu | N5, N6: `tim_thay − bat_dau_tra_cuu` (giây), chỉ lượt tìm được đáp án; thống kê như K5 | Phiếu ghi nhận |
| K7 | Tỉ lệ nộp đúng hạn | Số người nộp được bài N4 trước hạn (đối chiếu trên tài khoản trước khi "Hủy nộp") ÷ số người được giao N4 | Phiếu ghi nhận + tài khoản |
| B2 | Thao tác sai trung bình | Tổng số thao tác sai ÷ số lượt được giao | Phiếu ghi nhận |
| B3 | Điểm SUS | Câu lẻ: điểm − 1; câu chẵn: 5 − điểm; cộng 10 câu × 2,5 (0–100). Thiếu câu thì không tính người đó | Google Form |
| B4 | Mức hữu ích | Trung bình 1–5 và phân bố, không tính "Không thử" | Google Form |
| B5 | Muốn dùng tiếp | Số "Có" ÷ số phiếu; ghi riêng "Không", "Chưa chắc" | Google Form |
| B6 | Lỗi website | Số lỗi do website (không do thao tác), có mô tả; ghi rõ đã tái hiện được hay chưa | Phiếu ghi nhận, Google Form |

**Không có dữ liệu gốc thì không tính.** Thời gian lấy từ giờ gửi Google Form **không** dùng làm K5, K6: giờ gửi gồm cả thời gian điền phiếu và không gắn với từng nhiệm vụ.

Trạng thái tự khai trên Google Form và trạng thái do người điều phối ghi là hai nguồn khác nhau. Khi có cả hai, báo cả hai; K4 lấy theo phiếu ghi nhận.

### 6. Hướng dẫn tổng hợp dữ liệu

1. Tải câu trả lời Google Form về dạng `.xlsx` (Trang tính → Tệp → Tải xuống → Microsoft Excel). Lưu **ngoài repo**.
2. Nhập phiếu ghi nhận vào bản sao của [mau/phieu-ghi-nhan-thu-nghiem.csv](mau/phieu-ghi-nhan-thu-nghiem.csv). Lưu ngoài repo nếu ghi chú có thông tin nhận dạng.
3. Chạy:

   ```powershell
   python scripts/kiem-thu/tong-hop-thu-nghiem.py "<tệp Google Form>.xlsx" "<phiếu ghi nhận>.csv"
   ```

   - Không có phiếu ghi nhận thì bỏ tham số thứ hai. K5, K6, B2 sẽ in "chưa đo".
   - Công cụ in bảng Markdown: K4, B1 theo từng nhiệm vụ; SUS; mức hữu ích; B5; các câu trả lời mở theo mã KSxx.
4. Gom câu trả lời mở thành nhóm ý bằng tay (K3), trích nguyên văn ngắn, giữ mã KSxx/NTxx.
5. Chép số liệu vào [biên bản tuần 11](bien-ban-thu-nghiem-nhom-sinh-vien-tuan-11.md) mục 6–9. Ghi cỡ mẫu cạnh mọi tỉ lệ (vd `13/15 = 86,7%`).
6. Ghi rõ nguồn của từng con số (tự khai hay quan sát) và hạn chế ở mục 10 của biên bản.

[Bảng 2]: ../phan-tich/01-nhan-xet-gvhd-gvpb.md
[D3]: ../phan-tich/03-giu-bo-sua-them.md

---

<a id="mo-phong-nhiem-vu-thu-nghiem-tuan-10"></a>

## Mô phỏng các nhiệm vụ thử nghiệm N1–N9 (tuần 10)

> **Đây là mô phỏng kỹ thuật do nhóm và AI thực hiện, không có sinh viên tham gia.** Kết quả chỉ cho biết các nhiệm vụ có làm được trên web thật không; **không tính vào K1–K7, B1–B6** của [biên bản](bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md) và không thay cho phản hồi của người dùng.

Việc 8 kế hoạch tuần 10. Nguyễn Thanh Tùng (24TX810027) đăng nhập; AI thao tác. Lượt mô phỏng đầu chỉ xem, không sửa dữ liệu; phần bổ sung dữ liệu và nộp thử ghi ở mục 6.

### 1. Kết luận

Chạy ngày 10/12/2026, từ 08:53 đến 08:55. Lúc chạy, dữ liệu của `sv2610019` **chưa đủ** cho hai nhiệm vụ:

- **N4 (nộp bài):** cả 22 bài tập đều đã qua hạn, không có bài còn hạn để nộp.
- **N3 (tài liệu, thông báo):** có tài liệu, nhưng không môn nào có thông báo của giáo viên.

Cùng ngày, hai dữ liệu này **đã được bổ sung** trên tài khoản giáo viên (mục 6). Kiểm lại bằng `sv2610019`: **N3 và N4 đều đạt** (mục 6). Như vậy N1–N6 và N8 đều làm được trên web thật.

N2, N5, N6, N8 làm được. N5 làm được nhưng khó thấy (mục 5). N9 đạt. N7 **đạt một phần**: xem điểm được, chưa làm đề mới vì cả 5 đề đều hết hạn (mục 8).

### 2. Điều kiện

| Mục | Nội dung |
|---|---|
| Web | https://sutdytask.io.vn, commit `6c28080` (nhóm xác nhận ngày 10/12/2026) |
| Tài khoản | `sv2610019` (mô phỏng), `gvtoan05` (bổ sung dữ liệu); người dùng tự nhập mật khẩu, AI không nhận và không ghi mật khẩu |
| Lượt chạy | MP1: khổ máy tính 1280 × 800; MP2: khổ điện thoại 375 × 812, **giả lập trên trình duyệt**, không phải điện thoại thật |

### 3. Kết quả lượt mô phỏng đầu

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

### 4. Đáp án ngày 10/12/2026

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

### 5. Lỗi và điểm khó dùng phát hiện được

Cả bốn lỗi **đã sửa ở [PR 144](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/144)**, chưa gộp và chưa triển khai lên web thật. Số dòng dưới đây theo commit `6c28080`.

| # | Vấn đề | Nguyên nhân | Ảnh hưởng |
|---|---|---|---|
| 1 | Dashboard ghi "4 bài tập cần làm" trong khi còn 8 bài chưa nộp | `pages/Dashboard.js` dòng 112 cắt danh sách còn 4 mục rồi dòng 305 đếm danh sách đã cắt. Dòng 111 làm tương tự với deadline, tối đa 5 | **Sai số liệu**; người tham gia N2 đọc phải số sai. Khung này ưu tiên bài cũ nhất, nên 4 bài đã quá hạn lâu **che mất bài còn hạn duy nhất** (bài thử tạo ở mục 6 không hiện trên Dashboard) |
| 2 | Sinh viên thấy nút "Thêm deadline" ở Dashboard, bấm vào chỉ mở trang Deadline, trang này không có nút thêm | `pages/Dashboard.js` dòng 306 hiện nút cho sinh viên; `pages/Deadlines.js` dòng 152 lại ẩn nút với sinh viên | Nút dẫn tới chỗ không làm được |
| 3 | Trang Deadline mặc định xếp theo ngày, lẫn cả việc đã xong, nên deadline gần nhất nằm ở dòng 11/15: cách đầu trang khoảng 2 màn hình ở máy tính, 3,6 màn hình ở điện thoại | `pages/Deadlines.js` dòng 80, 120. Bấm thẻ lọc "Chưa làm" thì thấy ngay | Khó tìm đúng chức năng lõi của đề tài |
| 4 | Trang Trắc nghiệm ghi "5 đề đang mở, Chưa làm: 1" trong khi cả 5 đề hết hạn từ 27/11/2026 | `pages/Quiz.js` chỉ xét trạng thái đề, không xét hạn | Tưởng còn đề để làm nhưng không có nút "Làm bài" |

### 6. Dữ liệu đã bổ sung ngày 10/12/2026

Tạo bằng tài khoản `gvtoan05`, môn Giải tích 1; tải lại trang thì dữ liệu vẫn còn.

| Cho | Dữ liệu |
|---|---|
| N4 | Bài tập "[Thử nghiệm] Bài nộp thử tuần 10", hạn 19/12/2026, có bật nộp bài, nhận `.pdf`, `.doc`, `.docx` |
| N3 | Ghi chú của môn: "[Thử nghiệm StudyTask] Bài nộp thử tuần 10 mở đến hết ngày 19/12/2026, không tính điểm. Sinh viên không tham gia buổi thử thì bỏ qua." |

Bài tập và ghi chú gắn với **cả môn Giải tích 1**, nên sinh viên các lớp khác học môn này cũng thấy, không riêng CNTT26-10. Vì vậy cả hai đều ghi rõ là thử nghiệm, không tính điểm. **Phải xóa sau buổi thử** (hướng dẫn mục A5): khi còn đó, bài tập thử là một cột điểm của môn. Nếu giáo viên đã cấu hình cột điểm cho Giải tích 1 thì cột mới tính vào "Chuyên cần", nên có thể kéo giảm điểm tham gia của người không nộp; chưa kiểm tra môn này đã cấu hình chưa.

#### Kiểm lại bằng `sv2610019`

Ở khung trình duyệt rộng 518 điểm ảnh; người dùng tự chọn tệp và bấm "Nộp bài".

| Kiểm | Kết quả |
|---|---|
| N3: thấy thông báo | **Đạt.** Hiện ở thẻ môn Giải tích 1 và ở chuông |
| N4: nộp một tệp PDF trước hạn | **Đạt.** Hiện "Đã nộp ngày 10/12/2026" và tên tệp; mở tệp trả về 200, `application/pdf`; tiến độ từ 14/23 lên 15/23 |
| Dọn: bấm "Hủy nộp", tải lại trang | **Đạt.** Bài về "chưa nộp", tiến độ về 14/23, liên kết tệp cũ trả về 404 |

### 7. Việc cần làm trước khi thử thật

1. Dùng đúng tệp `thu-nghiem-NTxx.pdf` cho người tham gia: tệp nộp lên thì giáo viên môn xem được.
2. Triển khai bản sửa lỗi lên web thật trước buổi thử, rồi ghi commit mới vào biên bản mục 1.
3. Lấy lại đáp án mục 4 đúng ngày thử. Sau khi bổ sung dữ liệu, chuông (N8) đã có 3 mục: thêm "Thông báo: Giải tích 1"; Dashboard ghi 14/23 bài tập. Triển khai bản sửa lỗi 1 thì đáp án N2 đổi.

### 8. N7 và N9 (10/12/2026, tài khoản `sv2610019`)

**N7, trắc nghiệm: đạt một phần.**

- Xem điểm: được. Đề Giải tích 1 đã nộp ngày 26/11/2026 hiện 4/10 điểm, đúng 4/10 câu, không lộ đáp án đúng.
- Làm đề mới: chưa thử. Cả 5 đề đã hết hạn từ 27/11/2026; 4 đề đã nộp, 1 đề chưa nộp không còn nút "Làm bài".
- Muốn thử phải nhờ giáo viên mở một đề mới. Việc này **không dọn sạch được**: máy chủ không cho ai, kể cả Admin, xóa đề đã mở (`guard_quizzes` trong `server/studytask_api.py`); đề hiện cho mọi sinh viên học môn đó và mặc định thành một cột điểm của môn.

**N9, cài lên điện thoại: đạt.**

- Web thật ngày 10/12/2026, khổ 375 giả lập: HTTPS; `manifest.json` và 3 biểu tượng tải được; `display: standalone`; service worker đang chạy; có biểu tượng cho iPhone. Trình duyệt giả lập không hỗ trợ nút cài nên bảng "Tùy chỉnh giao diện" hiện hướng dẫn cài bằng menu, đúng thiết kế.
- Cài trên máy thật: đã đạt ngày 09/12/2026 (Samsung Galaxy A55 5G, Chrome 158, có ảnh), xem [kiểm thử PWA](kiem-thu-pwa-toi-thieu.md) mục 6.3. iPhone chưa thử.

---

<a id="ket-qua-khao-sat-nguoi-dung-26-11"></a>

## Kết quả khảo sát trải nghiệm StudyTask ngày 26/11/2026 ([D3] mục 18)

Việc 8 kế hoạch tuần 10. Người tổng hợp: Nguyễn Thanh Tùng (24TX810027). Ngày tổng hợp: 10/12/2026.

Đây là **phản hồi thật của người dùng**, lấy từ biểu mẫu Google "Khảo sát trải nghiệm website StudyTask". Biểu mẫu không hỏi họ tên, MSSV. Tệp gốc (`.xlsx`) giữ ngoài repo; tài liệu này chỉ có số liệu tổng hợp và ý kiến ẩn danh, gọi bằng mã KS01–KS12 theo thứ tự gửi.

### 1. Ba thông tin GVHD yêu cầu

| Yêu cầu (báo cáo tuần 9, Phần 3) | Kết quả |
|---|---|
| Số người tham gia | **12 lượt trả lời: 11 người tự khai là sinh viên, 1 người tự khai là giảng viên** |
| Thời gian | Ngày **26/11/2026**, các phiếu gửi từ **14:57 đến 15:19** (theo dấu thời gian trong tệp): 10 phiếu đến 15:02, 2 phiếu lúc 15:19 |
| Phản hồi | Mục 3 và mục 4 |

Người tổ chức và người tham gia: Nguyễn Thanh Tùng mời **nhóm bạn của mình, không thuộc lớp học phần nào**. Tài khoản đưa cho người tham gia: `sv2601001` (sinh viên) và `gvllct01` (giáo viên). Thông tin do Nguyễn Thanh Tùng cung cấp ngày 10/12/2026.

Phiên bản web lúc khảo sát: trong ngày 26/11, 58/60 tệp giao diện trên web trùng `d45f229` ([kiểm thử V3](kiem-thu-v3-web-that-26-11.md)); không ghi lại phiên bản đúng giờ khảo sát.

### 2. Người trả lời

| Câu hỏi | Trả lời của 11 sinh viên |
|---|---|
| Biết đến StudyTask qua | Giảng viên / lớp học: 10; bạn bè, người quen: 1 |
| Tài khoản đã dùng | "Sinh viên demo": 8; "Tài khoản của chính tôi": 3 |

Người tự khai là giảng viên (KS10) chọn "Tài khoản của chính tôi", biết qua giảng viên / lớp học.

**Hai chỗ phiếu không khớp với thông tin của người tổ chức**, giữ nguyên câu trả lời gốc, không sửa:
- 10/11 sinh viên chọn biết qua "Giảng viên / lớp học", trong khi người tham gia là nhóm bạn, không thuộc lớp.
- 4 phiếu chọn "Tài khoản của chính tôi", trong khi chỉ có hai tài khoản được đưa ra là `sv2601001` và `gvllct01`. Người tổ chức giải thích: phiếu làm trên tinh thần tự nguyện, không kiểm soát câu trả lời, nên không bảo đảm mọi người đều chọn đúng tài khoản được cung cấp.

Vai trò chỉ theo lời tự khai: KS10 có thể là người dùng thử tài khoản `gvllct01`, không chắc là giảng viên thật. Vì vậy số liệu chính ở mục 3 chỉ tính 11 người tự khai là sinh viên.

### 3. Điểm đánh giá (thang 1–5)

| Câu hỏi | Trung bình 11 sinh viên | Số sinh viên chọn 1 / 2 / 3 / 4 / 5 | Trung bình cả 12 lượt |
|---|---|---|---|
| Giao diện (màu sắc, bố cục, thẩm mỹ) | **4,36** | 0 / 0 / 1 / 5 / 5 | 4,42 |
| Độ dễ sử dụng | **4,27** | 0 / 0 / 3 / 2 / 6 | 4,33 |
| Tốc độ tải trang, độ ổn định | **4,55** | 0 / 0 / 1 / 3 / 7 | 4,58 |
| Mức phù hợp nếu trường, lớp dùng thật | **3,91** | 0 / 0 / 4 / 4 / 3 | 3,92 |

Sẵn sàng dùng lâu dài hoặc giới thiệu: trong 11 sinh viên, 10 chọn "Có thể", 1 chọn "Chưa chắc"; giảng viên chọn "Có thể".

#### Chức năng sinh viên đã thử (chọn nhiều)

| Chức năng | Số sinh viên | Chức năng | Số sinh viên |
|---|---|---|---|
| Môn học | 7 | Tiện ích | 2 |
| Lịch học & Thi | 6 | Biểu mẫu | 2 |
| Thư viện | 5 | Quy chế điểm | 2 |
| Lịch theo tháng | 4 | Dashboard | 1 |
| Trắc nghiệm | 3 | Tin tức | 1 |
| Thống kê | 3 | Xét tốt nghiệp | 1 |
| Học phí | 3 | Deadline | 2 |

### 4. Ý kiến

Trích nguyên văn, giữ lỗi gõ.

| Nhóm ý | Mã | Nội dung |
|---|---|---|
| Hữu ích nhất: môn học, học tập | KS01, KS02, KS07, KS08 | "Học tập"; "Chức năng môn học là hữu ích nhất. StydyTask rất tốt"; "Môn học"; "Học tập" |
| Hữu ích nhất: chức năng khác | KS03, KS04, KS06 | "Chức năng tìm kiếm"; "Trắc nghiệm"; "Xem lịch học, thống kê, thanh toán" |
| Khen chung | KS05, KS09, KS11, KS12 | "ổn"; "Rất tốt và dễ thao tác"; "tiện"; "tốt" |
| Không nêu chức năng cụ thể (giảng viên) | KS10 | "cái nào cũng vậy" |
| Lỗi, chỗ khó hiểu | 7 phiếu có trả lời | Đều ghi không gặp lỗi ("Không", "ko", "không mắc lỗi"…); 5 phiếu bỏ trống |
| Muốn thêm | 7 phiếu có trả lời | Không nêu chức năng cụ thể nào; KS11 ghi "chỉnh sửa" (không rõ ý) |
| Cần sửa, nên bỏ | 6 phiếu có trả lời mỗi câu | Không nêu chức năng nào; KS04: "Tất cả đều ổn không cần sửa" |
| Điều kiện để dùng thật | 0 phiếu | Không ai trả lời |

### 5. Nhận xét

- Tốc độ, độ ổn định được chấm cao nhất (4,55); **mức phù hợp khi dùng thật thấp nhất (3,91)**, 4/11 sinh viên chấm 3.
- Chấm độ dễ sử dụng mức 3 có 3/11 sinh viên (KS05, KS07, KS08), nhưng cả ba không mô tả chỗ khó.
- Chỉ 2/11 sinh viên thử trang **Deadline** và 1/11 chọn **Dashboard**, trong khi quản lý deadline là mục tiêu của đề tài. Khảo sát này **chưa đánh giá được chức năng lõi đó**.

### 6. Hạn chế

- 12 lượt trả lời, hầu hết trong khoảng 5 phút, từ cùng một nhóm bạn; không suy rộng cho mọi sinh viên. Biểu mẫu ẩn danh nên đếm theo lượt gửi, không kiểm được một người gửi nhiều lần.
- Câu trả lời mở ngắn, nhiều phiếu chỉ ghi "Không" hoặc bỏ trống, nên ít góp ý cụ thể để sửa.
- Phiếu tự nguyện, không kiểm soát câu trả lời; các câu về nguồn biết đến và tài khoản (mục 2) **chỉ để tham khảo**.
- Người tham gia là **bạn của thành viên nhóm**, không chọn ngẫu nhiên, nên điểm có thể cao hơn thực tế.
- Người trả lời tự thử, **không có người quan sát và không bấm giờ**. Vì vậy **không tính được** tỉ lệ hoàn thành thao tác (K4), thời gian thao tác (K5), thời gian tra cứu (K6), tỉ lệ nộp đúng hạn (K7) và điểm SUS (B3) trong [biên bản](bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md).
- Khảo sát làm trước khi việc 8 được giao, không theo [hướng dẫn thử nghiệm](huong-dan-thu-nghiem-nhom-sinh-vien.md) tuần 10.

[D3]: ../phan-tich/03-giu-bo-sua-them.md
