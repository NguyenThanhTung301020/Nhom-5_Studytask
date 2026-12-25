# Dữ liệu lớp học theo khung đào tạo

Gộp từ 8 tài liệu; nội dung giữ nguyên, bản riêng lẻ xem trong lịch sử git.

## Mục lục

- [Bộ báo cáo: dữ liệu lớp học theo khung đào tạo (một chuyên ngành)](#00-muc-luc)
- [01. Tổng quan và phạm vi](#01-tong-quan-pham-vi)
- [02. Thiết kế dữ liệu: khóa, năm học, học kỳ 1/2, lớp](#02-thiet-ke-du-lieu)
- [04. Kiểm thử và đo tải](#04-kiem-thu-va-do-tai)
- [07. Mở rộng 14/11–17/11: học phần mở theo khóa, thời khóa biểu theo tiết và theo tuần, môn hướng dẫn, ảnh đại diện](#07-hoc-phan-mo-khoa-tiet-tuan-avatar)
- [08. Biên bản triển khai lên máy chủ thật (14/11 và 17/11/2026)](#08-bien-ban-trien-khai-14-11-va-17-11)
- [09. Thay ảnh đại diện sinh viên bằng ảnh tự vẽ (23/11/2026)](#09-thay-anh-dai-dien-tu-ve)
- [10. Giả lập số liệu trọn học kỳ 1 năm học 2026-2027 (26/11/2026)](#10-gia-lap-so-lieu-hoc-ky-1)

---

<a id="00-muc-luc"></a>

## Bộ báo cáo: dữ liệu lớp học theo khung đào tạo (một chuyên ngành)
> **NGOÀI KẾ HOẠCH CỦA NHÓM.** Phần việc này do Trương Thanh Vui làm riêng trong 3 tuần, không thuộc kế hoạch tuần 5, tuần 6 và không tính vào khối lượng các việc theo kế hoạch của nhóm. Đọc để hiểu một phần việc riêng, không dùng để đánh giá tiến độ kế hoạch.

Cập nhật ngày 17/11/2026 (thêm 07 và 08); 23/11/2026 thêm 09. Người thực hiện: Trương Thanh Vui (cùng Claude Code, model Claude Sonnet 5.5). **Đang chờ ý kiến giảng viên hướng dẫn** (xem 01, phần 8).

| Tệp | Nội dung | Đọc khi cần |
|---|---|---|
| [01-tong-quan-pham-vi.md](#01-tong-quan-pham-vi) | Vì sao làm riêng ngoài kế hoạch nhóm, phạm vi, mốc 3 tuần, kết quả đến nay | Đưa vào báo cáo tuần, trả lời "việc này nằm ở đâu trong kế hoạch" |
| [02-thiet-ke-du-lieu.md](#02-thiet-ke-du-lieu) | Cách tổ chức dữ liệu giống thực tế: khóa, năm học, học kỳ 1/2, lớp, giáo viên | Giải thích cấu trúc dữ liệu |
| [03-van-de-logic-phat-sinh.md](03-van-de-logic-phat-sinh.md) | Các vấn đề logic phát sinh khi đẩy dữ liệu thật tương ứng các lớp của một chuyên ngành | Phần quan trọng nhất của bộ báo cáo |
| [04-kiem-thu-va-do-tai.md](#04-kiem-thu-va-do-tai) | Kết quả kiểm thử tự động, đo tải, đo lưu trữ | Minh chứng số liệu |
| [05-bien-ban-trien-khai-12-11.md](05-bien-ban-trien-khai-12-11.md) | Biên bản nạp dữ liệu lên máy chủ thật, sao lưu, cách quay lại | Minh chứng vận hành |
| [07-hoc-phan-mo-khoa-tiet-tuan-avatar.md](#07-hoc-phan-mo-khoa-tiet-tuan-avatar) | Đợt 14–17/11: học phần mở theo khóa, 1–3 giáo viên, thời khóa biểu theo tiết và theo tuần, môn hướng dẫn, ảnh đại diện | Giải thích thay đổi và minh chứng hình ảnh (thư mục `bang-chung/`) |
| [08-bien-ban-trien-khai-14-11-va-17-11.md](#08-bien-ban-trien-khai-14-11-va-17-11) | Biên bản triển khai 14/11 và 17/11, số liệu máy chủ, sao lưu, cách quay lại | Minh chứng vận hành |
| [09-thay-anh-dai-dien-tu-ve.md](#09-thay-anh-dai-dien-tu-ve) | 23/11: gỡ ảnh đại diện tìm trên mạng (chưa rõ bản quyền), thay bằng 1.056 ảnh nhóm tự vẽ bằng mã | Trả lời câu hỏi về bản quyền ảnh đại diện |
| [10-gia-lap-so-lieu-hoc-ky-1.md](#10-gia-lap-so-lieu-hoc-ky-1) | 26/11: giả lập trọn HK1 2026-2027 cho 982 sinh viên: cột điểm, bài tập, deadline, trắc nghiệm, học phí, xét tốt nghiệp, đề tài đồ án | Giải thích nguồn gốc số liệu điểm và công nợ trên bản demo |

Cách đọc các chỗ `[…]`: là chỗ cần Thanh Vui xác nhận hoặc điền (ngày cụ thể, ý kiến nhóm). Mọi con số còn lại đều lấy từ lần đo hoặc từ mã trong kho, có ghi nguồn.

Quy ước dùng trong bộ báo cáo:
- "Khung" là khung đào tạo mẫu của ngành Công nghệ thông tin: 8 học kỳ, 37 học phần, 116 tín chỉ (`scripts/data/khung-dao-tao.json`).
- "Dữ liệu mẫu" là dữ liệu do script `scripts/seed_curriculum.py` sinh, đều gắn nhãn `seed: "curriculum-v1"`.
- Giờ là giờ Việt Nam, trừ khi ghi UTC.

---

<a id="01-tong-quan-pham-vi"></a>

## 01. Tổng quan và phạm vi
> **NGOÀI KẾ HOẠCH CỦA NHÓM.** Phần việc này do Trương Thanh Vui làm riêng trong 3 tuần, không thuộc kế hoạch tuần 5, tuần 6 và không tính vào khối lượng các việc theo kế hoạch của nhóm. Đọc để hiểu một phần việc riêng, không dùng để đánh giá tiến độ kế hoạch.

### 1. Đây là việc gì

Đưa vào hệ thống StudyTask một lượng dữ liệu **tương ứng với các lớp học thật của một chuyên ngành**: môn học theo khung đào tạo, thời khóa biểu theo lớp, lịch thi, tài liệu, đề trắc nghiệm, tài khoản giáo viên và sinh viên. Mục đích:

1. **Kiểm thử logic với quy mô thật.** Dữ liệu cũ chỉ có vài tài khoản nên nhiều lỗi phân quyền theo lớp, theo môn, theo học kỳ không lộ ra.
2. **Đo khả năng chịu tải và lưu trữ** của máy chủ riêng thay Firebase (ngưỡng người dùng đồng thời, dung lượng CSDL, ổ đĩa).
3. Có một bộ dữ liệu đủ lớn để các thành viên thử các chức năng (trắc nghiệm, lịch, phân công).

### 2. Việc này không nằm trong kế hoạch của nhóm

Kế hoạch tuần 5 (10 việc) và kế hoạch tuần 6 (nhóm A, nhóm B) của nhóm đã có nhiều việc. Phần dữ liệu quy mô thật **không có trong hai bản kế hoạch đó**, nên **Trương Thanh Vui thực hiện riêng, trong 3 tuần, tách khỏi khối lượng chung của nhóm**.

Hệ quả khi đọc báo cáo tuần:
- Phần này **không được tính** vào 10 việc của tuần 5 hay các việc nhóm A, nhóm B của tuần 6; không dùng để kết luận nhóm đúng hay chậm tiến độ.
- Phần này **không thay thế** việc nào của kế hoạch. Nếu việc phát hiện trong lúc làm (mục 03) cần sửa trong mã chung thì được đưa thành PR riêng, có Approve như quy ước.
- Thời gian bỏ ra cộng thêm vào thời gian làm các việc theo kế hoạch, không thay cho nó.

### 3. Giới hạn nguồn lực và hệ quả: không mở rộng

Nhóm có **3 thành viên**, và phần này chỉ **một người** thực hiện, đồng thời vẫn phải tham gia các việc hiện tại của nhóm. Vì vậy phạm vi được giữ cố định:

- **Không mở rộng dữ liệu.** Không thêm ngành, thêm môn, thêm dữ liệu bài tập, deadline, điểm, học phí. Mở rộng như vậy vượt mức một người có thể xử lý song song với công việc nhóm.
- **Không mở rộng chức năng.** Phần này chỉ gồm: dữ liệu đã nạp, kiểm tra và sửa lỗi của chính dữ liệu và logic đi kèm, rồi kiểm thử độ nghẽn.
- Các việc bị loại khỏi phạm vi được ghi ở mục 6 để người đọc biết đó là lựa chọn có chủ đích, không phải sót.

### 4. Kế hoạch 3 tuần

| Tuần | Thời gian | Nội dung | Tình trạng (13/11) |
|---|---|---|---|
| Tuần 1 | 09/11 – 14/11/2026 | Script sinh dữ liệu từ khung; chia lớp, giáo viên, thời khóa biểu không trùng giờ; lọc dữ liệu theo lớp học phần; bộ đo tải; nạp lần đầu lên máy chủ thật (12/11); đổi cách lưu sang khóa/năm học/học kỳ 1-2 và nạp lại (12/11) | **Đã làm** |
| Tuần 2 | 16/11 – 21/11/2026 | **Chỉ kiểm tra và sửa lỗi.** Rà lại các chỗ chưa hợp lý của **xếp lớp, thời khóa biểu, ngành và bộ môn** (danh sách điểm nghi vấn ở 03, mục 8); sửa những gì đúng là lỗi; đưa mã đang chạy thật vào repo qua PR có review (V-18) | Chưa bắt đầu, `[Thanh Vui xác nhận ngày]` |
| Tuần 3 | 23/11 – 28/11/2026 | **Kiểm thử độ nghẽn và các việc liên quan:** đo lại tải sau khi sửa dữ liệu, lưu trữ, sức chứa; ghi nhận kết quả và các điểm nghẽn (V-12 đến V-16). Không mở rộng | Chưa bắt đầu, `[Thanh Vui xác nhận ngày]` |

Cách hiểu tuần 2 và tuần 3: tuần 2 xử lý **tính hợp lý của dữ liệu và logic xếp lớp**, vì nếu dữ liệu còn chưa hợp lý thì phép đo ở tuần 3 cũng không đáng tin. Tuần 3 đo trên dữ liệu đã chỉnh. Việc sửa kiến trúc để vượt điểm nghẽn (ví dụ tách khóa chung, phân trang danh sách người dùng) chỉ làm khi là thay đổi nhỏ; nếu lớn thì ghi vào danh sách hạn chế và để nhóm quyết định ngoài phạm vi này.

Các ngày của tuần 2 và tuần 3 là đề xuất theo hiện trạng, Thanh Vui chỉnh theo kế hoạch thật của mình.

### 5. Kết quả đến ngày 13/11/2026 (tuần 1)

**Trên máy chủ thật** (nạp ngày 12/11, sau khi sao lưu):

| Hạng mục | Con số |
|---|---|
| Khóa đang học | 4: 2023-2027 (năm 4, 480 SV), 2024-2028 (năm 3, 514), 2025-2029 (năm 2, 487), 2026-2030 (năm 1, 495) |
| Lớp | 80 (`CNTT23-01` … `CNTT26-20`), mỗi lớp 20–30 sinh viên |
| Tài khoản | 2.051 (1.977 sinh viên, 71 giáo viên, 3 phòng ban; trong đó có 5 tài khoản thật cũ giữ nguyên) |
| Môn học | 45 (37 theo khung, 116 tín chỉ, và 8 môn cũ) |
| Thời khóa biểu / lịch thi | 764 buổi mỗi tuần / 403 lịch thi |
| Tài liệu / đề trắc nghiệm | 363 mục (333 tệp PDF thật, 115,8 MB) / 114 đề |

**Kiểm thử và đo:**
- `tests/server/test_seed_curriculum.py` (50 kiểm tra) và `tests/server/test_class_scope.py` (20 kiểm tra) đạt trên máy chủ.
- Đo tải 5 bậc từ 10 đến 200 người dùng ảo (mục 04): đạt ngưỡng p95 ≤ 2 giây đến 100 người, **không đạt ở 200 người**.
- Nạp thử trước trên bản sao CSDL thật (79 giây), rồi mới nạp thật (80 giây).

**Điều chưa hợp lý đã biết** (là lý do có tuần 2): cách xếp lớp, thời khóa biểu, ngành và bộ môn của dữ liệu sinh ra chưa sát thực tế, cần rà lại (03, mục 8).

### 6. Ngoài phạm vi (cố ý không làm)

| Việc | Lý do |
|---|---|
| Thêm ngành, thêm môn, thêm khung đào tạo khác | Vượt mức một người xử lý song song với việc nhóm; dữ liệu một chuyên ngành đã đủ để kiểm thử logic và đo tải |
| Dữ liệu bài tập, deadline, điểm, học phí | Như trên |
| Dữ liệu học kỳ 2 | Chỉ khi cần kiểm thử, chạy lại với `--hoc-ky 2`; không làm thêm thành một đợt nạp riêng |
| Viết lại kiến trúc để bỏ điểm nghẽn | Chỉ sửa điểm nhỏ nếu có; thay đổi lớn để nhóm quyết định |
| Tách `sharedData/global` theo môn | Đã nằm trong kế hoạch tuần 6 của nhóm (mục 14), không làm trùng ở đây |

### 7. Giới hạn của dữ liệu

- **Một ngành, một khung** (Công nghệ thông tin, 37 học phần). Mọi sinh viên cùng ngành.
- Nội dung câu hỏi trắc nghiệm và tài liệu là **nội dung giả** (sinh tự động, PDF ngẫu nhiên không nén được).
- Mật khẩu mặc định của tài khoản mẫu là `<vai trò>123`, ai cũng đoán được. Chỉ phù hợp môi trường trình diễn.
- Mã đang chạy thật (lọc theo lớp học phần, script nạp dữ liệu, `scope.js`) **chưa nằm trong `master`** (03, V-18).

### 8. Xin ý kiến giảng viên hướng dẫn

Sau khi cập nhật bộ báo cáo và đưa mã, tài liệu lên repo (nhánh `feat/ngoai-ke-hoach-du-lieu-lop-hoc`), nhóm **xin ý kiến giảng viên hướng dẫn** về phần việc làm riêng này, vì nó nằm ngoài kế hoạch đã báo cáo và do một người thực hiện song song với công việc chung. Nội dung cần ý kiến:

| # | Câu hỏi | Vì sao hỏi |
|---|---|---|
| 1 | Việc làm riêng ngoài kế hoạch (dữ liệu quy mô thật, 3 tuần) có phù hợp với yêu cầu đề tài không, hay nhóm nên dừng để dồn sức cho các việc theo kế hoạch? | Phần này không có trong kế hoạch tuần 5, 6 và chiếm thời gian của một thành viên |
| 2 | Giữ phạm vi cố định (một chuyên ngành, không mở rộng ngành, môn, bài tập, điểm) có được chấp nhận không, hay thầy yêu cầu thêm phần nào? | Nhóm 3 người, một người làm song song nên không mở rộng được (mục 3) |
| 3 | Cách đo tải (đến 200 người dùng ảo, ngưỡng p95 ≤ 2 giây) và kết quả (đạt đến 100 người, không đạt ở 200 người) có đủ làm minh chứng không, hay cần mục tiêu tải khác? | Đo mỗi bậc một lần, một phút; chưa đo qua mạng thật |
| 4 | Trong 20 vấn đề logic đã ghi (03), thầy muốn ưu tiên nhóm nào ở tuần 2 và tuần 3? Hiện logic phân quyền theo lớp đã sửa, hiệu năng mới ghi nhận | Tuần 2 chỉ kiểm tra và sửa lỗi, tuần 3 kiểm thử độ nghẽn |
| 5 | Mã lọc theo lớp học phần đang chạy trên máy chủ thật trước khi qua review (nay đã đưa vào PR). Thầy có yêu cầu quy trình thêm khi triển khai không? | Rủi ro vận hành đã nêu ở V-18 |

**Cách ghi nhận phản hồi:** điền bảng dưới khi có ý kiến, và cập nhật mục 4 (kế hoạch 3 tuần) nếu thầy yêu cầu đổi hướng.

| Hạng mục | Ghi nhận |
|---|---|
| Ngày gửi xin ý kiến | `[ngày]` |
| Hình thức (thư, họp, comment trên PR…) | `[điền]` |
| Phản hồi của giảng viên | `[chờ phản hồi]` |
| Việc phải đổi theo phản hồi | `[điền sau khi có phản hồi]` |

---

<a id="02-thiet-ke-du-lieu"></a>

## 02. Thiết kế dữ liệu: khóa, năm học, học kỳ 1/2, lớp
> **NGOÀI KẾ HOẠCH CỦA NHÓM.** Phần việc này do Trương Thanh Vui làm riêng trong 3 tuần, không thuộc kế hoạch tuần 5, tuần 6 và không tính vào khối lượng các việc theo kế hoạch của nhóm. Đọc để hiểu một phần việc riêng, không dùng để đánh giá tiến độ kế hoạch.

### 1. Vấn đề của cách lưu ban đầu

Bản nạp đầu tiên (12/11, 14:08) chia sinh viên theo **8 nhóm, mỗi nhóm một "học kỳ của khung"** (HK1 … HK8), mỗi nhóm một khóa riêng (mã `261`, `252`, …, `222`) và lưu `semesterNo` (kỳ số mấy) trong hồ sơ, `semester: "HK6"` trong hồ sơ cá nhân.

Cách này **không giống cách các trường lưu thật**: sinh viên được ghi theo **khóa** (ví dụ 2022-2026, 2023-2027), còn thời điểm học thì gọi là **học kỳ 1 hoặc học kỳ 2 của một năm học**; số thứ tự học kỳ trong cả khóa (1 đến 8) chỉ là vị trí của môn trong khung. Hai hệ quả sai lệch của bản đầu:
- Cùng một thời điểm mà có tới 8 "khóa" ở 8 học kỳ khác nhau, trong khi thực tế chỉ có 4 khóa, mỗi khóa cùng học một học kỳ.
- Hồ sơ lưu một con số "kỳ" thay vì khóa; người quản trị không đọc ra được sinh viên thuộc khóa nào, năm thứ mấy.

### 2. Cách lưu mới

**Nguyên tắc:** lưu **khóa**, **năm học** và **học kỳ 1/2 của năm**. Năm thứ và vị trí trong khung được **suy ra**, không lưu.

Tại thời điểm "học kỳ 1, năm học 2026-2027" (mặc định tính theo ngày chạy: học kỳ 1 từ tháng 8 đến hết tháng 1, học kỳ 2 từ tháng 2 đến tháng 7):

| Khóa | Năm thứ | Học kỳ của khung đang học | Số lớp | Số sinh viên |
|---|---|---|---|---|
| 2023-2027 | 4 | HK7 | 20 | 480 |
| 2024-2028 | 3 | HK5 | 20 | 514 |
| 2025-2029 | 2 | HK3 | 20 | 487 |
| 2026-2030 | 1 | HK1 | 20 | 495 |

Công thức suy ra (có trong `utils/scope.js`, có kiểm thử):
- Năm thứ = (năm bắt đầu năm học) − (năm bắt đầu khóa) + 1.
- Vị trí trong khung = 2 × (năm thứ − 1) + học kỳ 1/2 của năm. Ví dụ khóa 2023-2027, năm học 2026-2027, học kỳ 1 → 2 × 3 + 1 = HK7.
- Hiển thị môn: `hocKy` 1..8 → "Năm N – Học kỳ 1/2" (HK3 → "Năm 2 – Học kỳ 1").

**Về khóa 2022-2026 (ví dụ trong yêu cầu):** vào học kỳ 1 năm học 2026-2027 khóa này đã ra trường (hoàn thành HK8 ở học kỳ 2 năm học 2025-2026), nên không xuất hiện. Nếu cần có khóa này (mô phỏng "đang là học kỳ 2 năm 2025-2026"), chạy với `--nam-hoc 2025 --hoc-ky 2`.

### 3. Các trường dữ liệu

| Nơi lưu | Trường |
|---|---|
| `user/<uid>` của sinh viên | `cohort` (`2023-2027`), `namHoc` (`2026-2027`), `hocKy` (1 hoặc 2), `namThu` (1–4), `classId`, `className`, `studentId`, `subjectIds` |
| `userData/<uid>.profile` | `cohort`, `semester` ("Học kỳ 1 – Năm học 2026-2027"), `className`, `studentId`, `faculty`, `major` |
| `classes/<id>` | `cohort`, `namHoc`, `hocKy`, `namThu`, `size`, `studentUids`, `sections` |
| Môn trong `sharedData/global.subjects` | `hocKy` 1–8 (**vị trí trong khung**), `khoiKienThuc`, `boMon` |
| Chương trình đào tạo `curriculum/khung-cntt-mau` | `cohort` = năm nhập học sớm nhất còn áp dụng khung (`2023`) |
| Giáo viên `user/<uid>` | `sections: [{classId, subjectId}]`, `subjectIds` (môn **được phân công**), `canTeachSubjectIds` (môn thuộc bộ môn), `boMon` |

Không còn: `semesterNo`, `semester: "HK6"`, mã khóa 3 chữ số (`222`).

### 4. Quy ước đặt mã

| Đối tượng | Quy ước | Ví dụ |
|---|---|---|
| Lớp | `CNTT` + 2 số cuối năm nhập học + `-` + số lớp 2 chữ số | `CNTT23-01` |
| Sinh viên | `sv` + 2 số cuối năm nhập học + lớp 2 chữ số + số 3 chữ số (mã số sinh viên là phần sau `sv`) | `sv2301001` |
| Giáo viên | `gv` + mã bộ môn + số | `gvlt03` |
| Mật khẩu mặc định | `<vai trò>123` | `student123`, `teacher123` |

### 5. Giáo viên, bộ môn, thời khóa biểu

- **7 bộ môn:** Lý luận chính trị & Pháp luật; Toán; Ngoại ngữ & Kỹ năng; Lập trình; Hệ thống & Mạng; Công nghệ phần mềm & Cơ sở dữ liệu; Trí tuệ nhân tạo & Dữ liệu. Giáo viên cùng bộ môn dạy được mọi môn của bộ môn.
- Mỗi giáo viên nhận tối đa 6 **lớp học phần** (một lớp + một môn). Thiếu thì tự thêm giáo viên. Mỗi bộ môn có ít nhất 2 giáo viên, kể cả bộ môn chưa có lớp học phần ở học kỳ này.
- **Thời khóa biểu:** môn 3–4 tín chỉ học 2 buổi mỗi tuần, môn còn lại 1 buổi; lớp, giáo viên, phòng **không trùng giờ**; có phòng máy riêng cho các môn thực hành.
- **Lịch thi:** mỗi lớp thi các môn của học kỳ cách nhau 2 ngày.

### 6. Quy mô và tham số

| Preset | Sinh viên | Giáo viên | Lớp | Buổi/tuần | Ghi chú |
|---|---|---|---|---|---|
| `small` | ~390 | ~18 | 16 | ~152 | Thử nhanh (~10 s) |
| `medium` (đang nạp thật) | ~1.980 | ~71 | 80 | ~760 | ~80 s |
| `large` | ~8.050 | ~250 | 320 | ~2.680 | `sharedData` 2,7 MB, bằng 54% giới hạn ghi 5 MB |

Lệnh chính (xem đầy đủ trong `docs/van-hanh/10-du-lieu-kiem-tai-tu-khung-dao-tao.md`):

```bash
python3 scripts/seed_curriculum.py --data-dir <thư mục> --preset medium --nam-hoc 2026 --hoc-ky 1
python3 scripts/seed_curriculum.py --data-dir <thư mục> --purge          # xóa đúng dữ liệu của script
python3 scripts/seed_curriculum.py --dry-run --preset medium            # chỉ in kế hoạch
```

### 7. Thay đổi ở giao diện đi kèm

| Nơi | Thay đổi |
|---|---|
| Hồ sơ sinh viên | Có thêm trường "Khóa"; "Học kỳ hiện tại" ghi dạng "Học kỳ 1 – Năm học 2026-2027" |
| Môn học, Lịch học, Quản trị (phân công) | Nhóm và lọc theo "Năm N – Học kỳ 1/2" thay cho "Học kỳ 1..8" |
| Form sửa tài khoản của Admin | Có ô "Khóa" và ghi chú cách nhập học kỳ |
| `utils/scope.js` | Hàm `termLabel`, `studyYear`, `khungPosition`; danh mục lớp theo khóa |

Các thay đổi giao diện này **chưa triển khai lên web thật** (mục 03, V-18).

---

<a id="04-kiem-thu-va-do-tai"></a>

## 04. Kiểm thử và đo tải
> **NGOÀI KẾ HOẠCH CỦA NHÓM.** Phần việc này do Trương Thanh Vui làm riêng trong 3 tuần, không thuộc kế hoạch tuần 5, tuần 6 và không tính vào khối lượng các việc theo kế hoạch của nhóm. Đọc để hiểu một phần việc riêng, không dùng để đánh giá tiến độ kế hoạch.

### 1. Kiểm thử tự động

| Bộ kiểm thử | Số kiểm tra | Kết quả | Kiểm tra điều gì | Chạy ở đâu |
|---|---|---|---|---|
| `tests/server/test_seed_curriculum.py` | 50 | Đạt | Cấu trúc 4 khóa, 80 lớp, mỗi lớp 20–30 sinh viên; sinh viên học đúng các môn của học kỳ đang diễn ra theo khóa; giáo viên đúng bộ môn; lớp, giáo viên, phòng không trùng giờ; đề trắc nghiệm không lộ đáp án, nộp bài được chấm; PDF hợp lệ; mật khẩu không nằm dạng văn bản trong CSDL; `--purge`, `--replace`, `--force-merge`, `--upgrade-assignments`; từ chối nạp lẫn vào dữ liệu thật | Máy chủ StudyTask (API tạm, cổng 8796, dữ liệu tạm) |
| `tests/server/test_class_scope.py` | 20 | Đạt (chạy lại 13/11, 20/20) | Sinh viên chỉ thấy lịch học, lịch thi của lớp mình; giáo viên chỉ đọc nhật ký và kết quả trắc nghiệm của lớp học phần mình dạy; giáo viên không sửa, thêm, xóa lịch lớp khác; hồ sơ cũ giữ hành vi theo môn | Máy chủ StudyTask (cổng 8801) |
| `tests/logic.test.mjs` (3 bài thử mới cho `termLabel`, `studyYear`, `khungPosition`, danh mục lớp theo khóa) | 3 bài, 16 phép kiểm tra | Các phép kiểm tra tương đương **đạt khi chạy trong trình duyệt** | Hàm học kỳ theo năm học trong `utils/scope.js`; các hàm `semestersOf`, `sortBySemester` cũ vẫn đúng | Trình duyệt trên máy làm việc. Máy này không có Node nên chưa chạy được `npm run test:logic`; bộ này sẽ chạy trong CI khi mở PR |

Ghi chú về số đếm: trong lúc làm, kết quả của `test_seed_curriculum.py` có lúc được báo là "49 kiểm tra"; số đúng đếm theo tệp là 50.

**Thử trên giao diện thật (dữ liệu tạm, localhost):**
- Đăng nhập sinh viên `sv2301001` (khóa 2023-2027): Hồ sơ hiện Lớp `CNTT23-01`, Khóa `2023-2027`, "Học kỳ 1 – Năm học 2026-2027"; Môn học hiện nhãn "Năm 4 · HK1".
- Đăng nhập Admin: danh sách môn nhóm theo "Năm 1 – Học kỳ 1" … "Năm 4 – Học kỳ 2"; form sửa tài khoản sinh viên hiện ô Khóa và nạp đúng giá trị.

### 2. Đo tải

**Phương pháp** (`scripts/loadtest_studytask.py run`): mỗi "người dùng ảo" lặp: đăng nhập, `/auth/me`, tải `sharedData/global`, `userData`, `/doc/user`, `/quiz/mine`, rồi 3–8 thao tác (xem dữ liệu, tải tệp tài liệu, nộp trắc nghiệm một lần mỗi đề), đăng xuất. Chạy API riêng ở cổng 8788 với **đúng mã đang vận hành**, dữ liệu riêng (`~/loadtest/data`) để không ảnh hưởng trang thật. Mỗi bậc 60 giây. Ngưỡng đạt: p95 ≤ 2 giây.

**Máy chủ:** Ubuntu, 4 nhân, 7,3 GB RAM, ổ 295 GB (trống 274 GB), Python 3.14. Dữ liệu `medium` (2.040 tài khoản).

| Người dùng ảo | Yêu cầu/giây | p95 chung | Lỗi | Kết luận |
|---|---|---|---|---|
| 10 | 16 | 254 ms | 0% | Đạt |
| 25 | 31 | 553 ms | 0% | Đạt |
| 50 | 52 | 596 ms | 0% | Đạt |
| 100 | 53 | 1.971 ms | 0% | Đạt, sát ngưỡng |
| 200 | 51 | 5.233 ms | 0% | **Không đạt** |

Nhận xét:
- Trần thông lượng khoảng 50–55 yêu cầu/giây từ 50 người dùng ảo trở lên; thêm người chỉ làm tăng thời gian chờ.
- CPU dùng trung bình khoảng 17% (rảnh thấp nhất 71%), nên điểm nghẽn là xử lý nối đuôi (V-12), không phải thiếu CPU.
- Không có yêu cầu nào lỗi hay quá hạn ở cả 200 người dùng: hệ thống chậm đi chứ không hỏng.
- Nạp 2.040 tài khoản mất 80 giây với 2 tiến trình ở mức ưu tiên thấp (băm PBKDF2 là phần tốn nhất).

### 3. Lưu trữ

| Hạng mục | Giá trị |
|---|---|
| Cơ sở dữ liệu | 3,7 MB (WAL 3,9 MB); `quick_check` ok (đo 12/11) |
| Tệp tài liệu | 333 tệp, 115,8 MB |
| `sharedData/global` | 1,3 MB (`medium`), 2,7 MB (`large`, ước theo `--dry-run`); giới hạn ghi 5 MB |
| Tốc độ ghi đĩa có fsync | 55 MB/s (500 MB, 50 tệp) |
| Ổ đĩa | 295 GB, trống 274 GB |

Thang quy mô: `large` (khoảng 8.050 sinh viên, 250 giáo viên, 320 lớp) vẫn nằm trong giới hạn `sharedData` nhưng sẽ làm V-13 (danh sách người dùng) nặng khoảng 2,6 MB mỗi lần đăng nhập.

### 4. Những gì chưa đo

- Đường mạng LAN và Cloudflare; tải tệp tài liệu qua nginx (cần quyền `sudo` cấu hình nginx).
- Chạy lâu hơn 1 phút mỗi bậc; mỗi bậc chỉ đo một lần.
- Máy phát tải chia CPU với máy chủ nên số đo hơi bất lợi cho máy chủ.
- Độ chậm của giao diện khi dựng bảng hàng nghìn tài khoản (V-16).
- Chưa đo lại sau khi đổi cách lưu sang khóa/năm học (cùng số tài khoản và lớp nên kỳ vọng tương đương, chưa kiểm chứng).
- Dữ liệu chưa gồm bài tập, deadline, điểm, học phí, nên tải thật sẽ lớn hơn số đo. Đây là giới hạn chấp nhận, không mở rộng (xem mục 01, phần 3 và 6).

---

<a id="07-hoc-phan-mo-khoa-tiet-tuan-avatar"></a>

## 07. Mở rộng 14/11–17/11: học phần mở theo khóa, thời khóa biểu theo tiết và theo tuần, môn hướng dẫn, ảnh đại diện
> **NGOÀI KẾ HOẠCH CỦA NHÓM.** Phần việc này do Trương Thanh Vui làm riêng, không thuộc kế hoạch tuần 5, 6, 7 và không tính vào khối lượng các việc theo kế hoạch của nhóm. Đọc để hiểu một phần việc riêng, không dùng để đánh giá tiến độ kế hoạch.

Người thực hiện: Trương Thanh Vui (cùng Claude Code, model Claude Sonnet 5.5). Nhánh: `feat/ngoai-ke-hoach-hoc-phan-mo-tkb-tuan` (xếp chồng lên nhánh PR tuần 7 `docs/tuan7-sao-luu-ra-o-ngoai-17-11`). Biên bản triển khai và số liệu kiểm: xem [08](#08-bien-ban-trien-khai-14-11-va-17-11).

### 1. Vì sao có đợt này

> Cập nhật 18/11: thêm V-30 (chữ theo vai trò) và V-31 (thi trực tuyến trên trang). Hai mục này **chưa triển khai lên máy chủ thật**, mới chạy thử trên máy cá nhân. Làm trên nhánh `feat/ngoai-ke-hoach-lich-theo-vai-tro-thi-truc-tuyen` (tách từ `master` sau khi PR #61 đã gộp).

Sau lần nạp 12/11 (xem 05), khi dùng thử trên web thật phát sinh các lỗi logic mà dữ liệu ít không lộ ra. Mỗi mục dưới đây có yêu cầu gốc, cách sửa, nơi xem mã và nơi xem minh chứng.

| # | Vấn đề thấy được | Cách xử lý | Mã chính | Kiểm thử |
|---|---|---|---|---|
| V-20 | Một môn chung nhiều năm dùng chung một bản ghi, giáo viên vào thấy rất nhiều thời khóa biểu lớp | Mỗi môn mở lại ở mỗi năm là **một học phần mở riêng**: (môn, khóa, năm học, học kỳ), có `khoa`, `namHoc`, `ky`, `hocKy`, `namThu`, `trangThai` | `scripts/seed_curriculum.py`, `utils/scope.js` | `tests/server/test_seed_curriculum.py`, `tests/logic.test.mjs` |
| V-21 | Một học phần có thể có cả chục giáo viên được cấp quyền | Mỗi học phần mở có **1 đến 3 giáo viên**; máy chủ trả `409 teacher-limit` khi thêm người thứ 4 (chỉ chặn môn mới thêm, không động đến phân công cũ) | `server/studytask_api.py` (`teacher_limit_error`) | `tests/server/test_teacher_limit.py` |
| V-22 | Hiển thị theo học kỳ chung (kỳ 3 hiện là "kỳ 1") khó hiểu | Hiển thị theo **khóa** (ví dụ 2023-2027) rồi năm học, học kỳ 1/2: "HK1 · 2025-2026"; bộ lọc khóa/học kỳ ở trang Môn học, Thời khóa biểu, Quản trị | `utils/scope.js`, `pages/Subjects.js`, `pages/Admin.js` | `tests/logic.test.mjs` |
| V-23 | Hơn 700 buổi học và 400 buổi thi trong một tuần của một môn vì dồn mọi năm vào một lúc | Thời khóa biểu tách **từng học kỳ của từng khóa**: 15 tuần học bắt đầu từ Thứ Hai, rồi 3 tuần thi; học kỳ hiện tại chỉ chiếm phần nhỏ của lịch | `scripts/seed_curriculum.py` (`term_dates`) | `test_seed_curriculum.py` |
| V-24 | Giờ học xếp chưa theo bảng tiết công bố | Xếp theo **bảng 16 tiết** (sáng 1–6, chiều 7–12, tối 13–16); mỗi buổi là khối tiết liền nhau trong một buổi; số tiết mỗi tuần bằng số tín chỉ (2–4); lớp, giáo viên, phòng không trùng tiết trong cùng học kỳ; môn trực tuyến ưu tiên tiết 13–16 và cuối tuần; mỗi lớp có ít nhất 1 ngày nghỉ Thứ Hai–Thứ Bảy, Chủ nhật chỉ có lớp trực tuyến | `scripts/seed_curriculum.py` (`pick_block`, `try_place`), `utils/periods.js` | `test_seed_curriculum.py` |
| V-25 | Tải giáo viên đếm theo buổi nên có người quá tải | Tải đếm theo **tiết/tuần**, trần mặc định `--max-load 8` × 3 = 24 tiết; chọn giáo viên còn chỗ, thiếu thì thêm giáo viên mới nhưng vẫn ≤ 3 người mỗi học phần | `scripts/seed_curriculum.py` | `test_seed_curriculum.py` |
| V-26 | Mục "Thời khóa biểu" đang là một bảng chung, không thể hiện được tuần | Trang Thời khóa biểu là **xem theo tuần có ngày thật**: tuần trước / tuần này / tuần sau, chọn ngày nhảy tới tuần chứa ngày đó, nhãn "Tuần N của học kỳ", lọc theo khóa và lớp; tab lịch thi có bộ lọc riêng; chọn tiết trong biểu mẫu thêm buổi học. Mục thời khóa biểu theo tháng giữ nguyên | `pages/Schedule.js`, `utils/periods.js` | `tests/logic.test.mjs` |
| V-27 | Thực tập, Đồ án chuyên ngành, Khóa luận không có thời khóa biểu cụ thể và không tính điểm theo tỷ trọng | 3 môn (IT405, IT498, IT499) đánh dấu `kieuHoc: 'huong-dan'`: không có buổi học, lịch thi, đề trắc nghiệm; chỉ có tài liệu hướng dẫn/biểu mẫu; quy chế điểm `{cc 0, bt 0, gk 0, ck 100}`; giáo viên hướng dẫn nhập thẳng điểm tổng kết ở Bảng điểm; trang Quy chế điểm hiện ghi chú thay cho bộ trọng số | `utils/grading.js` (`isGuidedSubject`), `components/GradeBook.js`, `pages/GradingPolicy.js` | `tests/logic.test.mjs`, `test_seed_curriculum.py` |
| V-28 | Trang tổng hợp hệ thống chưa khớp số liệu thật và danh mục môn trùng mã | Thống kê thêm số học phần mở và số khóa; bảng "Theo khóa"; môn trùng mã tính vào cùng chương trình, lấy bản mới nhất làm đại diện | `utils/systemStats.js`, `utils/curriculum.js`, `pages/Admin.js` | `tests/logic.test.mjs` |
| V-29 | Cần kiểm tra đồng bộ ảnh ở số lượng lớn | Gắn ảnh đại diện **riêng cho từng sinh viên**: gắn ngẫu nhiên không trùng (`scripts/assign_avatars.py`, nhãn `avatarSeed: 'avatars-v1'`, có `--remove`, `--dry-run`). **Cập nhật 23/11:** kho ảnh tìm trên mạng (chưa rõ bản quyền) đã được thay bằng 1.056 ảnh **nhóm tự vẽ bằng mã** (`scripts/generate_avatars.py`), xem [09](#09-thay-anh-dai-dien-tu-ve) | `scripts/generate_avatars.py`, `scripts/assign_avatars.py`, `pages/Directory.js`, `components/AccountManager.js` | `tests/server/test_assign_avatars.py`, `tests/server/test_generate_avatars.py` |
| V-30 | Trang Lịch dùng chung chữ cho mọi vai trò ("Lịch học & Thi", "Thêm tiết học") nên giáo viên thấy chữ của sinh viên | Chữ theo vai trò: sinh viên "Lịch học", "Lịch thi"; giáo viên "Lịch giảng dạy", "Lịch thi", "Thêm buổi dạy", "Coi thi/Giám thị"; Đào tạo và Admin "Xếp lịch học & thi". Áp dụng cho thanh bên, trang Lịch (tuần, thi), Lịch theo tháng và thông báo. Dữ liệu không đổi, chỉ đổi chữ | `utils/roleText.js`, `components/Sidebar.js`, `pages/Schedule.js`, `pages/MonthCalendar.js`, `app.js` | `tests/logic.test.mjs` (mục "Nhãn lịch theo vai trò") |
| V-31 | Thi trực tuyến phải ra ngoài trang bằng link, không kiểm soát được giờ, mã, ai vào | Lịch thi có thể gắn một **đề trắc nghiệm** (`quizId`) và làm ngay trên trang như trắc nghiệm, nhưng: chỉ vào được đúng giờ thi; phải nhập **mã truy cập do giám thị phát tại phòng thi** (giáo viên/Admin xem, tạo, đổi mã; sinh viên không đọc được qua bất kỳ API nào); câu hỏi chỉ trả sau khi nhập đúng mã; đồng hồ đếm ngược theo giờ máy chủ, hết giờ tự nộp; nộp một lần, máy chủ chấm; nhập sai mã 5 lần bị khóa 5 phút; giáo viên theo dõi sinh viên đã vào phòng thi / đã nộp; lịch thi chọn theo tiết như lịch học | `server/studytask_api.py` (`exam_window`, `guard_exams`, `/api/exam/{id}/start\|room\|code`), `pages/ExamRoom.js`, `pages/Schedule.js`, `pages/Quiz.js`, `utils/exams.js` | `tests/server/test_online_exam.py`, `tests/logic.test.mjs` |

### 2. Giới hạn đã biết

- Dữ liệu vẫn là dữ liệu mẫu (nhãn `seed: "curriculum-v1"`), một chuyên ngành; không thêm ngành, môn, bài tập, điểm.
- ~~Kho ảnh nguồn nằm ngoài repo, ảnh tải từ tìm kiếm, chưa rõ bản quyền.~~ **Đã xử lý 23/11:** gỡ toàn bộ ảnh cũ khỏi máy chủ và thay bằng ảnh tự vẽ, xem [09](#09-thay-anh-dai-dien-tu-ve). `scripts/prepare_avatars.ps1` (thu nhỏ ảnh từ một thư mục) vẫn giữ để thử với ảnh có giấy phép rõ ràng, không dùng cho kho ảnh tìm trên mạng.
- Môn hướng dẫn nhận biết bằng `kieuHoc`; bản ghi cũ chưa có dấu thì nhận ra qua tên (thực tập, khóa luận, đồ án).
- Chưa có phản hồi review cho phần này; PR cần Approve trước khi gộp (xem 08, mục 5).

### 3. Minh chứng hình ảnh (chụp trên bản chạy thử trên máy cá nhân với dữ liệu mẫu)

- Ảnh chụp danh bạ ngày 14/11 đã gỡ khỏi kho vì có hình ảnh đại diện cũ chưa rõ bản quyền. Thay bằng bảng mẫu ảnh tự vẽ: [bang-chung/2026-11-23/bo-anh-dai-dien-tu-ve.jpg](bang-chung/2026-11-23/bo-anh-dai-dien-tu-ve.jpg)
- Thời khóa biểu tuần, góc nhìn sinh viên (chỉ thấy lớp mình, học kỳ hiện tại): [bang-chung/2026-11-17/tkb-tuan-sinh-vien.jpg](bang-chung/2026-11-17/tkb-tuan-sinh-vien.jpg)
- Thời khóa biểu tuần, góc nhìn quản trị, lọc khóa và lớp: [bang-chung/2026-11-17/tkb-tuan-admin-loc-khoa-lop.jpg](bang-chung/2026-11-17/tkb-tuan-admin-loc-khoa-lop.jpg)
- Phòng thi trực tuyến, góc nhìn giáo viên (mã truy cập, danh sách sinh viên đã vào và đã nộp), chụp 18/11 trên bản chạy thử: [bang-chung/2026-11-18/phong-thi-giao-vien-ma-truy-cap.jpg](bang-chung/2026-11-18/phong-thi-giao-vien-ma-truy-cap.jpg)

---

<a id="08-bien-ban-trien-khai-14-11-va-17-11"></a>

## 08. Biên bản triển khai lên máy chủ thật (14/11 và 17/11/2026)
> **NGOÀI KẾ HOẠCH CỦA NHÓM.** Phần việc này do Trương Thanh Vui làm riêng, không thuộc kế hoạch tuần 5, 6, 7 và không tính vào khối lượng các việc theo kế hoạch của nhóm. Đọc để hiểu một phần việc riêng, không dùng để đánh giá tiến độ kế hoạch.

Người thực hiện: Trương Thanh Vui (cùng Claude Code). Máy chủ `192.168.2.187`, tài khoản `studytask`, dữ liệu `/var/lib/studytask`, trang https://sutdytask.io.vn. Nội dung thay đổi: xem [07](#07-hoc-phan-mo-khoa-tiet-tuan-avatar). Biên bản lần trước: [05](05-bien-ban-trien-khai-12-11.md).

### 1. Tóm tắt các lần triển khai

| Ngày | Việc | Sao lưu trước khi làm | Kết quả chính |
|---|---|---|---|
| 12/11 | Nâng cấp phân công theo học phần mở (`--upgrade-assignments`) | `~/loadtest/backup-truoc-nang-cap-phan-cong-2026-11-12.db` | Đã ghi ở 05 và các bản ghi sau đó; số liệu cụ thể xem 05 |
| 14/11 | Gắn ảnh đại diện cho sinh viên (`assign_avatars.py`) | `~/loadtest/backup-truoc-gan-avatar-2026-11-14.db` | 982 sinh viên mỗi người một ảnh riêng; chmod 755 thư mục ảnh để nginx phục vụ (tránh lại lỗi 403 như V-17); `deploy.sh` đã tự chmod |
| 17/11 | Nạp lại dữ liệu theo học phần mở, bảng 16 tiết, thời khóa biểu theo tuần, môn hướng dẫn; cài lại API và giao diện | `~/loadtest/backup-truoc-nap-tiet-tuan-2026-11-17.db` (`quick_check` = ok, 2.051 tài khoản) | Chi tiết ở mục 2 |

Việc đáng lưu ý: `smartctl -t long /dev/sda` được chạy trên cùng máy trong tuần 7 (kết quả ghi ở tài liệu tuần 7 của nhóm: dừng sớm, read failure tại LBA 705216). Việc nạp 17/11 chỉ làm sau khi phép kiểm tra SMART này kết thúc và dùng `ionice -c3` để giảm ảnh hưởng ghi đĩa.

### 2. Triển khai 17/11

**Chuẩn bị:** thử bản mới trên máy cá nhân với dữ liệu mẫu; chạy toàn bộ kiểm thử (mục 4); sao lưu CSDL như bảng trên.

**Nạp dữ liệu:** `scripts/seed_curriculum.py --replace --force-merge --preset medium` (chỉ xóa và ghi bản ghi có nhãn `seed`, tài khoản thật giữ nguyên), chạy ưu tiên thấp (`nice`, `ionice -c3`), sau đó chạy `assign_avatars.py` để gắn lại ảnh cho sinh viên mới. Không dừng dịch vụ.

**Cài mã:** chạy `deploy.sh` trên máy chủ; kết quả hiển thị phiên bản giao diện `v202611170853`. Băm SHA-256 của `studytask_api.py` trên máy chủ khớp bản trong kho (tiền tố `e347e9426b5395ba`).

**Số liệu sau khi nạp (đo trên máy chủ):**

| Hạng mục | Giá trị |
|---|---|
| Sinh viên | 982 |
| Giáo viên | 44 |
| Học phần mở | 148 (trong đó 12 học phần hướng dẫn) |
| Buổi học / buổi thi | 1.360 / 1.360 |
| Buổi học của học kỳ hiện tại | 190 buổi mỗi tuần |
| Tài liệu PDF | 172 tệp, 28 MB |
| Tài liệu dùng chung (`sharedData`) | khoảng 2,0 MB |
| Thời gian nạp / ghi đĩa | 41 giây / khoảng 19 MB (với `ionice -c3`) |
| Ảnh đại diện | 982 (mỗi sinh viên một ảnh riêng) |

**Kiểm tra sau khi nạp (đều đạt):**
- Sinh viên đăng nhập chỉ thấy lớp của mình và học kỳ hiện tại.
- Mỗi học phần có từ 1 đến 3 giáo viên.
- 12 học phần hướng dẫn không có buổi học và không có lịch thi.
- Trang công khai trả HTTP 200.

### 3. Cách quay lại

- CSDL: chép lại `~/loadtest/backup-truoc-nap-tiet-tuan-2026-11-17.db` vào `/var/lib/studytask` khi dịch vụ đã dừng, rồi khởi động lại dịch vụ.
- Chỉ gỡ dữ liệu mẫu: `seed_curriculum.py --purge` (xóa bản ghi nhãn `seed`, kể cả tệp ảnh đại diện và dấu `seed_avatars_v1`); `assign_avatars.py --remove` chỉ gỡ ảnh.
- Giao diện/API: cài lại bản của nhánh `master` bằng `deploy.sh`.

### 4. Kiểm thử đã chạy (trên máy cá nhân, trước khi triển khai)

| Lệnh | Kết quả |
|---|---|
| `npm run test:logic` | 113 kiểm tra đạt |
| `python tests/server/test_*.py` (18 bộ: gồm `test_seed_curriculum`, `test_class_scope`, `test_assign_avatars`, `test_teacher_limit`) và `test_submit.sh` | Đạt toàn bộ |

Các bước này đã được thêm vào `.github/workflows/ci.yml` (`class_scope`, `assign_avatars`, `teacher_limit`). Kết quả chạy lại trên nhánh PR: [CI run 44111048729](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/actions/runs/44111048729) trên commit `62a1f77` (17/11, 22:10 giờ VN): `test` và `server-tests` đều đạt, gồm 3 bước `class_scope`, `assign_avatars`, `teacher_limit`; PR guard đạt. [PR61](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/61) gộp 18/11 08:22 giờ VN (điền ngày 23/11, việc 13 tuần 8).

### 4b. Bổ sung 18/11: chữ theo vai trò và thi trực tuyến trên trang (đã triển khai 18/11, 09:11)

Hai thay đổi V-30 và V-31 (xem 07) đã cài lên máy chủ thật sáng 18/11, từ nhánh `feat/ngoai-ke-hoach-lich-theo-vai-tro-thi-truc-tuyen` (tách từ `master` sau PR #62).

**Các bước:**
1. Sao lưu CSDL bằng API sao lưu của SQLite: `~/loadtest/backup-truoc-thi-online-2026-11-18.db` (`quick_check` = ok, 1.031 tài khoản, 2.301 bản ghi).
2. Đóng gói bằng `git archive HEAD`, chép lên `~/deploy-1118`, so hash `studytask_api.py` với bản trong git: `1b0d2c701de19738` (khớp).
3. Trương Thanh Vui chạy `cd ~/deploy-1118 && sudo bash deploy/deploy.sh` (cần mật khẩu `sudo` nên không chạy tự động). Không chạy nạp lại dữ liệu mẫu, không dừng dịch vụ lâu.

**Kiểm tra sau triển khai (đạt):** hash `/opt/studytask/studytask_api.py` = `1b0d2c701de19738` (khớp bản trong git); `studytask-api` đang chạy; giao diện phiên bản `v202611180911` có `utils/exams.js`, `utils/roleText.js`, `pages/ExamRoom.js`; trang công khai trả 200; `POST /api/exam/{id}/start` và `/room` khi chưa đăng nhập trả 401 (đường dẫn mới đã có); số tài khoản vẫn 1.031 như bản sao lưu; `examKeys` và `examSessions` đang trống (chưa có kỳ thi trực tuyến thật). Dung lượng ổ gốc 8,2 GB/295 GB.

**Chưa kiểm:** chưa tạo kỳ thi thử trên máy chủ thật để không thêm dữ liệu vào bộ dữ liệu đang dùng; luồng nhập mã, làm bài, nộp bài đã kiểm bằng `test_online_exam.py` và trên bản chạy thử cục bộ. **Quay lại:** cài lại bản của `master` bằng `deploy.sh`; CSDL không đổi cấu trúc nên không cần khôi phục bản sao lưu.

Kết quả kiểm thử trước khi triển khai: Máy chủ thêm hai collection `examKeys` (mã truy cập) và `examSessions` (giờ vào phòng thi), cả hai không đọc được qua `/api/doc`.

| Lệnh | Kết quả |
|---|---|
| `npm run test:logic` | 123/123 đạt (thêm 10 kiểm tra: nhãn theo vai trò, khung giờ và mã thi) |
| `python tests/server/test_online_exam.py` | KẾT QUẢ: ĐẠT (36 kiểm tra: không lộ câu hỏi/mã, đúng khung giờ, khóa khi nhập sai mã, nộp một lần, đề thường không đổi) |

Chạy thử trên giao diện (dữ liệu mẫu, tài khoản sinh viên và giáo viên): sinh viên thấy "Lịch học", "Lịch thi", nhập sai mã bị từ chối, nhập đúng mã vào làm bài có đồng hồ đếm ngược, nộp được 10/10; giáo viên thấy "Lịch giảng dạy", "Thêm buổi dạy", mở "Phòng thi" thấy mã và sinh viên vừa nộp. Ảnh: `bang-chung/2026-11-18/phong-thi-giao-vien-ma-truy-cap.jpg`.

### 5. Việc chưa làm và rủi ro

- Mã đã triển khai lên máy chủ **trước khi** có Approve của PR (cùng cách làm với 05); cần PR này được review và gộp để kho khớp với máy chủ. Nếu triển khai lại từ `master` khi chưa gộp, sẽ mất các thay đổi ở 07.
- Chưa đo tải lại sau khi đổi dữ liệu; số đo ở 04 là của dữ liệu trước đợt này.
- Ổ đĩa máy chủ có lỗi đọc tại LBA 705216 (kết quả SMART tuần 7); nên giữ các bản sao lưu ở `~/loadtest` và ổ G, không coi một ổ là đủ.
- Mật khẩu mặc định `<vai trò>123` của tài khoản mẫu vẫn đoán được; tài khoản `admin` thật cần đổi mật khẩu riêng.

---

<a id="09-thay-anh-dai-dien-tu-ve"></a>

## 09. Thay ảnh đại diện sinh viên bằng ảnh tự vẽ (23/11/2026)
> **NGOÀI KẾ HOẠCH CỦA NHÓM – KHÔNG THUỘC TUẦN NÀO.** Phần việc do Trương Thanh Vui làm riêng ngày 23/11/2026. Không thuộc kế hoạch tuần 5, 6, 7, không tính vào khối lượng của nhóm và **không cần đưa vào báo cáo tuần**. Tài liệu chỉ để lưu vết, thực hiện cam kết về bản quyền ảnh đại diện.

Người thực hiện: Trương Thanh Vui (cùng Claude Code, model Claude Opus 5.5).

### 1. Vấn đề

Ở V-29 ([07](#07-hoc-phan-mo-khoa-tiet-tuan-avatar)), 982 sinh viên của dữ liệu mẫu được gắn ảnh đại diện lấy từ 1.056 ảnh tải về từ kết quả tìm kiếm Google. Các ảnh này **chưa rõ bản quyền**. Nhóm đã cam kết thay bằng ảnh chữ cái đầu tên hoặc ảnh sinh tự động, hoặc gỡ khỏi bản demo trước khi nghiệm thu.

### 2. Cách làm

1. **Tự vẽ bộ ảnh mới bằng mã** (`scripts/generate_avatars.py`). Mỗi ảnh là một chân dung minh họa phẳng ghép từ các hình cơ bản vẽ bằng SVG:
   - 16 màu nền;
   - 8 màu da, tỉ lệ nghiêng về các tông phổ biến ở sinh viên Việt Nam;
   - 12 kiểu tóc và 10 màu tóc;
   - 14 màu áo và 5 kiểu cổ áo;
   - 4 kiểu mắt và 4 kiểu miệng;
   - phụ kiện: kính tròn, kính vuông, tai nghe, mũ len, kẹp tóc, má hồng.

   Không dùng ảnh chụp, phông chữ, biểu tượng hay mẫu vẽ của bên thứ ba. Ảnh do nhóm tự tạo nên không phụ thuộc giấy phép của ai.
2. **Không trùng, tái tạo được.**
   - Số ảnh **1.056**, bằng kho cũ.
   - Không có hai ảnh trùng phần nhìn thấy rõ (nền, da, tóc, áo, cổ áo).
   - Hạt giống cố định, nên chạy lại cho ra đúng bộ ảnh cũ.
   - Kích thước 256×256, JPEG chất lượng 88, giống ảnh người dùng tự tải lên. Trung bình 6,8 KB/ảnh, tổng 7,1 MB; kho cũ là 19 MB.
3. **Gắn lại cho sinh viên** bằng `scripts/assign_avatars.py` như cũ.
   - Script chỉ thay ảnh do chính nó gắn trước đó (nhãn `avatarSeed: 'avatars-v1'`) và xóa tệp ảnh cũ.
   - Ảnh người dùng tự tải lên qua giao diện giữ nguyên.
4. **Gỡ ảnh cũ.** Trên máy chủ đã xóa:
   - các tệp ảnh cũ trong `uploads/avatars/`;
   - kho ảnh nguồn đã thu nhỏ: `~/avatars-256.tgz`, `~/loadtest/avatars-256`;
   - hai thư mục sao lưu ảnh cũ: `backup-uploads-truoc-doi-khoa/avatars`, `loadtest/backup-uploads-truoc-nap/avatars`.

   Trong kho mã, ảnh chụp danh bạ ngày 14/11 (có ảnh cũ) được gỡ và thay bằng bảng mẫu ảnh mới: [bang-chung/2026-11-23/bo-anh-dai-dien-tu-ve.jpg](bang-chung/2026-11-23/bo-anh-dai-dien-tu-ve.jpg).

### 3. Kết quả kiểm tra

| Mục | Kết quả |
|---|---|
| Sinh viên được thay ảnh | 982/982, mỗi người một ảnh khác nhau |
| Tệp trong `uploads/avatars/` thuộc bộ ảnh mới | 982 (còn 2 ảnh do người dùng tự tải lên, không phải ảnh của script) |
| Tệp còn trùng với kho ảnh cũ | 0 |
| Hồ sơ trỏ tới tệp không tồn tại | 0 |
| Ảnh tải qua https://sutdytask.io.vn/uploads/avatars/… | 200, đúng dung lượng |
| `tests/server/test_generate_avatars.py` (mới, có trong CI) và `test_assign_avatars.py` | Đạt |

Sao lưu CSDL trước khi thay: `~/loadtest/backup-truoc-doi-avatar-2026-11-23.db`.

### 4. Giới hạn

- Ảnh cũ có thể vẫn còn trong các bản sao lưu ra ổ ngoài làm trước ngày 23/11. Bản sao lưu cũ không bị sửa; các bản mới từ nay không còn ảnh cũ.
- Lịch sử git trước đây vẫn chứa ảnh chụp danh bạ 14/11 (chỉ có vài ảnh thu nhỏ). Muốn xóa hẳn khỏi lịch sử phải viết lại lịch sử nhánh `master`, việc này cần nhóm đồng ý.
- Ảnh được gán ngẫu nhiên, không theo giới tính của tên sinh viên.

### 5. Cách tái hiện

```powershell
python scripts/generate_avatars.py --out du-lieu-thu/avatars-tu-tao
```

Chép thư mục lên máy chủ rồi chạy:

```
python3 scripts/assign_avatars.py --data-dir /var/lib/studytask --images ~/avatars-tu-tao
```

---

<a id="10-gia-lap-so-lieu-hoc-ky-1"></a>

## 10. Giả lập số liệu trọn học kỳ 1 năm học 2026-2027 (26/11/2026)
> **NGOÀI KẾ HOẠCH CỦA NHÓM – KHÔNG THUỘC TUẦN NÀO.** Phần việc do Trương Thanh Vui làm riêng ngày 26/11/2026. Không thuộc kế hoạch tuần, không tính vào khối lượng của nhóm và **không cần đưa vào báo cáo tuần**. Tài liệu chỉ mô tả cách sinh số liệu, không phải biên bản triển khai.

Người thực hiện: Trương Thanh Vui (cùng Claude Code, model Claude Opus 5.5).

### 1. Vấn đề

`scripts/seed_curriculum.py` đã tạo 982 sinh viên, 4 khóa, 20 học phần đang học. Tuy vậy, các trang dùng điểm và công nợ vẫn gần như trống:

- **Bảng điểm, Báo cáo lớp:** chưa có cột điểm, chưa có bài nộp.
- **Học phí:** chỉ có 1 khoản nộp thử.
- **Xét tốt nghiệp:** chưa có phiếu nào.
- **Đồ án chuyên ngành:** chưa có đề tài.
- **Deadline:** chỉ có 9 mục mẫu, gắn với môn demo cũ.

### 2. Cách làm

Script mới `scripts/seed_semester.py` sinh số liệu cho **mọi sinh viên đang có**. Nó chạy sau `seed_curriculum.py` và chỉ ghi vào bảng `docs`, không tạo hay sửa tài khoản. Theo yêu cầu, số liệu tính **trọn học kỳ đến 31/12/2026** (`--as-of`, mặc định 31/12). Riêng **điểm thi cuối kỳ và điểm bảo vệ đồ án chỉ có khi buổi thi đã diễn ra** (`--ck-as-of`, mặc định là ngày chạy script). Học kỳ kết thúc lớp ngày 20/12, thi cuối kỳ 21–29/12, bảo vệ đồ án 22–25/12. Vì vậy, chạy ngày 27/11/2026 thì mọi môn đã đủ điểm quá trình (chuyên cần, bài tập, giữa kỳ) nhưng chưa có điểm cuối kỳ, chưa có điểm tổng kết.

*Sửa 27/11/2026:* bản nạp ngày 26/11 tính cả điểm cuối kỳ đến 31/12, tức là có điểm trước ngày thi. Deadline thi cuối kỳ, bảo vệ đồ án cũng hiện "Hoàn thành". Đã thêm `--ck-as-of` và nạp lại.

| Phần | Nội dung |
|---|---|
| Bài tập (`sharedData.homeworks`) | Mỗi môn lý thuyết có 3 bài tập chương và 1 tiểu luận. Môn thực hành có 5 bài thực hành và 1 bài tập lớn. Hạn nộp rải từ tuần 2 đến tuần 13 và tránh tuần thi giữa kỳ. |
| Deadline (`sharedData.deadlines`) | Gồm kiểm tra giữa kỳ (tuần 8), hạn nộp bài lớn và thi cuối kỳ. Ngày thi lấy theo lịch thi đã có. Mục đã qua ngày chốt được đánh dấu hoàn thành; riêng thi cuối kỳ và bảo vệ đồ án theo mốc `--ck-as-of`. |
| Quy chế điểm (`gradingPolicies`) | Lý luận chính trị dùng L3, Toán dùng L1, môn lập trình có phòng máy dùng Q50 (điểm danh theo số buổi có mặt), môn CNTT khác dùng L2. Đồ án là môn hướng dẫn: giáo viên nhập thẳng điểm tổng kết. |
| Cột điểm (`sharedData.grades`) | Gồm chuyên cần, điểm từng bài tập, giữa kỳ, cuối kỳ. Sinh viên không nộp bài bị 0 điểm, khoảng 2% vắng thi cuối kỳ. Mỗi sinh viên có một "năng lực" riêng nên điểm các môn nhất quán với nhau. |
| Trắc nghiệm (`quizResults`) | Câu trả lời được giả lập rồi chấm bằng đúng hàm `grade_quiz` của máy chủ, theo khóa đáp án. Bài nộp không muộn hơn hạn. Đề gắn với phòng thi trực tuyến được bỏ qua. |
| Bài nộp, nhật ký (`userData.homeworkSubs`, `activities`) | Gồm bài đã nộp và lượt xem tài liệu, để Báo cáo lớp có số liệu. Mọi sự kiện đều hợp lệ theo `valid_activity_event` của máy chủ. |
| Học phí (`tuition`) | Tính theo tín chỉ × đơn giá trong `financeConfig`. Phân bố: khoảng 74% nộp đủ (một hoặc hai lần), 14% nộp một phần, 12% chưa nộp kèm thông báo nhắc nợ hoặc quá hạn, khoảng 6% được miễn giảm 25/50/100%. |
| Lịch sử học tập (`sharedData.grades`, `gradingPolicies`) | *Thêm 02/12/2026.* Mỗi sinh viên có điểm chuyên cần, giữa kỳ, cuối kỳ ở **mọi học phần đã kết thúc của khóa mình**: khóa 2023 có 30 học phần (6 học kỳ), khóa 2024 có 20, khóa 2025 có 10, khóa 2026 chưa có. Mỗi học phần đã kết thúc có quy chế điểm cố định: chuyên cần 10%, giữa kỳ 30%, cuối kỳ 60%. Khoảng 1–2% lượt học dưới 4,0 (chưa đạt). |
| GPA (`userData.profile.gpa`) | Tính từ bảng điểm, giống trang Bảng điểm: GPA hệ 4 của các môn đã đạt, trọng số tín chỉ. Sinh viên chưa hoàn thành môn nào thì để trống. Chỉ ghi cho sinh viên chưa có GPA. |
| Khóa đã học xong (`--alumni`, mặc định 200) | *Thêm 02/12/2026.* Khóa liền trước khóa năm cuối (2022-2026), khoảng 200 sinh viên chia 8 lớp 22–28 người, tên đăng nhập `sv22LLSSS`, mật khẩu mặc định như các khóa khác. Khóa này học đủ 37 học phần của khung (116 TC), lùi một năm so với khóa 2023, nên mọi học phần đều đã kết thúc. Khoảng 10% sinh viên nợ một vài môn (điểm dưới 4,0). Hồ sơ ghi "Đã học xong chương trình". |
| Xét tốt nghiệp (`graduationApps`) | Chỉ khóa đã học xong toàn bộ chương trình nộp phiếu (khoảng 92%), đợt 2 năm 2026 (tháng 12). Khóa 2023-2027 đang học năm 4 nên chưa có phiếu. Tín chỉ tích lũy, GPA lấy đúng từ bảng điểm. Phòng Đào tạo đã duyệt khoảng 75% phiếu, chia thành: đủ điều kiện công nhận tốt nghiệp (116/116 TC, kèm xếp loại); cần bổ sung (nợ môn phải học lại, hoặc thiếu chứng chỉ); không đủ (GPA < 2,00). |
| Đồ án chuyên ngành | Mỗi sinh viên khóa 2023-2027 có một đề tài riêng, không trùng nhau. Giáo viên hướng dẫn là giáo viên được phân công lớp đó. Có 4 mốc nộp (đăng ký đề tài, tiến độ 1, tiến độ 2, báo cáo cuối) và ngày bảo vệ 22–25/12. Bài nộp "Đăng ký đề tài" ghi tên đề tài. Danh sách đề tài được xuất ra tệp CSV, gắn vào tài liệu của học phần IT405. |

### 3. An toàn dữ liệu

- **Không ghi đè dữ liệu thật.** Sinh viên đã có điểm, học phí, phiếu tốt nghiệp, kết quả trắc nghiệm hay GPA thì giữ nguyên phần đó. Ví dụ: khoản nộp thử của sv23201008, 9 deadline và 8 bài tập cũ vẫn còn.
- **Gỡ được đúng phần đã thêm.** Mọi thứ đã thêm được ghi lại trong `docs('meta', 'seed_semester_v1')`, nên `--purge` gỡ đúng phần đó. Kiểm thử xác nhận CSDL trở về giống hệt trước khi nạp.
- **Chạy lại cho ra đúng số liệu cũ.** Hạt giống cố định (`--seed`), còn số ngẫu nhiên tính riêng theo sinh viên và môn.
- **Không vượt giới hạn ghi.** Script dừng và không ghi gì nếu `sharedData/global` vượt 4,5 MB, để còn cách xa giới hạn ghi 5 MB của máy chủ. Với 982 sinh viên, `sharedData/global` tăng từ 1,8 MB lên 2,8 MB.

### 4. Kiểm thử

`tests/server/test_seed_semester.py` (có trong CI) tạo dữ liệu nền nhỏ, nạp, rồi kiểm tra các mục sau:

- đủ cột điểm cho mọi sinh viên ở mọi môn đang học;
- điểm nằm trong thang 0–10;
- kết quả trắc nghiệm chấm khớp với máy chủ;
- học phí có đủ các trạng thái;
- phiếu tốt nghiệp chỉ thuộc khóa năm cuối, đề tài không trùng;
- nhật ký hoạt động hợp lệ;
- không ghi đè dữ liệu đã có;
- `--replace` cho ra đúng số liệu cũ;
- `--ck-as-of 2026-12-22` chỉ môn đã thi đến ngày đó có điểm cuối kỳ, điểm quá trình vẫn đủ;
- `--as-of 2026-11-26` chưa có điểm cuối kỳ;
- `--purge` trả CSDL về như cũ.

### 5. Giới hạn

- **Điểm quá trình có trước ngày thật.** Chuyên cần, bài tập và các khoản nộp học phí tính đến 31/12, dù hôm nay mới 27/11. Đây là lựa chọn có chủ ý, để bản demo có đủ điểm quá trình. Điểm cuối kỳ thì không: sau mỗi đợt thi, chạy lại `--replace` để thêm điểm các môn đã thi. Muốn mọi số liệu chỉ đến hôm nay thì chạy lại với `--replace --as-of <ngày>`.
- **Trạng thái deadline dùng chung cho mọi người.** Trạng thái lưu chung trong `sharedData`, không riêng từng sinh viên, nên deadline đã qua ngày chốt hiện "Hoàn thành" với mọi người.
- **Lượt làm trắc nghiệm đã ghi trước.** Đề trắc nghiệm còn mở (hạn 27/11) đã có kết quả cho sinh viên mẫu, nên tài khoản mẫu không nộp lại được đề đó (máy chủ chỉ cho nộp một lần).
- **Mỗi học phần chỉ một lần học.** Sinh viên chưa đạt môn ở học kỳ trước chưa có lần học lại trong số liệu, nên phiếu tốt nghiệp ghi "còn nợ học phần".
- **Điểm thành phần học kỳ trước gọn hơn học kỳ này.** Học phần đã kết thúc chỉ có chuyên cần, giữa kỳ, cuối kỳ, không có từng bài tập.

### 5b. Sửa ngày 02/12/2026: thiếu lịch sử học tập

**Lỗi.** Bản nạp trước chỉ có điểm học kỳ đang học. Phiếu xét tốt nghiệp khóa 2023 ghi khoảng 89 tín chỉ tích lũy và GPA ước lượng, nhưng bảng điểm không có môn nào đã hoàn thành. Trang Hồ sơ lại hiện "Tín chỉ: 15", thực chất là tổng tín chỉ 5 môn đang học. Ba nơi cho ba con số khác nhau.

**Cách sửa.**
- **Script.** `seed_semester.py` sinh thêm điểm cho mọi học phần đã kết thúc của từng khóa. Tín chỉ tích lũy, GPA ghi vào hồ sơ và vào phiếu tốt nghiệp được tính **từ chính bảng điểm đó**, bằng đúng công thức của trang web. Script chép nguyên cách tính trong `utils/grading.js`: quy chế tự động, bỏ bài thấp nhất, làm tròn `round1`, `toFixed(2)`.
- **Trang web.** Thêm `utils/transcript.js` để tính bảng điểm toàn khóa: mỗi mã môn lấy lần điểm cao nhất; tín chỉ tích lũy là tổng tín chỉ các môn đạt (≥ 4,0); GPA hệ 4 trọng số tín chỉ trên các môn đạt. Ba trang dùng chung hàm này:
  - trang mới **Bảng điểm** (chỉ sinh viên): mỗi học phần một dòng, hai cột "Học phần" và "Điểm" (thang 10 và điểm chữ), nhóm theo học kỳ;
  - **Hồ sơ**: hiện "TC tích lũy" và "TC đang học" thay cho ô "Tín chỉ" cũ; GPA lấy từ bảng điểm;
  - **Xét tốt nghiệp**: phiếu mới tự điền tín chỉ, GPA theo bảng điểm. Có dòng nhắc, chuyển đỏ khi số khai lệch bảng điểm.
- **Kiểm thử.** `test_seed_semester.py` gọi Node chạy `utils/transcript.js` trên số liệu vừa giả lập. Tín chỉ, GPA của mọi phiếu tốt nghiệp và hồ sơ phải trùng từng số với trang Bảng điểm.

### 5c. Sửa ngày 02/12/2026: xét tốt nghiệp cho khóa đã học xong

Sinh viên xét tốt nghiệp phải là sinh viên đã học xong toàn bộ khóa học, không phải sinh viên đang ở học kỳ cuối. Vì vậy script tạo thêm khóa 2022-2026 đã học xong chương trình và chỉ khóa này có phiếu xét tốt nghiệp. Khóa 2023-2027 chỉ còn đề tài Đồ án chuyên ngành của học kỳ đang học.

Sinh viên đã học xong có `subjectIds` là các học phần đã học (để giáo viên, Phòng Đào tạo thấy trong bảng điểm của từng học phần). Vì vậy `utils/tuition.js` nay **chỉ tính học phí cho học phần đang học**. Học phần đã kết thúc và học phần kế hoạch không phát sinh học phí. Dữ liệu cũ chưa có trạng thái vẫn tính như trước.

`--purge` gỡ cả tài khoản, hồ sơ, lớp và học phần của khóa đã học xong. Kiểm thử đã xác nhận CSDL trở về đúng như trước, kể cả bảng `accounts`.

### 6. Cách dùng

```powershell
python scripts/seed_semester.py --data-dir du-lieu-thu --dry-run
python scripts/seed_semester.py --data-dir du-lieu-thu
python scripts/seed_semester.py --data-dir du-lieu-thu --purge
```
