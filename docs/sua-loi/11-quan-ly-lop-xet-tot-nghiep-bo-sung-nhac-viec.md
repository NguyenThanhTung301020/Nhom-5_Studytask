# 11. Quản lý lớp và xét tốt nghiệp: bổ sung tìm kiếm, đối chiếu điểm, nhắc việc

## Vấn đề (phản ánh của người dùng)

1. Trang **Quản lý lớp học** (Admin) hiện ít thông tin hơn trang **Hồ sơ sinh viên** của các vai trò khác (muốn xem chi tiết phải mở cửa sổ) và **không có thanh tìm kiếm** (chỉ có bộ lọc). Bảng quản trị tài khoản cũng vậy.
2. **Phiếu xét tốt nghiệp** (Đào tạo/Admin) không có chỗ để đối chiếu điểm từng môn ("nhập điểm") và không có cách nhắc sinh viên cập nhật.
3. **Trang đăng ký xét tốt nghiệp** (sinh viên) thiếu: chỗ cập nhật thông tin còn thiếu, chỗ cho biết liên hệ ai để học bổ sung hay hoàn thiện các mục còn thiếu.

Hướng đi theo yêu cầu: trang **nhắc việc và dẫn đường** (như trang Học phí), không đi sâu vào nghiệp vụ quản lý; việc cần xử lý thì chỉ đường link hoặc người có thẩm quyền (Đào tạo, Admin, Tài chính).

## Đã làm

### A. Quản lý lớp học / Quản lý tài khoản (Admin)
- Mặc định trang Quản lý lớp học mở ở chế độ **Tất cả sinh viên** (toàn bộ sinh viên trong phạm vi của người dùng, không phụ thuộc học phần); lọc theo lớp, khóa và tìm kiếm chỉ áp dụng khi người dùng chọn. Hai chế độ cũ (Theo dõi hoạt động theo học phần, Bảng điểm) vẫn còn ở nút bên cạnh.
- Tab **Theo sinh viên** của Quản lý lớp học: có ô tìm (tên, MSSV, lớp, khóa, email, SĐT, khoa, ngành; không phân biệt dấu), đếm `x/y sinh viên`, nút "Hiện thêm".
- Hàng hiện sẵn MSSV, lớp, khóa, SĐT, email. Bấm hàng để **mở rộng ngay tại chỗ** (thông tin liên hệ, học phần đang học, kết quả trắc nghiệm, bài tập và tài liệu), không mở cửa sổ.
- Danh sách tài khoản (Bảng quản trị) dùng cùng cách: tìm theo MSSV/lớp/email/SĐT, hiện thông tin sẵn, mở rộng tại chỗ. Nút thao tác trong hàng không làm hàng mở/đóng.
- Thông tin liên hệ lấy từ `fetchStudentContacts` (cùng nguồn trang Hồ sơ sinh viên), nên không lộ thêm dữ liệu cho vai trò khác.

### B. Chi tiết phiếu xét tốt nghiệp (Đào tạo / Admin)
- Bảng **Đối chiếu điểm từng môn** theo chương trình khung: điểm trong bảng điểm, ô **điểm đối chiếu** (lưu vào `waived[].score`; ≥ 4,0 đạt, thấp hơn là chưa đạt và thay cho điểm bảng điểm), nút "Miễn" (công nhận không điểm), lọc "Chỉ môn chưa đạt". Số tín chỉ đạt và danh sách môn thiếu tính lại ngay.
- Khối **Gửi nhắc sinh viên**: 4 mẫu nhắc, nội dung tự nhập, link hướng dẫn tùy chọn. Lưu vào `notices` (tối đa 50, chỉ Đào tạo/Admin ghi) và vào lịch sử thay đổi của phiếu.
- Thay đổi điểm đối chiếu được ghi vào lịch sử ("Môn công nhận / điểm đối chiếu: … → MATH1=7.5").

### C. Trang đăng ký xét tốt nghiệp (sinh viên)
- Khối **Nhắc từ Phòng Đào tạo** (5 nhắc mới nhất, kèm link hướng dẫn nếu có).
- Khối **Việc cần bổ sung (n)**: thiếu thông tin phiếu, thiếu/chưa khai tín chỉ, GPA thấp, thiếu tín chỉ so với khung, chuẩn đầu ra chưa có hoặc chưa có minh chứng, còn nợ học phí, ý kiến yêu cầu bổ sung của Đào tạo. Mỗi việc có hướng dẫn và nút đi đến trang liên quan (Liên hệ, Học phí).
- **Minh chứng ngay trong khối**: dán link, hoặc tải file nhẹ (PDF/JPG/PNG, tối đa 3 MB). File nặng hơn thì dùng link. Nút "Gửi bổ sung (nộp lại phiếu)".
- Khối **Cần hỗ trợ? Liên hệ đúng nơi**: Đào tạo (học bổ sung, tín chỉ, đối chiếu điểm, chuẩn đầu ra), Tài chính (học phí), Admin (tài khoản, hồ sơ sai); nút tới Liên hệ, Biểu mẫu, Học phí, Tin tức.
- **Chuông thông báo**: phiếu bị yêu cầu bổ sung và 3 nhắc mới nhất.

### D. Máy chủ và kiểm thử
- `server/studytask_api.py`: kiểm tra `waived[].score` (0–10), `notices` (độ dài, chỉ người có quyền ghi), `certEvidence` chỉ nhận link http(s) hoặc file của chính sinh viên; upload `?purpose=graduation` chỉ cho sinh viên, đuôi PDF/JPG/PNG, kiểm tra magic byte, giới hạn 3 MB và số file; file lưu thư mục `graduation`, chỉ **chủ file, Đào tạo, Admin** tải được (giáo viên không).
- `deploy/nginx-studytask.conf`: thêm `location ^~ /uploads/graduation/` chuyển về API.
- Test: `tests/logic.test.mjs` 253 test đạt (thêm 13 test cho điểm đối chiếu, `studentTodo`, minh chứng); `tests/server/test_graduation.py` mở rộng (điểm đối chiếu, nhắc, upload/tải file, phân quyền); eslint 0 lỗi; `vite build` thành công.
- Đã kiểm tra trên giao diện thật (admin01, sv2306020): tìm và mở rộng hàng, nhập điểm đối chiếu, gửi nhắc, chuông thông báo, nhắc trên trang sinh viên, dán link, tải file PDF, nộp lại phiếu, tải file qua API; 375 px không cuộn ngang.

## Giới hạn đã biết
- Điểm trắc nghiệm nằm trong nhật ký hoạt động của sinh viên mà Đào tạo không đọc được; bảng đối chiếu chỉ dùng các cột đã có điểm trong bảng điểm. Môn thiếu điểm thì Đào tạo nhập điểm đối chiếu.
- ~~File sinh viên đã tải nhưng sau đó gỡ hoặc thay không bị xóa khỏi ổ đĩa~~ **Đã sửa (tuần 12, việc 3), chưa cài lên máy chủ:** xóa khi sinh viên nộp lại phiếu; tệp tồn đọng dọn bằng lệnh `prune-graduation`. Xem [biên bản 38](38-phieu-xet-tot-nghiep-theo-ho-so-don-tep.md).
- Khi chạy `npm run dev`, đường `/uploads/graduation/…` không được Vite chuyển tiếp (nginx mới làm việc này); trong thử nghiệm cục bộ phải mở qua `/api/files/graduation/<tên file>`.

## Triển khai
Cần cập nhật cấu hình nginx (location `/uploads/graduation/`) cùng với bước `deploy.sh --prebuilt` thông thường; thiếu bước này thì link "File đã tải lên" trả về trang chủ thay vì file.
