# Nhật ký sử dụng AI – Tuần 11 (14/12 – 19/12/2026)

- **Công cụ:** Claude Code (Anthropic), ứng dụng máy tính (Windows).
- **Model:** Claude Opus 5.5 (`claude-opus-5-5`).
- **Người sử dụng:** Nguyễn Thanh Tùng (ghi đến 14/12/2026). Thành viên khác bổ sung phần của mình vào tệp này.
- **Nhãn commit:** commit có AI tham gia ghi `[AI]` ở đầu tiêu đề và có dòng `Co-Authored-By`.
- **Cột "Prompt chính":** câu trong ngoặc kép là lời nhắn nguyên văn của sinh viên. Prompt dài được rút gọn bằng `...`.

## 1. Việc trong kế hoạch tuần 11 có dùng AI

| Việc | Người dùng | Prompt chính (nguyên văn) | AI tạo ra | Sinh viên kiểm tra / tự làm | Minh chứng |
|---|---|---|---|---|---|
| Việc 1: máy chủ kiểm tra cấu trúc, kiểu dữ liệu khi ghi deadline, bài tập, tài liệu, lịch học, điểm nhập tay ([Bảng 2] mục 8, [D3] mục 5) | Nguyễn Thanh Tùng | "hãy cập nhật mới nhất mới nhất từ github đến đường dẫn này ..."; "Bạn là kỹ sư Backend cấp cao, đang hỗ trợ phát triển dự án StudyTask. ... Công việc: Tuần 11 – Việc 1. Nội dung: Kiểm tra cấu trúc và kiểu dữ liệu ở máy chủ khi ghi deadline, bài tập, tài liệu, lịch học và điểm nhập tay. ... Không tự suy đoán cấu trúc dữ liệu. Nếu chưa xác định được quy tắc nghiệp vụ, hãy ghi rõ để tôi kiểm tra. ... Không được đánh dấu hoàn thành nếu chưa có kiểm thử chứng minh."; chọn "Cài bằng winget (Khuyên dùng)", "Cài gh bằng winget (Khuyên dùng)", "Đồng ý tải cả 3 (Khuyên dùng)" (14/12) | Cập nhật thư mục dự án lên `master` mới nhất (cất bản nháp cũ bằng `git stash`). Đọc `can()`, các form nhập ở giao diện, script nạp dữ liệu để rút ra cấu trúc 5 nhóm dữ liệu; đối chiếu với bản sao CSDL từ bản sao lưu máy chủ 10/12 (chỉ đọc trên máy). Viết `guard_shared_data()` trong `server/studytask_api.py`, bộ kiểm thử `tests/server/test_shared_validation.py` (29 bài, 146 ca con), bổ sung trường bắt buộc cho dữ liệu mẫu của 3 bộ kiểm thử cũ, thêm bước CI; viết [sửa lỗi 22](../sua-loi/22-kiem-tra-cau-truc-du-lieu-ghi.md), cập nhật [Bảng 2] mục 8, [D3] mục 5, `server/README.md`. Tải Python 3.12, Node 24, GitHub CLI bản zip chính thức (winget trên máy bị lỗi) để chạy kiểm thử trên máy | Chọn cách cài công cụ; đọc và duyệt quy tắc kiểm tra, các giới hạn cần xác nhận ở mục "Giới hạn" của sửa lỗi 22; duyệt trước khi đẩy và mở PR | `053a008`; [PR #153](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/153) |

## 2. Việc ngoài kế hoạch hoặc hỗ trợ có dùng AI

Không có.

## 3. Commit có AI tham gia

### Nguyễn Thanh Tùng

| Model | Commit | PR | Việc | Người duyệt và gộp |
|---|---|---|---|---|
| Opus 5.5 | `053a008` | #153 | Việc 1 | Chưa gộp |

## 4. Sai sót của AI phát hiện trong tuần

### Nguyễn Thanh Tùng

- Bản đầu của phần kiểm tra bắt buộc mọi deadline, bài tập, tài liệu, lịch học phải có `subjectId`. Chạy lại bộ kiểm thử cũ thì `test_teacher_shared.py` báo lỗi ở ca "GV sửa deadline chung (không có subjectId)": máy chủ đã có quy tắc mục chung không gắn môn. Đã sửa thành không bắt buộc, có thì phải là môn đang có.
- Lệnh giải nén công cụ dùng `unzip` (máy không có) và nối lệnh xóa tệp zip bằng `;`, nên tệp zip bị xóa dù giải nén lỗi; phải tải lại rồi giải nén bằng PowerShell.
- Chạy kiểm thử máy chủ trên Windows lần đầu: phần lớn bộ kiểm thử báo lỗi kết nối vì API con không chạy ở chế độ UTF-8. Không phải lỗi mã; chạy với `PYTHONUTF8=1` thì đạt.

[Bảng 2]: ../phan-tich/01-nhan-xet-gvhd-gvpb.md
[D3]: ../phan-tich/03-giu-bo-sua-them.md
