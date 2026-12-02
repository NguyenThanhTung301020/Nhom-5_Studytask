# 10. Giả lập số liệu trọn học kỳ 1 năm học 2026-2027 (26/11/2026)
> **NGOÀI KẾ HOẠCH CỦA NHÓM – KHÔNG THUỘC TUẦN NÀO.** Phần việc do Trương Thanh Vui làm riêng ngày 26/11/2026. Không thuộc kế hoạch tuần, không tính vào khối lượng của nhóm và **không cần đưa vào báo cáo tuần**. Tài liệu chỉ mô tả cách sinh số liệu, không phải biên bản triển khai.

Người thực hiện: Trương Thanh Vui (cùng Claude Code, model Claude Opus 5.5).

## 1. Vấn đề

`scripts/seed_curriculum.py` đã tạo 982 sinh viên, 4 khóa, 20 học phần đang học. Tuy vậy, các trang dùng điểm và công nợ vẫn gần như trống:

- **Bảng điểm, Báo cáo lớp:** chưa có cột điểm, chưa có bài nộp.
- **Học phí:** chỉ có 1 khoản nộp thử.
- **Xét tốt nghiệp:** chưa có phiếu nào.
- **Đồ án chuyên ngành:** chưa có đề tài.
- **Deadline:** chỉ có 9 mục mẫu, gắn với môn demo cũ.

## 2. Cách làm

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

## 3. An toàn dữ liệu

- **Không ghi đè dữ liệu thật.** Sinh viên đã có điểm, học phí, phiếu tốt nghiệp, kết quả trắc nghiệm hay GPA thì giữ nguyên phần đó. Ví dụ: khoản nộp thử của sv23201008, 9 deadline và 8 bài tập cũ vẫn còn.
- **Gỡ được đúng phần đã thêm.** Mọi thứ đã thêm được ghi lại trong `docs('meta', 'seed_semester_v1')`, nên `--purge` gỡ đúng phần đó. Kiểm thử xác nhận CSDL trở về giống hệt trước khi nạp.
- **Chạy lại cho ra đúng số liệu cũ.** Hạt giống cố định (`--seed`), còn số ngẫu nhiên tính riêng theo sinh viên và môn.
- **Không vượt giới hạn ghi.** Script dừng và không ghi gì nếu `sharedData/global` vượt 4,5 MB, để còn cách xa giới hạn ghi 5 MB của máy chủ. Với 982 sinh viên, `sharedData/global` tăng từ 1,8 MB lên 2,8 MB.

## 4. Kiểm thử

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

## 5. Giới hạn

- **Điểm quá trình có trước ngày thật.** Chuyên cần, bài tập và các khoản nộp học phí tính đến 31/12, dù hôm nay mới 27/11. Đây là lựa chọn có chủ ý, để bản demo có đủ điểm quá trình. Điểm cuối kỳ thì không: sau mỗi đợt thi, chạy lại `--replace` để thêm điểm các môn đã thi. Muốn mọi số liệu chỉ đến hôm nay thì chạy lại với `--replace --as-of <ngày>`.
- **Trạng thái deadline dùng chung cho mọi người.** Trạng thái lưu chung trong `sharedData`, không riêng từng sinh viên, nên deadline đã qua ngày chốt hiện "Hoàn thành" với mọi người.
- **Lượt làm trắc nghiệm đã ghi trước.** Đề trắc nghiệm còn mở (hạn 27/11) đã có kết quả cho sinh viên mẫu, nên tài khoản mẫu không nộp lại được đề đó (máy chủ chỉ cho nộp một lần).
- **Mỗi học phần chỉ một lần học.** Sinh viên chưa đạt môn ở học kỳ trước chưa có lần học lại trong số liệu, nên phiếu tốt nghiệp ghi "còn nợ học phần".
- **Điểm thành phần học kỳ trước gọn hơn học kỳ này.** Học phần đã kết thúc chỉ có chuyên cần, giữa kỳ, cuối kỳ, không có từng bài tập.

## 5b. Sửa ngày 02/12/2026: thiếu lịch sử học tập

**Lỗi.** Bản nạp trước chỉ có điểm học kỳ đang học. Phiếu xét tốt nghiệp khóa 2023 ghi khoảng 89 tín chỉ tích lũy và GPA ước lượng, nhưng bảng điểm không có môn nào đã hoàn thành. Trang Hồ sơ lại hiện "Tín chỉ: 15", thực chất là tổng tín chỉ 5 môn đang học. Ba nơi cho ba con số khác nhau.

**Cách sửa.**
- **Script.** `seed_semester.py` sinh thêm điểm cho mọi học phần đã kết thúc của từng khóa. Tín chỉ tích lũy, GPA ghi vào hồ sơ và vào phiếu tốt nghiệp được tính **từ chính bảng điểm đó**, bằng đúng công thức của trang web. Script chép nguyên cách tính trong `utils/grading.js`: quy chế tự động, bỏ bài thấp nhất, làm tròn `round1`, `toFixed(2)`.
- **Trang web.** Thêm `utils/transcript.js` để tính bảng điểm toàn khóa: mỗi mã môn lấy lần điểm cao nhất; tín chỉ tích lũy là tổng tín chỉ các môn đạt (≥ 4,0); GPA hệ 4 trọng số tín chỉ trên các môn đạt. Ba trang dùng chung hàm này:
  - trang mới **Bảng điểm** (chỉ sinh viên): mỗi học phần một dòng, hai cột "Học phần" và "Điểm" (thang 10 và điểm chữ), nhóm theo học kỳ;
  - **Hồ sơ**: hiện "TC tích lũy" và "TC đang học" thay cho ô "Tín chỉ" cũ; GPA lấy từ bảng điểm;
  - **Xét tốt nghiệp**: phiếu mới tự điền tín chỉ, GPA theo bảng điểm. Có dòng nhắc, chuyển đỏ khi số khai lệch bảng điểm.
- **Kiểm thử.** `test_seed_semester.py` gọi Node chạy `utils/transcript.js` trên số liệu vừa giả lập. Tín chỉ, GPA của mọi phiếu tốt nghiệp và hồ sơ phải trùng từng số với trang Bảng điểm.

## 5c. Sửa ngày 02/12/2026: xét tốt nghiệp cho khóa đã học xong

Sinh viên xét tốt nghiệp phải là sinh viên đã học xong toàn bộ khóa học, không phải sinh viên đang ở học kỳ cuối. Vì vậy script tạo thêm khóa 2022-2026 đã học xong chương trình và chỉ khóa này có phiếu xét tốt nghiệp. Khóa 2023-2027 chỉ còn đề tài Đồ án chuyên ngành của học kỳ đang học.

Sinh viên đã học xong có `subjectIds` là các học phần đã học (để giáo viên, Phòng Đào tạo thấy trong bảng điểm của từng học phần). Vì vậy `utils/tuition.js` nay **chỉ tính học phí cho học phần đang học**. Học phần đã kết thúc và học phần kế hoạch không phát sinh học phí. Dữ liệu cũ chưa có trạng thái vẫn tính như trước.

`--purge` gỡ cả tài khoản, hồ sơ, lớp và học phần của khóa đã học xong. Kiểm thử đã xác nhận CSDL trở về đúng như trước, kể cả bảng `accounts`.

## 6. Cách dùng

```powershell
python scripts/seed_semester.py --data-dir du-lieu-thu --dry-run
python scripts/seed_semester.py --data-dir du-lieu-thu
python scripts/seed_semester.py --data-dir du-lieu-thu --purge
```
