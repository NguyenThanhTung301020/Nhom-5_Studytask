# 09 – Trang Tổng quan (Dashboard) hiển thị theo vai trò

Việc ngoài kế hoạch tuần 9 (02/12/2026).

## Vấn đề
Dashboard viết từ đầu nên chỉ có thống kê sơ bộ (môn, deadline, bài tập) và nhận đúng ba danh sách đó từ `app.js`. Hệ thống nay có thêm lịch học và thi, trắc nghiệm, học phí, xét tốt nghiệp, khóa luận, tin tức… nhưng không mục nào lên Dashboard. Phòng Tài chính (không có môn, không có deadline) mở trang ra chỉ thấy các thẻ số 0.

## Cách sửa
- `utils/dashboard.js` (mới): phần tính toán thuần logic, có test trong `tests/logic.test.mjs` (nhóm "Dashboard theo vai trò"). Có bảng `DASH_BLOCKS` (khối nào cho vai trò nào) và `collectionsFor` (collection nào được đọc thêm).
- `pages/Dashboard.js`: vẽ lại theo vai trò. `app.js` truyền thêm `user`, `allSubjects`, `schedule`, `exams`, `quizzes`, `submissions`, `news`, `allUsers`, `chatUnread`; lịch học và lịch thi đã lọc theo lớp học phần như các trang khác.
- Dữ liệu cần tải thêm (học phí, phiếu tốt nghiệp, khóa luận, CTĐT) lấy qua `/api/doc`; lỗi collection nào chỉ báo trong khối dùng collection đó, các khối khác vẫn hiện.
- Dashboard của Tài chính và Admin dùng danh sách tài khoản của `app.js`; khi tải danh sách lỗi thì có cảnh báo "Tải lại" như các trang quản lý khác.

## Nội dung từng vai trò
| Vai trò | Khối trên Dashboard |
|---|---|
| Sinh viên | Tiến độ bài tập và deadline; lịch học 7 ngày; lịch thi 14 ngày; trắc nghiệm đang mở chưa làm; học phí của mình (còn nợ, hạn, nhắc nợ); trạng thái phiếu xét tốt nghiệp; tin tức; lối tắt; deadline sắp tới; bài tập cần làm |
| Giáo viên | Thẻ (môn phụ trách, buổi dạy hôm nay, trắc nghiệm đang mở, deadline quá hạn); lịch dạy; lịch thi; bài tập và đề đang mở; thông báo môn; tin tức; lối tắt; deadline sắp tới |
| Phòng Đào tạo | Thẻ (môn đang mở, phiếu chờ duyệt, lịch thi 14 ngày, CTĐT chưa đạt); phiếu xét tốt nghiệp chờ duyệt; lịch thi; CTĐT còn thiếu môn bắt buộc; khóa luận mới; tin tức; lối tắt |
| Phòng Tài chính | Phải thu, đã thu, còn nợ, số quá hạn; cảnh báo chưa đặt đơn giá hoặc hạn nộp; sinh viên nợ nhiều nhất; khóa luận mới; tin tức; lối tắt |
| Admin | Số tài khoản theo vai trò, số môn; tóm tắt học phí; phiếu tốt nghiệp chờ duyệt; khóa luận mới; tin tức; lối tắt |

## Phân quyền
Mỗi vai trò chỉ đọc collection mình được đọc theo `can()` ở `server/studytask_api.py`:
- Sinh viên chỉ đọc tài liệu `tuition/{uid}` và `graduationApps/{uid}` của chính mình, không đọc khóa luận hay CTĐT (có test: `collectionsFor`).
- Giáo viên không đọc học phí hay phiếu tốt nghiệp.
- Đào tạo không đọc học phí; Tài chính không đọc phiếu tốt nghiệp hay CTĐT.
- Không có lối tắt tới trang Hồ sơ SV-GV cho Admin (Admin không còn trang này ở nhánh `fix/tuan9-ngoai-ke-ho-so-sv-gv`).

## Giới hạn
- Số liệu học phí toàn trường tính ở trình duyệt từ danh sách tài khoản và `tuition`, giống trang Học phí; với số lượng rất lớn sẽ chậm hơn một chút so với một điểm cuối tổng hợp ở máy chủ.
- Tin tức đọc từ dữ liệu chung đã có sẵn trong `app.js`, không tải thêm.

## Kiểm tra
- `npm run test:logic`, `npx eslint`, `npx vite build` và các `tests/server/*.py` trong CI đều đạt.
- Chạy cục bộ (vite + `studytask_api.py` với dữ liệu tạm từ `scripts/seed_curriculum.py --staff` và `scripts/seed_semester.py`, 982 sinh viên, đơn giá học phí đặt thử): đăng nhập từng vai trò (sinh viên, giáo viên, `daotao01`, `taichinh01`, `admin01`), các khối hiện đúng số liệu.
- Khổ 375 px: không cuộn ngang ở cả 5 vai trò; số tiền trong thẻ rút gọn ("7,49 tỷ"), số đầy đủ ở chú thích.
