# 12 – Bảng điểm toàn khóa nhất quán với xét tốt nghiệp, trang Bảng điểm, khóa đã học xong

Việc ngoài kế hoạch tuần 9 (27/11 – 02/12/2026). Đây là sửa lỗi dữ liệu giả lập học kỳ 1 (`scripts/seed_semester.py`, tài liệu [10-gia-lap-so-lieu-hoc-ky-1](../ngoai-ke-hoach/du-lieu-lop-hoc/du-lieu-lop-hoc.md#10-gia-lap-so-lieu-hoc-ky-1)) cùng các lỗi tính toán trên trang web mà dữ liệu đó làm lộ ra. Có bốn lỗi, sửa theo thứ tự người dùng phát hiện.

## 1. Có điểm cuối kỳ trước ngày thi (27/11)

### Vấn đề
Bản nạp 26/11 tính số liệu đến 31/12. Kết quả là cả 20 học phần đang học đã có điểm cuối kỳ (4.746 ô), dù lịch thi là 21–29/12. Đồ án chuyên ngành cũng đã có điểm dù 22–25/12 mới bảo vệ. Deadline "Thi cuối kỳ" và "Bảo vệ đồ án" cũng hiện "Hoàn thành".

### Cách sửa
- Thêm tùy chọn `--ck-as-of`, mặc định là ngày chạy script. Buổi thi hay bảo vệ chưa diễn ra thì chưa có điểm cuối kỳ, deadline tương ứng còn mở. Điểm quá trình (chuyên cần, bài tập, giữa kỳ) vẫn tính đến `--as-of`.
- Commit `cabce5e`, đã gộp vào `master`.

## 2. Tín chỉ tích lũy và GPA mỗi nơi một số (02/12)

### Vấn đề
- **Mất tính toàn vẹn.** Phiếu xét tốt nghiệp khóa 2023 ghi khoảng 89 tín chỉ tích lũy, nhưng bảng điểm không có môn nào đã hoàn thành: chưa giả lập điểm các học kỳ trước. GPA trong hồ sơ là số ước lượng.
- **Mất tính đồng nhất.** Trang Hồ sơ hiện "Tín chỉ: 15". Đó là tổng tín chỉ 5 môn đang học, chưa phải tín chỉ đã hoàn thành.
- Sinh viên không có chỗ xem điểm tổng kết các môn đã học.

### Cách sửa
- **Một cách tính chung.** `utils/transcript.js` (mới, logic thuần) tính bảng điểm toàn khóa từ chính điểm giáo viên đã nhập và quy chế điểm của từng học phần (`finalScoreFromGrades`):
  - mỗi mã môn lấy lần có điểm cao nhất;
  - tín chỉ tích lũy là tổng tín chỉ các môn đạt (≥ 4,0);
  - GPA hệ 4 lấy trọng số tín chỉ trên các môn đạt.
- **Trang Bảng điểm (mới, chỉ sinh viên).** Mỗi học phần một dòng, hai cột "Học phần" và "Điểm" (thang 10 kèm điểm chữ), nhóm theo học kỳ. Đầu trang có tín chỉ tích lũy, GPA, tín chỉ đang học và các môn chưa đạt.
- **Hồ sơ.** Ô "Tín chỉ" thay bằng "TC tích lũy" và "TC đang học"; GPA lấy từ bảng điểm.
- **Xét tốt nghiệp (sinh viên).** Phiếu mới tự điền tín chỉ và GPA theo bảng điểm. Có dòng "Theo Bảng điểm: …", chuyển đỏ khi số khai lệch bảng điểm.
- **Dữ liệu.** Giả lập điểm mọi học phần đã kết thúc của từng khóa: khóa 2023 có 30 học phần, khóa 2024 có 20, khóa 2025 có 10, tổng 14.700 ô điểm. Mỗi học phần đã kết thúc có quy chế 10/30/60. Script chép nguyên cách tính của trang web (quy chế tự động, bỏ bài thấp nhất, làm tròn), nên GPA và tín chỉ ghi vào hồ sơ, phiếu tốt nghiệp trùng từng số với trang Bảng điểm.
- Commit `b592844`.

## 3. Xét tốt nghiệp nhầm khóa (02/12)

### Vấn đề
Phiếu xét tốt nghiệp được tạo cho khóa 2023-2027, khóa đang ở năm 4 và chưa học xong. Người được xét tốt nghiệp phải là sinh viên đã hoàn thành toàn bộ khóa học.

### Cách sửa
- **Khóa đã học xong.** Thêm khóa 2022-2026, khoảng 200 sinh viên (tham số `--alumni`, mặc định 200), chia 8 lớp 22–28 người, học đủ 37 học phần của khung (116 TC). Mọi học phần đều đã kết thúc. Hồ sơ ghi "Đã học xong chương trình".
- **Chỉ khóa này có phiếu xét tốt nghiệp:** 187 phiếu, đợt 2 năm 2026.
  - 179/200 sinh viên đủ 116 TC; 21 sinh viên nợ một vài môn, tích lũy 85–113 TC.
  - Phiếu được duyệt ghi 116/116 TC, GPA và xếp loại.
  - Phiếu nợ môn phải học lại; thiếu chứng chỉ phải bổ sung; GPA dưới 2,00 không đủ điều kiện.
- **Học phí.** Sinh viên đã học xong có `subjectIds` là các học phần đã học, nên `utils/tuition.js` nay chỉ tính học phí học phần đang học. Dữ liệu cũ chưa có trạng thái vẫn tính như trước.
- **Gỡ dữ liệu.** `--purge` gỡ cả tài khoản, hồ sơ, lớp và học phần của khóa này.
- Commit `c7bf508`.

## 4. Công nợ của khóa xét tốt nghiệp không khớp lý do xét (02/12)

### Vấn đề
Khóa 2022-2026 không có hồ sơ học phí. Kết quả là không sinh viên nào nợ học phí. Phiếu bị từ chối hay cần bổ sung không có liên hệ gì với trang Học phí. Sinh viên nợ môn cũng không có khoản học lại.

### Cách sửa
- **Quy tắc công nợ của khóa đã học xong:**
  - Chỉ sinh viên **bị từ chối vì nợ học phí** mới còn nợ học phí kỳ trước. Hiện có 7/200 sinh viên, mỗi người nợ một phần học phí học kỳ 2 năm 2025-2026.
  - Sinh viên **nợ môn** có công nợ đúng bằng học phí học lại các môn chưa đạt ở học kỳ hiện tại, tính theo đơn giá hiện hành, chưa nộp. Quy tắc này áp dụng cả khi phiếu bị từ chối vì GPA.
  - Sinh viên **cần bổ sung chứng chỉ** hoặc **bị từ chối vì lý do khác** (không nợ môn) không có công nợ. Sinh viên được duyệt hay chưa được xét cũng vậy.
- **Lời duyệt phiếu:**
  - Phiếu nợ môn ghi "Đang học lại … (học phí học lại … đ)".
  - Phiếu nợ học phí ghi số tiền còn nợ.
  - Mục tự kiểm "Không còn nợ học phí" khớp với trang Học phí.
- **`utils/tuition.js`:** hồ sơ `tuition/{uid}` có thêm danh sách `charges`, gồm khoản học lại học phần (`hoc-lai`) và nợ kỳ trước (`no-cu`), được cộng vào học phí phải nộp. Trang Học phí hiện mỗi khoản một dòng, kèm nhãn "Học lại" / "Nợ kỳ trước". Trang Tài chính, Tổng quan và Xét tốt nghiệp dùng chung hàm này nên cùng một số. Ghi nhận thanh toán vẫn gộp vào hồ sơ, nên các khoản này không mất.
- Sinh viên không có khoản nào: bảng học phí ghi "Học kỳ này bạn không có khoản học phí nào".

## Kiểm thử
- `npm run test:logic`: 259 đạt. Thêm kiểm thử cho `utils/transcript.js` (lấy lần học cao nhất, GPA, môn chưa đạt, nhóm học kỳ) và cho học phí chỉ tính môn đang học.
- `tests/server/test_seed_semester.py` đạt hết. Các ca mới:
  - đủ điểm mọi học phần đã kết thúc của khóa mình, không ghi điểm sang khóa khác;
  - `--ck-as-of` chỉ cho điểm cuối kỳ khi buổi thi đã diễn ra;
  - khóa đã học xong đăng nhập được, đủ danh sách lớp;
  - chỉ khóa đã học xong có phiếu, phiếu được duyệt phải đủ tín chỉ;
  - **gọi Node chạy `utils/transcript.js`**: tín chỉ và GPA của mọi phiếu và hồ sơ phải trùng từng số với trang Bảng điểm;
  - `--purge` trả CSDL về đúng như trước, kể cả bảng `accounts`.
- Công nợ (mục 4), đối chiếu bằng `utils/tuition.js` của trang web:
  - còn nợ khi và chỉ khi bị từ chối vì nợ học phí hoặc đang học lại;
  - khoản học lại trùng đúng các môn chưa đạt trên trang Bảng điểm;
  - phiếu cần bổ sung hoặc bị từ chối vì lý do khác (không nợ môn) không có công nợ.
- `npm run test:logic`: thêm ca kiểm thử cho khoản `charges`.
- CI: job `server-tests` cài thêm Node để chạy bước đối chiếu trên.
- `npm run lint` 0 lỗi; `npm run build` thành công.
- Giao diện cục bộ:
  - Sinh viên khóa 2023 (sv2302010) thấy cùng một số liệu ở Bảng điểm, Hồ sơ và Xét tốt nghiệp: 86 TC, GPA 2,01, nợ MTH104.
  - Sinh viên khóa 2022 (sv2205014) thấy 113/116 TC, GPA 2,34, nợ IT104. Phiếu của sinh viên này bị yêu cầu học lại.

## Dữ liệu trên máy chủ
- **Mục 1 và 2:** đã nạp ngày 27/11 và 02/12.
  - Trước mỗi lần nạp đều đã kiểm tra: không ai sửa tay dữ liệu giả lập kể từ lần nạp trước.
  - Sau khi nạp, đối chiếu với `utils/transcript.js`: 0 phiếu lệch, 0 GPA hồ sơ lệch.
  - Bản sao lưu trước khi nạp: `~/loadtest/backup-truoc-go-diem-ck-2026-11-27.db`, `~/loadtest/backup-truoc-bang-diem-toan-khoa-2026-12-02.db`.
- **Mục 3:** người dùng nạp ngày 02/12 (200 sinh viên, 187 phiếu). Trước đó đã chạy thử trên bản sao CSDL máy chủ, đối chiếu với `utils/transcript.js` khớp toàn bộ.
- **Giao diện:** cần gộp PR rồi chạy `deploy.sh`. Trước khi cài bản web mới, trang Học phí còn tính học phí cả học phần đã học của khóa 2022-2026.

## Giới hạn
- Môn chưa đạt mới có khoản học phí học lại. Sinh viên chưa được xếp vào lớp học phần đang mở, nên chưa có điểm học lại, và trang Bảng điểm chưa tính các môn này vào "TC đang học".
- Nợ học phí kỳ trước được tính theo đơn giá hiện hành.
- Học phần đã kết thúc chỉ có ba điểm thành phần (chuyên cần, giữa kỳ, cuối kỳ), không có từng bài tập.
- Tài khoản demo `student` không có khóa, không có môn, nên không có bảng điểm.
