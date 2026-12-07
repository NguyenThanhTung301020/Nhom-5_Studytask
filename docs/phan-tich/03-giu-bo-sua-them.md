# Bảng 6. Quyết định Giữ / Bỏ / Sửa / Thêm tính năng (tuần 1)

Người thực hiện: cả nhóm. Dùng cho mục công việc số 8 của báo cáo tuần 1.

Nguyên tắc:
- Không viết lại từ đầu; giữ các module lõi đã chạy ổn, xây dựng lại theo từng phần.
- Mỗi thay đổi đều truy được về một nhận xét của giảng viên, góp ý người dùng thử hoặc tiêu chí chấm điểm.
- Thứ tự ưu tiên: bảo mật, đúng nghiệp vụ, chất lượng mã và kiểm thử, rồi mới đến tính năng mới.
- Tính năng mới được phát triển ở môi trường riêng, không chạy chung với hệ thống đang vận hành (xem file môi trường, mục D4 trong báo cáo).

Mã V1–V7 là 7 vấn đề rà soát ở mục 3 của báo cáo tuần 1.

Cập nhật tuần 4 (01/11/2026): điều chỉnh cột "Tuần" của các mục 1, 3, 4, 5, 6, 9, 11 theo đề xuất ở mục 3.4 báo cáo tuần 3 – dồn các mục Bỏ/Sửa liên quan tới mật khẩu sang tuần 5, dời mục 9 sau tuần 5.

**Cập nhật tuần 6 (10/11/2026), theo hệ thống chạy trên máy chủ riêng ([D06](../thiet-ke/06-chuyen-firebase-sang-may-chu-rieng.md)):**
- Các mục nhắc Firestore, Security Rules, Cloud Functions, Admin SDK, Firebase Storage nay được hiểu là phần tương ứng trong API Python (`server/studytask_api.py`, hàm `can()`) và SQLite. Mục 1 và 4 đã xong ([PR26], [PR34]); mục 11 (backend) đã thay bằng API Python; mục 15 (nộp tệp) đã làm sớm, tệp nộp chỉ người nộp và nhân viên tải được ([PR39]).
- **Mục 7: nhóm chọn phân quyền đọc theo môn ở máy chủ, không tách `sharedData/global` thành collection theo môn.** Lý do: giới hạn 1 MB của Firestore không còn (SQLite); mục tiêu còn lại là phân quyền đọc theo môn, đạt được bằng lọc ở máy chủ mà không phải đổi giao diện hay chuyển dữ liệu thật (giảm rủi ro mất dữ liệu). Dữ liệu lưu không đổi; chỉ bản trả về cho sinh viên được lọc. Giáo viên, Admin, Đào tạo và Tài chính vẫn nhận đầy đủ vì giao diện tải rồi ghi ngược cả danh sách. Điểm nhập tay (`grades`) trước đây mọi sinh viên đọc được; nay chỉ còn phần của chính mình.
- **Mục 13 (kiểm thử tự động) mở rộng:** ngoài rules/Vitest/Playwright dự kiến, nhóm dùng kiểm thử động trên API thật (`tests/server/`, chạy trong CI) và `tests/server/smoke_live.py` để kiểm tra hệ thống đang chạy; thay cho phần lớn kiểm thử thủ công.

| # | Tính năng / thành phần | Quyết định | Lý do | Căn cứ | Tuần |
|---|---|---|---|---|---|
| | **BỎ** | | | | |
| 1 | Lưu mật khẩu trong Firestore; cột "Mật khẩu" và chức năng Admin tự nhập mật khẩu mới cho người khác | Bỏ | Lỗ hổng V1; không được lưu mật khẩu dạng văn bản thuần. Thay bằng Cloud Function + Admin SDK hoặc email đặt lại mật khẩu | GVPB | 4 (vá tạm), 5 (bỏ hẳn) |
| 2 | Tiện ích Giải trí, Dịch thuật (chỉ mở Google Translate), Máy tính bỏ túi | Bỏ | Ngoài nghiệp vụ quản lý học tập, không tạo giá trị riêng; máy tính dùng Function() (V7). Thu gọn để tập trung vào nghiệp vụ lõi. **Đã làm tuần 7**: bỏ 3 tiện ích khỏi `pages/Tools.js`, còn Pomodoro, Quy đổi điểm, ghi chú nhanh; kiểm thử `tests/logic.test.mjs` | GVHD (tính khả thi) | 7 |
| 3 | Tự nạp dữ liệu mẫu vào Firestore và chế độ demo trên bản đang chạy | Bỏ | Dữ liệu mẫu lẫn vào dữ liệu thật (V6). Dữ liệu mẫu chỉ còn dùng qua script seed trên môi trường dev/Emulator | Nhóm rà soát | 5 |
| 4 | Instance Firebase phụ để tạo tài khoản và đổi mật khẩu bằng đăng nhập ngầm | Bỏ | Phụ thuộc vào mật khẩu lưu trữ; thay bằng Admin SDK chạy ở máy chủ | GVPB | 5 |
| | **SỬA** | | | | |
| 5 | Quyền truy cập dữ liệu (dự kiến Firestore Security Rules; nay là hàm `can()` trên máy chủ riêng) | Sửa | Chặn người dùng tự sửa role, subjectIds, expiresAt (V2); giới hạn đọc activities (V4); kiểm tra trường, kiểu dữ liệu khi ghi. **Đã làm trên máy chủ riêng:** người dùng chỉ tự sửa được họ tên và số điện thoại (sinh viên, giáo viên chỉ sửa được số điện thoại), không đổi được vai trò, môn học hay hạn tài khoản; `activities` chỉ chủ tài khoản, Admin và giáo viên dạy sinh viên đó đọc được; kiểm thử `tests/server/test_profile_lock.py`, `tests/server/test_activities.py` (chạy trong CI) | GVPB; nhóm rà soát | 4–5 |
| 6 | Trắc nghiệm | Sửa | Tách đáp án ra bảng `quizKeys` chỉ Admin và giáo viên dạy môn nhận lại; máy chủ API Python chấm điểm và ghi `quizResults` (V3, V4). **Đã cài đặt tuần 6**, xem [D05](../thiet-ke/05-trac-nghiem-tach-dap-an-cham-diem-may-chu.md) mục 0 | GVHD (tính khả thi); nhóm rà soát | 5–6 |
| 7 | Cấu trúc dữ liệu sharedData/global | Sửa | Phân quyền đọc theo môn học: máy chủ chỉ trả cho sinh viên bài tập, tài liệu, lịch học, lịch thi, deadline, đề trắc nghiệm của môn mình học và điểm của chính mình. **Không tách collection** (xem "Cập nhật tuần 6" ở trên). Đã cài đặt tuần 6, kiểm thử `tests/server/test_shared_scope.py` | GVPB | 6 |
| 8 | Cách tính điểm trung bình môn | Sửa | Cho giáo viên cấu hình trọng số trắc nghiệm / bài tập / chuyên cần theo quy chế. **Đã cài đặt sớm** (`pages/GradingPolicy.js`, `utils/grading.js`): trọng số do Phòng Đào tạo đặt theo quy chế([thiết kế 02](../thiet-ke/02-quy-che-tinh-diem.md)), giáo viên chọn cột tính điểm (`gradingColumns`); kiểm thử `tests/logic.test.mjs` | GVPB | 7 |
| 9 | Nền tảng front-end (React UMD qua CDN, không JSX) | Sửa | Chuyển sang Vite + JSX + ESLint để có bước build tối ưu, cải thiện LCP 2,9 s và Lighthouse 72/100. **Tuần 9, đã làm, đã cài lên máy chủ (01/12/2026):** theo đúng thứ tự thầy đồng ý, ESLint vào CI trước ([PR103]), rồi Vite và JSX ([PR104]); CI (`test`, `server-tests`, `PR guard`) xanh ở cả hai PR, `test:logic` đạt, nên bật Vite; không phát sinh lỗi buộc phải giữ nền cũ. Vite dựng bản production, React lấy từ gói npm thay cho hai tệp UMD trên unpkg. Máy chủ không có Node, nên giao diện được dựng ở máy cá nhân rồi cài bằng `deploy.sh --prebuilt`; từ 01/12 đã cài 7 lần, bản hiện tại là `5d1208c`, `smoke_live.py` 18/18. **JSX:** mới chuyển 5 tệp, còn 41 tệp giữ `createElement`; chuyển dần khi sửa tới, **không chuyển hàng loạt trong đợt này** (chuyển hàng loạt dễ đổi hành vi, thời gian còn lại ít, thầy yêu cầu hạn chế phát sinh). **Tuần 10, đã đo lại (07/12/2026, Lighthouse 13.7.0, trang đăng nhập, trung vị 3 lần):** di động 89/100, LCP 3,46 s; máy tính 99/100, LCP 0,77 s. So với số cũ (LCP 2,9 s, 72/100; không rõ điều kiện đo): điểm cao hơn, LCP di động chưa cải thiện ([chi tiết](../kiem-thu/kiem-thu-lighthouse-tuan-10.md)). Minh chứng: [kiểm thử ESLint](../kiem-thu/kiem-thu-eslint-tuan-9.md), [kiểm thử Vite, JSX](../kiem-thu/kiem-thu-vite-jsx-tuan-9.md) | GVPB | 9 |
| 10 | Liên hệ hỗ trợ | Sửa | Chuyển tin nhắn vào collection riêng (supportTickets) để Quản trị viên xem và phản hồi (V5). **Đã cài đặt sớm** dưới dạng chat hỗ trợ trên máy chủ riêng (bảng `chat`, `/api/chat/*`) thay cho `supportTickets` vì đã bỏ Firestore; kiểm thử `tests/server/test_account.py` | Nhóm rà soát | 7 |
| | **THÊM** | | | | |
| 11 | Backend (dự kiến Cloud Functions; nay là API Python `server/studytask_api.py`): quản lý tài khoản, vai trò, chấm trắc nghiệm | Thêm | Đưa nghiệp vụ nhạy cảm ra khỏi trình duyệt; bổ sung phần thiết kế, lập trình backend. **Đã làm:** vai trò lưu trong CSDL máy chủ, không custom claims; mật khẩu băm PBKDF2; chấm trắc nghiệm ở `POST /api/quiz/{id}/submit`, xem [D05](../thiet-ke/05-trac-nghiem-tach-dap-an-cham-diem-may-chu.md) | GVPB | 4 (bản thử), 5 (hoàn thiện) |
| 12 | Git/GitHub, quy ước nhánh và commit; CI/CD bằng GitHub Actions | Thêm | Chứng minh quá trình làm việc, đối chiếu nhật ký AI, tự động kiểm thử và triển khai | GVHD (dùng AI); TC2 CI/CD | 2, 5 |
| 13 | Kiểm thử tự động: rules unit test, Vitest, Playwright | Thêm | Thay thế kiểm thử thủ công; chạy trong CI | GVPB; TC2 | 2, 10 |
| 14 | Nhập danh sách lớp từ tệp CSV/Excel | Thêm | Giáo viên đưa lớp thật vào hệ thống nhanh, không phải tạo từng tài khoản – điều kiện để áp dụng thực tế. **Đã làm ở tuần 8**: Chỉ Admin và Phòng Đào tạo được nhập. giáo viên chỉ xem (GVHD đồng ý, tránh tạo trùng hoặc sai tài khoản sinh viên); nhận tệp CSV UTF-8 hoặc dán từ Excel, cột mssv, ho_ten, lop, khoa (dạng 2024-2028 như dữ liệu hiện có); tên đăng nhập sv + mãSV, mật khẩu ban đầu ngẫu nhiên; trùng tài khoản thì bỏ qua, không ghi đè; tối đa 500 dòng mỗi lần. **Tuần 9: không đọc thẳng tệp .xlsx trong đợt này**, xem [đánh giá khả thi](05-danh-gia-kha-thi-doc-xlsx.md) | GVHD (tính khả thi) | 8, 9 |
| 15 | Nộp tệp trực tiếp (lưu trên máy chủ riêng, thay Firebase Storage) | Thêm | Không phụ thuộc liên kết Google Drive/OneDrive. **Đã làm sớm (tuần 5–6), rà lại ở tuần 8**: lưu tệp trên máy chủ riêng thay Firebase Storage (`POST /api/upload`); sinh viên chỉ nộp đúng định dạng giáo viên chọn, tối đa 15 MB, kiểm tra nội dung tệp; chỉ người nộp và nhân viên tải lại được ([PR39]); kiểm thử `tests/server/test_submit.sh` 18 ca trong CI. Minh chứng: [rà soát mục 15, 16](../kiem-thu/ra-soat-d3-muc-15-16-tuan-8.md) | GVPB; người dùng thử | 8 |
| 16 | Xem lịch theo tháng | Thêm | 2/5 người dùng thử nghiệm đề nghị. **Đã làm sớm (tuần 3, [PR9]), rà lại ở tuần 8**: trang `pages/MonthCalendar.js` cho mọi vai trò; tuần 8 dùng chung cách tính buổi học với thời khóa biểu theo tuần, bỏ hàng thừa ở tháng chỉ có 4 tuần, thêm 4 ca kiểm thử `tests/logic.test.mjs`. Minh chứng: [rà soát mục 15, 16](../kiem-thu/ra-soat-d3-muc-15-16-tuan-8.md) | Người dùng thử | 8 |
| 17 | PWA và thông báo đẩy nhắc deadline | Thêm | 3/5 người dùng thử nghiệm đề nghị; nhắc việc khi không mở ứng dụng | Người dùng thử; GVPB | 9 |
| 18 | Thử nghiệm với lớp thật và đo KPI | Thêm | Chứng minh tính khả thi bằng số liệu thực tế | GVHD; TC1, TC2 | 11 |
| | **GIỮ** | | | | |
| 19 | Dashboard, Môn học, Bài tập, Tài liệu, Deadline, Trắc nghiệm, Lịch học – Lịch thi, Thống kê, Bảng điểm, Quản lý lớp, Quản trị, Hồ sơ, Thông báo trong ứng dụng | Giữ | Là nghiệp vụ lõi, cả hai giảng viên ghi nhận "đầy đủ chức năng"; sẽ chỉnh theo các mục Sửa ở trên | GVHD, GVPB (ưu điểm) | – |
| 20 | Thư viện số, Tin tức, Biểu mẫu, Pomodoro, Quy đổi điểm, Ghi chú nhanh, tùy chỉnh giao diện, chế độ tối | Giữ | Chi phí bảo trì thấp, hỗ trợ trực tiếp việc học; không mở rộng thêm trong đợt này | Nhóm đánh giá | – |
| 21 | RBAC hai lớp; offline-first với cờ dataReady | Giữ | Được GVPB đánh giá là điểm mạnh kỹ thuật; tiếp tục củng cố bằng rules test | GVPB (ưu điểm) | – |

[PR9]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/9
[PR26]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/26
[PR34]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/34
[PR39]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/39
[PR103]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/103
[PR104]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/104
