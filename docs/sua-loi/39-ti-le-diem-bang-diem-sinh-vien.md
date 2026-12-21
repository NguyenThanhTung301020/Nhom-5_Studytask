# 39. Bảng điểm sinh viên tính tỉ lệ và điểm tổng kết khác Bảng điểm giáo viên

Phát hiện khi thử web thật (việc 5 tuần 12, 20/12/2026). Nhánh `fix/bang-diem-ti-le-khop`, cắt từ `origin/master` ad06e2c (sau PR #183). Số 38 đã dùng ở PR #184.

## Vấn đề

Môn GEN101: Quy chế điểm và Bảng điểm giáo viên ghi Bài tập 35%, Giữa kỳ 11%; Bảng điểm của sinh viên ghi 25% và 21%.

## Nguyên nhân

`gradeBreakdown` (`utils/graduationAudit.js`) chỉ giữ các cột đã có điểm trong bảng điểm, nên quy chế tự động tính tỉ lệ theo ít cột hơn. Với bộ L3: 4 cột cho 25/21, từ 6 cột cho 35/11.

Đối chiếu mã còn thấy ba chỗ lệch cùng loại:

- Bảng điểm sinh viên và Xét tốt nghiệp không đọc điểm trắc nghiệm chính thức (`quizResults`), chỉ có điểm giáo viên sửa tay.
- Bài đã nộp nhưng chưa chấm, ở cột tính vào chuyên cần, không được tính là đã làm.
- Giáo viên nhận cả đề nháp nên đếm nhiều cột hơn sinh viên và Đào tạo.

## Cách sửa

- `gradeBreakdown` dùng chung `myEvaluation` (`utils/studyTools.js`), cùng cách tính với Bảng điểm giáo viên: tỉ lệ theo mọi cột; cột chưa có điểm không vào trung bình bài tập (không tính là 0); điểm sửa tay được ưu tiên.
- `utils/gradeEvents.js` (mới): tải điểm trắc nghiệm chính thức và lượt nộp bài cho Bảng điểm, Hồ sơ, Xét tốt nghiệp của sinh viên và trang đối chiếu của Đào tạo. Tải lỗi thì báo lỗi, không hiện điểm tính thiếu.
- `subjectColumns` (`utils/grading.js`): đề nháp không thành cột.
- **Đổi phân quyền ở máy chủ:** `GET /api/quiz/results` cho thêm Phòng Đào tạo đọc (chỉ điểm, không có câu trả lời). Đào tạo vốn đã đọc được điểm nhập tay của mọi sinh viên. Phòng Tài chính và sinh viên vẫn bị 403.
- `scripts/seed_semester.py` và `tests/server/transcript_check.mjs` tính theo cách mới.

## Thay đổi người dùng sẽ thấy

- Tỉ lệ, điểm tổng kết, GPA và tín chỉ tích lũy của sinh viên có thể đổi so với trước.
- Môn có tỉ lệ bài tập mà sinh viên chưa có điểm cột nào: trước đây vẫn ra điểm tổng kết (bỏ thành phần bài tập), nay là "chưa có điểm tổng kết", giống Bảng điểm giáo viên.
- Đề nháp không còn hiện trong danh sách cột ở trang Quy chế điểm; mở đề rồi mới chọn được.

## Giới hạn còn lại

Phòng Đào tạo không đọc được nhật ký hoạt động của sinh viên. Ở trang đối chiếu của Đào tạo, bài tập **đã nộp chưa chấm** thuộc cột chuyên cần chưa được tính là đã làm, nên điểm chuyên cần có thể thấp hơn Bảng điểm giáo viên cho đến khi bài được chấm.

## Kiểm thử (20/12/2026)

| Lệnh | Kết quả |
|---|---|
| `npm run lint` | sạch |
| `npm run test:logic` | đạt toàn bộ, có 5 ca mới cho lỗi này |
| `npm run build` | đạt |
| `tests/server/test_*.py` | đạt |

Kết quả thử trên web thật ở mục cuối.

## Khi cài

Khởi động lại API cùng lúc hoặc trước khi đưa giao diện mới lên. Máy chủ cũ trả 403 cho Đào tạo nên trang đối chiếu tốt nghiệp sẽ báo lỗi.

## Cài đặt và thử trên web thật (21/12/2026)

Cài `fe5aab4` (gồm PR #186) lên máy chủ lúc 07:28 UTC, API và giao diện lên cùng lúc.

| Thử môn GEN101 (chỉ xem, không lưu) | Chuyên cần / Bài tập / Giữa kỳ / Cuối kỳ |
|---|---|
| Bảng điểm sinh viên, `sv2610024` | 4 / 35 / 11 / 50 (trước khi sửa: 4 / 25 / 21 / 50) |
| Quy chế điểm, giáo viên `gvllct01` | 4 / 35 / 11 / 50 |
| Bảng điểm giáo viên, `gvllct01` | Giữa kỳ 11, Cuối kỳ 50 |

Chưa thử: đối chiếu điểm của cùng một sinh viên giữa hai phía (lớp giáo viên mở không có `sv2610024`); trang đối chiếu tốt nghiệp của Phòng Đào tạo.

![Tỉ lệ ở Bảng điểm sinh viên](../kiem-thu/anh/web-that-tuan-12/sv-04-ti-le-gen101-sau-sua.jpg)

![Quy chế điểm của giáo viên](../kiem-thu/anh/web-that-tuan-12/gv-06-quy-che-diem-gen101.jpg)
