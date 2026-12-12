# Nhật ký sử dụng AI – Tuần 10 (07/12 – 12/12/2026)

- **Công cụ:** Claude Code (Anthropic), ứng dụng máy tính (Windows).
- **Model:**
  - Claude Opus 5.5 (`claude-opus-5-5`): Nguyễn Thanh Tùng (11 phiên); Trần Đức Tùng (cả 5 phiên).
  - Claude Sonnet 5.5 (`claude-sonnet-5-5`): Trương Thanh Vui (cả 8 phiên); Nguyễn Thanh Tùng (1 phiên: cài Git).
- **Người sử dụng:** Nguyễn Thanh Tùng, Trần Đức Tùng, Trương Thanh Vui.
- **Thời gian:** ghi đến 11/12/2026. Gồm cả phần Trương Thanh Vui làm sáng 05/12, sau khi nộp báo cáo tuần 9.
- **Nhãn commit:** commit có AI tham gia ghi `[AI]` ở đầu tiêu đề và có dòng `Co-Authored-By`; các chỗ lệch nêu ở mục 3.
- **Cột "Prompt chính":** câu trong ngoặc kép là lời nhắn nguyên văn của sinh viên. Prompt dài được rút gọn bằng `...`. Giờ ghi theo giờ Việt Nam.

## 1. Việc trong kế hoạch tuần 10 có dùng AI

Số việc theo Phần 5 báo cáo tuần 9 (`docs/bao-cao-tuan/tuan-09.md`). Các dòng xếp theo số việc. Không ghi nhận dùng AI ở việc 5 (sơ đồ lớp, tuần tự, hoạt động; Trần Đức Tùng, commit `254d05d`, [PR #143](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/143)).

| Việc | Người dùng | Prompt chính (nguyên văn) | AI tạo ra | Sinh viên kiểm tra / tự làm | Minh chứng |
|---|---|---|---|---|---|
| Việc 1: kiểm thử đầu cuối bằng Playwright, chạy trong CI ([D3] mục 13) | Trần Đức Tùng | "hướng dẫn là việc 1 tuần 10"; "Để tôi tự làm"; "vậy tiếp tục hướng dẫn bước tiếp theo"; "hướng dẫn viết biên bản ..."; "kiểm tra kết quả"; "kiểm lần cuối các file việc 1 đã ổn chưa nếu ổn push dùm tôi" (07/12) | Soạn mã và hướng dẫn từng bước: API tạm có dữ liệu mẫu, cấu hình Playwright, 3 ca (đăng nhập, nộp bài, làm trắc nghiệm), job `e2e` trong CI; soạn nháp biên bản; chụp ảnh kết quả 3 ca; chỉ ra lỗi ESLint cần sửa; chỉnh khoảng trắng trong `ci.yml`, commit và push nhánh | Tự thêm mã, job CI, README, [D3] và biên bản vào dự án theo hướng dẫn; tự chạy `npm run test:e2e` (3/3 đạt); tự mở PR #135. Trương Thanh Vui duyệt và gộp (07/12) | `0929b18`, `622d60b`, `b79fbff`; [PR #135](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/135) |
| Việc 2: dọn kiểm thử Firestore không còn dùng ([D3] mục 5, 21) | Trần Đức Tùng | "Hướng dẫn làm việc 2 tuần 10"; "kiểm tra file tôi đã sửa"; "kiểm tra D03 tôi đã sửae"; "kiểm tra các file việc 2 tuần 10 lần cuối đã ổn chưa nếu ổn thì push lên dùm tôi"; "chuyển sửa lại thêm về việc 2 tuần 10 do có phần nhận xét của giáo viên hướng: bỏ kiểm thử rules Firestore, thay bằng bộ test máy chủ trong CI cùng vài ca Playwright luồng chính"; "Thêm test"; "hướng dẫn viết biên bản việc 2 tuần 10"; "Push dùm tôi" (07/12) | Hướng dẫn các bước dọn và rà lại sau mỗi lần sửa; sửa `ci.yml` và phần lớn README; viết `tests/server/test_module_roles.py` (37 ca), đưa các bộ kiểm thử máy chủ còn thiếu vào CI; cố ý làm sai quyền để chắc rằng ca kiểm thử bắt được lỗi, rồi khôi phục; cập nhật [Bảng 2], [D3] theo ý kiến của thầy; soạn nháp biên bản; commit và push lần đầu | Tự xóa 6 tệp Firestore, gỡ 3 gói npm; tự sửa `.gitignore`, một phần README, [D3]; tự dán và chỉnh biên bản, chụp ảnh CI; tự commit, push phần bổ sung; tự mở PR #137. Nguyễn Thanh Tùng duyệt và gộp (07/12) | `7708c0c`, `461e8b9`, `02b34e2`, `c5af27a` (không nhãn); [PR #137](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/137) |
| Việc 3: script triển khai PowerShell 5.1, cảnh báo ESLint, đo LCP và Lighthouse | Trương Thanh Vui | "Làm việc 3"; "Commit và đẩy"; "Tôi có thể đăng nhập ở đây . bạn hãy mở cửa sổ để chạy thử"; "Đo LCP và Lighthouse"; "Tải và đo" (07/12) | Script gửi lệnh bằng tệp `.sh` để PowerShell 5.1 không làm rơi dấu ngoặc kép. ESLint từ 41 cảnh báo còn 1 (10 bỏ mã thừa, 17 sửa phụ thuộc hook, 13 tắt tại dòng kèm lý do). Biên bản 15. Đo web thật: Lighthouse 89 (di động), 99 (máy tính); LCP di động 3,46 s (số cũ 2,9 s không ghi điều kiện đo nên chỉ để tham khảo), máy tính 0,77 s | Tự chạy script lần đầu trên máy cá nhân (cài `10786d4` đạt); tự đăng nhập web thật để AI thử 17 trang và chat; cho phép tải Lighthouse. AI không nhập mật khẩu thay. Trần Đức Tùng duyệt và gộp cả hai PR (07/12) | 24 commit `657f235` … `6dcbce0`; [PR #133](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/133); `fe190aa`, `b63577b`; [PR #134](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/134) |
| Việc 4: nguyên nhân lỗi 403 `GET sharedData/global` | Trương Thanh Vui | "cập nhật mã của github và server giúp tôi . và làm 2 việc trong ảnh" (kèm 2 ảnh chụp bảng việc); "việc tạo PR sẽ được làm khi tôi yêu cầu" (05/12, mở PR 07/12) | Đọc nhật ký nginx (nhật ký API không ghi người dùng). Kết quả: 12 lượt 403 từ 30/11 (kế hoạch ghi 10); 10 lượt do script kiểm thử, 2 lượt do điện thoại mất phiên ngày 03/12; không phải lỗi mã nên không có PR sửa. Ghi vào báo cáo 01 mục 8.4h kèm bằng chứng và `SHA256SUMS` | Chạy lệnh trên máy chủ. Nguyễn Thanh Tùng duyệt và gộp (07/12) | `15f83ca`, `a1fee7b`; [PR #132](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/132) |
| Việc 6: đóng mốc T+30, RSS của API | Trương Thanh Vui | "Trong phân công tuần 10 ( file báo cáo tuần 9 ) có 2 mục bao gồm Đóng mốc T+30 ( báo cáo 01 mục 8.6 ) ..." (10/12) | Đóng mốc T+30: 2/5 điều kiện đạt (4, 5), chưa đủ kết luận ổn định. Đo RSS API: 93 MB lên 146 MB, đỉnh 172 MB trong 2,5 giờ; điều kiện 3 chưa đạt. Ghi rõ không đo được "sau vài ngày không triển khai" vì API vừa khởi động lại 09/12 | Chạy lệnh đo trên máy chủ; cung cấp ảnh UptimeRobot. Nguyễn Thanh Tùng duyệt và gộp (10/12) | `2ef8909`, `f6425e7`; [PR #147](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/147) |
| Việc 7: cập nhật [D3] mục 17 (PWA), ảnh thử trên điện thoại | Nguyễn Thanh Tùng | "VIỆC 7: CẬP NHẬT D3 MỤC 17 (PWA) ... KHÔNG lập trình lại, KHÔNG thay đổi chức năng đã hoàn thành. ..."; "hãy hướng dẫn chi tiết Phần còn thiếu của mục 17 là ảnh thử PWA trên điện thoại thật. ..."; "tôi đã làm đến bước ... hãy thực hiện, hướng dẫn tôi làm những bước tiếp theo. Bỏ qua bước 2 vì tôi không có máy iPhone"; "Đồng ý, push" (09/12) | Đọc mã PWA để xác nhận kết quả; sửa dòng 17 của [D3]: PWA tối thiểu đã làm ở tuần 9, thông báo đẩy chưa làm. Kiểm tra web thật đã có bản PWA; hướng dẫn từng bước trên Android; điền bảng 6.3 biên bản `kiem-thu-pwa-toi-thieu.md` (3 dòng Android Đạt, 3 dòng iPhone Chưa thử); chọn 6 ảnh, bỏ ảnh có thông tin cá nhân; gộp `master`, xử lý xung đột ở [D3]; mở PR #142 | Tự thử trên Samsung Galaxy A55 5G, chụp ảnh, tạo rồi xóa deadline thử; duyệt nội dung trước mỗi lần đẩy; tự mở PR #140. Trần Đức Tùng duyệt và gộp PR #140 (09/12); Trương Thanh Vui duyệt và gộp PR #142 (09/12) | `7d09c8c`; [PR #140](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/140); `c7a1571`, `02ab140`; [PR #142](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/142) |
| Việc 8: thử nghiệm nhóm sinh viên, đo KPI ([D3] mục 18), **đạt một phần** | Nguyễn Thanh Tùng | "VIỆC 8: THỬ NGHIỆM NHÓM SINH VIÊN VÀ ĐO KPI ... Không tự bịa ngưỡng KPI hoặc kết quả đạt/chưa đạt. ..."; "tôi xác nhận phương án này. Hãy hoàn thành, hướng dẫn tôi hoàn thành tiếp phần công việc này" (09/12); "Do hiện tại tôi không thể mời người dùng trực tiếp nên bạn hãy tạo bộ mô phỏng trên máy này . tôi sẽ nhập tài khoản và password ..." (kèm tệp khảo sát); "Còn N7 và N9 thực hiện luôn . Ngoài ra việc phát hiện lổi cũng thực hiện sửa sau khi hoàn thành N7-N9"; "Điền và đẩy PR" (10/12) | Kế hoạch 9 nhiệm vụ (N1–N9) và các KPI có công thức, tách KPI lấy từ tài liệu với KPI đề xuất; hướng dẫn và biên bản để trống số liệu (PR #141). Nhập khảo sát ngày 26/11: 12 lượt (11 sinh viên, 1 giảng viên), sinh viên chấm giao diện 4,36, dễ dùng 4,27, tốc độ 4,55, phù hợp dùng thật 3,91. Mô phỏng nhiệm vụ trên web thật, ghi rõ không phải dữ liệu sinh viên và không tính KPI; tìm ra các lỗi sửa ở PR #144. Ghi [D3] mục 18 đạt một phần, KPI thao tác chưa đo (PR #146) | Tự đăng nhập các tài khoản, tự nộp tệp thử (AI không nhập mật khẩu); cung cấp khảo sát và 8 ảnh thành viên nhóm chạy thử; chốt phạm vi; tự mở PR #146. Trần Đức Tùng duyệt và gộp cả hai PR (09/12, 10/12) | `8c494bb`; [PR #141](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/141); `43234a7`; [PR #146](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/146) |
| Việc 10: tình trạng [D3] mục 3, 4, 12 và cột Tình trạng [Bảng 2] | Nguyễn Thanh Tùng | "VIỆC 10: CẬP NHẬT TÌNH TRẠNG D3 VÀ BẢNG 2 ... Không ghi đã làm nếu chưa có bằng chứng. ..."; "vậy giờ phải mở PR mới làm tiếp công việc đúng không?"; "đồng ý" (10/12) | [D3]: mục 3, 4 đã làm tuần 5; mục 12 đạt một phần vì máy chủ không có Node, vẫn cài thủ công. [Bảng 2]: 11 nhận xét gồm 4 xong, 6 đạt một phần, 1 đang thực hiện. Phát hiện phiên sinh viên đọc được 1.231 tài khoản, dẫn tới PR #148; gộp `master`; mở PR | Đọc bảng tóm tắt, duyệt đẩy và mở PR. Trần Đức Tùng duyệt và gộp (10/12) | `ed58df2`, `d746f90`, `bf2f747`; [PR #149](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/149) |
| Việc 11: tài liệu kiến trúc tổng quan và phân công module | Nguyễn Thanh Tùng | "VIỆC 11: TÀI LIỆU KIẾN TRÚC TỔNG QUAN VÀ PHÂN CÔNG MODULE ..."; "Push và mở PR" (10/12) | `docs/thiet-ke/08-kien-truc-tong-quan-va-phan-cong-module.md`: 14 mục, 2 sơ đồ Mermaid, 16 module, 80 tệp giao diện đều có module; kiểm tra 50 liên kết; mở PR, thấy sơ đồ quá cao trên GitHub nên thu gọn | Duyệt đẩy và mở PR. Trần Đức Tùng duyệt và gộp (10/12). Phân công module còn là đề xuất, chờ ba thành viên xác nhận | `71d4b8e`, `ac5c686`; [PR #150](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/150) |
| Việc 12: chỉ số SMART 193 và cảnh báo `smartd` | Trương Thanh Vui | cùng lời nhắn với việc 6; "Đo SMART cần chạy chuyên sâu về sức khỏe máy chủ luôn không" (10/12) | Chỉ số 193: 36.293 (03/12) lên 48.987 (10/12), khoảng 77 lần/giờ, ổn định. Chọn cảnh báo `smartd` qua email Gmail SMTP dùng lại `mail.json`. Tự kiểm tra dài của ổ: `PASSED`, không lỗi. Thư mục `deploy/smartd/` | Chạy lệnh cài và tự kiểm tra trên máy chủ; xác nhận thư thử đến; quyết định chưa đặt lịch kiểm tra hằng tháng ("Việc kiểm tra hằng tháng chưa cần thiết . ..."). Nguyễn Thanh Tùng duyệt và gộp (10/12) | `2ef8909`; [PR #147](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/147) |
| Việc 13: cài gói chờ trên máy chủ | Trương Thanh Vui | cùng lời nhắn với việc 4 (05/12) | Sao lưu trước rồi nâng 8 gói (`cloudflared` 2026.12.0, ba gói `libdrm`, ba gói `qemu-system-*` và `ubuntu-virt`; kế hoạch ghi 6 gói). Sau nâng: 3 dịch vụ chạy, không mã 5xx, không cần khởi động lại máy. Ghi rõ chưa làm: `needrestart` hoãn khởi động lại 5 dịch vụ hệ thống; chưa xác minh `fwupd` | Chạy lệnh nâng gói trên máy chủ ("Đã chạy xong"). Nguyễn Thanh Tùng duyệt và gộp (07/12) | `c7aceee`, `42fee1a`, `a1fee7b`; [PR #132](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/132) |

## 2. Việc ngoài kế hoạch hoặc hỗ trợ có dùng AI

Phần lớn phát sinh từ lỗi gặp khi dùng web thật hoặc từ việc trong kế hoạch; lý do nằm ở cột "Prompt chính".

| Việc | Người dùng | Prompt chính (nguyên văn) | AI tạo ra | Sinh viên kiểm tra / tự làm | Minh chứng |
|---|---|---|---|---|---|
| Khung thông báo tràn mép trái trên điện thoại | Nguyễn Thanh Tùng | "hãy sửa lỗi thông báo như trên hình (việc ngoài kế hoạch tuần)" (kèm ảnh); "Có, commit"; "Đẩy và mở PR" (08/12) | Sửa `components/Navbar.js`, `style.css`: dưới 576 px khung thông báo bám màn hình, cách hai mép 8 px; biên bản sửa lỗi 17. Thử bằng bản dựng tĩnh ở 375 và 1280 px vì máy không có Node | Phát hiện lỗi, gửi ảnh; tự đăng nhập GitHub và mở PR. Trương Thanh Vui duyệt và gộp (09/12). Chưa thử lại trên điện thoại thật | `d019f04`; [PR #138](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/138) |
| Sửa số liệu và thứ tự ở Dashboard, Deadline, Trắc nghiệm, Môn học (phát sinh từ việc 8) | Nguyễn Thanh Tùng | "Hãy tạo phiên sửa lỗi"; "hãy giải thích rõ, chi tiết hơn về phần "Còn lại, chưa sửa vì ngoài sáu tệp: ..."; "Sửa luôn"; "Push, mở PR" (10/12) | Dashboard đếm đủ việc chưa xong, đưa việc còn hạn lên trước; sinh viên thấy nút "Xem deadline"; Deadline có thứ tự "Cần làm"; đề quá hạn ghi "Hết hạn" ở Trắc nghiệm và Môn học; thêm 6 ca kiểm thử logic; biên bản 19. CI của PR đạt 5/5 | Hỏi lại phần còn thiếu, yêu cầu sửa thêm trang Môn học; tự mở PR. Trương Thanh Vui duyệt và gộp (10/12) | `c940033`, `e1db92a`; [PR #144](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/144) |
| Thu hẹp quyền đọc danh sách tài khoản (phát sinh từ việc 10; nhận xét số 4 của GVPB) | Nguyễn Thanh Tùng | Phiên phụ mở từ phiên việc 10, nhận mô tả do AI ghi lại; "Đẩy nhánh và mở PR"; (2 ảnh chụp CI); "đã Approve hãy làm tiếp" (10/12) | Sinh viên chỉ đọc được hồ sơ của mình và tên, vai trò, môn dạy của giáo viên mình học; hồ sơ người khác trả 403. `tests/server/test_user_list_scope.py` và bước CI; biên bản 21; mở PR | Đồng ý mở phiên sửa; gửi ảnh CI báo lỗi; nhờ thành viên review. Trần Đức Tùng duyệt và gộp (10/12). Lúc 14:59 ngày 10/12 web thật chưa cài bản này | `b565da9`, `d30f287`; [PR #148](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/148) |
| Hỗ trợ: cài Git, cập nhật bản repo trên máy | Nguyễn Thanh Tùng | "Hãy cập nhật link github này ... về đường dẫn 'D:\Zalo Received Files\Đồ Án'"; "Đồng ý, cài Git" (08/12) | Cài Git 2.56.1, đưa bản repo chậm 117 commit về `master` mới nhất | Cho phép cài | Không có commit |
| Hỗ trợ: mã hóa bản sao lưu máy chủ ngày 10/12 | Nguyễn Thanh Tùng | "hãy tải 7-Zip, mã hóa file Backup mới nhất này để tôi tải lên drive"; "Xong, kiểm tra đi"; "bạn hãy kiểm tra lại, sao lại chưa mã hóa?" (10/12) | Đối chiếu 263/263 mã băm; nén 7z AES-256, ẩn tên tệp (1.715 tệp, 1,36 GB); thử mật khẩu sai bị từ chối | Tự gõ mật khẩu, tự tải lên Drive | Không có commit; chưa ghi vào `docs/van-hanh/15-ban-sao-luu-ngoai-google-drive.md` |
| Hỗ trợ: phiếu khảo sát sau khi thử (cho việc 8) | Nguyễn Thanh Tùng | "hãy tạo cho tôi 1 google biểu mẫu như link trên"; "Có, xuất bản" (10/12) | Chép mẫu thành biểu mẫu mới (7 phần, 26 câu), so với bản gốc, kiểm tra đường dẫn trả lời | Tự đăng nhập Google; duyệt xuất bản | Không có commit |
| Trang Thống kê: lọc học kỳ, ẩn môn đã kết thúc, biểu đồ ngang | Trương Thanh Vui | "trong trang thống kê có hệ thống sơ đồ khách quan hiện không còn phù hợp nữa do số lượng môn học quá nhiều cũng như 1 giáo viên cũng đang có số lượng mốn học giống nhau ( khác lớp do khác kỳ học ) đồng thời có các môn đã đóng sau khi học xong nên hãy sửa lại giúp tôi" (kèm ảnh); "Commit và đẩy"; "thiếu biên bản ghi nhận fix như quy ước" (05/12) | Ô chọn học kỳ (mặc định kỳ hiện tại), "Ẩn môn đã kết thúc", biểu đồ thanh ngang mỗi môn một hàng, mặc định 12 môn, nút "Hiện tất cả". Thử trên trình duyệt với dữ liệu giả 96 môn, 4 kỳ. Biên bản 14 sau khi sinh viên nhắc | Gửi ảnh trang; nhắc viết biên bản theo quy ước; tự sửa biên bản 14 trên GitHub. Nguyễn Thanh Tùng duyệt và gộp (07/12) | `06d8c51`, `a117952`; `a846a75`, `0db07bc` (không dùng AI); [PR #131](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/131) |
| Tin tức và Thông báo: quyền đăng theo đơn vị, loại thông báo, lưu trữ công văn | Trương Thanh Vui | "Sửa lỗi trang tin tức và biểu mẫu với cơ chế sau : Trang tin tức thường giáo viên ( trừ được phân công ) sẽ không được phép đang tin và biểu mẫu . Người chịu trách nhiệm đăng tin sẽ là Admin ( toàn quyền ) tài chính ... và đào tạo ..."; "theo báo cáo của bạn tôi cần sửa lại 1 ít bao gồm ( đổi tên mục từ tin tức thành tin tức và thông báo ) ..."; "Trước khi commit hãy kiểm tra PR mới nhất có ảnh hưởng không và cập nhật theo nó" (07/12) | Quyền đăng theo Admin, Đào tạo, Tài chính, giáo viên được phân công; mục "Tin tức và Thông báo"; ba loại thông báo; tệp đính kèm tối đa 5 tệp, 10 MB; tab Lưu trữ; kiểm tra quyền phía máy chủ, `test_notices.py`; biên bản 16 | Nêu cơ chế và các chỗ cần chỉnh; nhắc sửa nhãn tuần ("Ủa sang tuần 10 rồi mà"). Trần Đức Tùng duyệt và gộp (07/12) | `219f223`; [PR #136](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/136) |
| Liên hệ phòng ban, giảng viên; gửi kèm tệp; giáo viên nhắn riêng sinh viên | Trương Thanh Vui | "Sửa trang liên hệ với các mục sau : Do hiện tại sinh viên theo kế hoạch đã có những việc cần liên hệ qua các phòng ban và giáo viên nên cần mở rộng mục liên hệ cho các phân quyền đấy ( thêm nút liên hệ trực tiếp ở các trang có thể thấy hoặc liên quan )"; "Cần làm rõ ( các phòng ban như quản trị viên , đào tạo và tài chính sử dụng hộp thư chung còn giáo viên là riêng hoàn toàn như các tài khoản sinh viên ) Ngoài ra việc liên hệ phải cho phép gửi kèm hình ảnh và file ..."; "file có file MD ghi nhận sửa lỗi và ngoài kế hoạch đưa vào docs chứ"; "Dựa theo file MD thì thiếu mục giáo viên có thể liên hệ riêng cho sinh viên trong trường hợp cần" (09/12) | Hộp thư chung (Admin, Đào tạo, Tài chính) và hộp thư riêng của giáo viên; tệp đính kèm lưu ngoài `uploads/`, kiểm quyền khi tải; nút liên hệ ở 7 trang; giáo viên nhắn trước sinh viên mình dạy; `tests/server/test_contact.py`; biên bản 18 | Chốt hộp thư chung hoặc riêng; yêu cầu đính kèm ảnh, tệp; nhắc biên bản và phần giáo viên nhắn riêng. Nguyễn Thanh Tùng duyệt và gộp (09/12) | `291594f`, `6c8c90b`, `d956d9d`; [PR #139](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/139) |
| Đối chiếu máy chủ với GitHub, cài `c96c3a3` | Trương Thanh Vui | "tiến hành đối chiếu lại lần nữa code máy chủ và github . Đồng thời kiểm tra lại việc tôi đã làm vào thứ 7 ..."; "Sửa và đẩy"; "các Pr đã được gộp cập nhật vào server lần nữa" (07/12) | Đối chiếu: giao diện 11/11 tệp trùng mã băm, API, sao lưu, nginx khớp `master` `afc082a`. Bảng việc thứ Bảy theo ngày. Gói cài đặt | Chạy lệnh cài, nhập mật khẩu `sudo` | Báo cáo 01; `deploy-log.txt` trên máy chủ |
| Cài máy chủ `9bc445f`, `c678eb2` | Trương Thanh Vui | "các PR đã được gộp hết tiến hành cập nhật vào máy chủ giúp tôi"; "Cập nhật code mới nhất từ github vào mới chủ giúp tôi"; "Đã cài, kiểm tra" (08/12, 09/12) | Gói cài; lệnh cập nhật script sao lưu cho tệp đính kèm tin nhắn. Kiểm tra sau cài: mã băm khớp, 3 dịch vụ chạy, không mã 500, bảng `chat` có cột `box`, chưa đăng nhập nhận 401 | Chạy lệnh cài, nhập mật khẩu `sudo` | `deploy-log.txt` trên máy chủ |
| Sửa giao diện trang Quy chế điểm: chọn môn bằng ô mở ra có tìm kiếm | Trần Đức Tùng | "Trang giao diện Trang Quy chế điểm, dựa vào các hình ảnh cho thấy gặp hiện tượng khi dùng trên máy bị lỗi về nhiều mục khối môn học ... Về ý kiến cá nhân tôi nên chỉnh kiều như mở mục lựa chọn môn học, có thêm tìm kiếm để dễ dùng ..." (kèm 3 ảnh); "Thử nghiệm cái này bổ sung khoảng 20 môn trong đó để xem như nào ..."; "mở web tôi test ..."; "hãy kiểm tra các file sửa đã ổn chưa còn vấn đề gì còn làm hay không nếu ổn thì hãy push lên dùm tôi ..."; "Soạn dùm tôi biên bản về file sửa ..."; "Push biên bản" (10/12) | Viết `components/SubjectPicker.js` (ô chọn môn, tìm không dấu theo tên hoặc mã môn, dùng được bàn phím); sửa `pages/GradingPolicy.js`, `style.css`; chỉ đổi giao diện, không đổi cách tính điểm, phân quyền hay cách lưu. Thử ở chế độ demo với bốn vai trò và nhiều cỡ màn hình; ESLint, `test:logic` 273/273, build đạt. Soạn biên bản sửa lỗi 20; commit và push | Phát hiện lỗi khi dùng trên máy tính và điện thoại, chụp ảnh hiện tượng; chọn cách sửa (ô mở ra có tìm kiếm); yêu cầu thêm môn thử và mở web để tự thử; tự mở PR #145. Nguyễn Thanh Tùng duyệt và gộp (10/12). Chưa thử trên web thật và điện thoại thật | `b4a6f32`, `7686609` (thiếu nhãn); [PR #145](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/145) |

## 3. Commit có AI tham gia

### Nguyễn Thanh Tùng

| Model | Commit | PR | Việc | Người duyệt và gộp |
|---|---|---|---|---|
| Opus 5.5 | `d019f04` | #138 | Ngoài kế hoạch | Trương Thanh Vui (09/12) |
| Opus 5.5 | `7d09c8c` | #140 | Việc 7 | Trần Đức Tùng (09/12) |
| Opus 5.5 | `8c494bb` | #141 | Việc 8 | Trần Đức Tùng (09/12) |
| Opus 5.5 | `c7a1571`, `02ab140` | #142 | Việc 7 | Trương Thanh Vui (09/12) |
| Opus 5.5 | `c940033`, `e1db92a` | #144 | Ngoài kế hoạch, phát sinh từ việc 8 | Trương Thanh Vui (10/12) |
| Opus 5.5 | `43234a7` | #146 | Việc 8 | Trần Đức Tùng (10/12) |
| Opus 5.5 | `b565da9`, `d30f287` | #148 | Ngoài kế hoạch, phát sinh từ việc 10 | Trần Đức Tùng (10/12) |
| Opus 5.5 | `ed58df2`, `d746f90`, `bf2f747` | #149 | Việc 10 | Trần Đức Tùng (10/12) |
| Opus 5.5 | `71d4b8e`, `ac5c686` | #150 | Việc 11 | Trần Đức Tùng (10/12) |

### Trương Thanh Vui

| Model | Commit | PR | Việc | Người duyệt và gộp |
|---|---|---|---|---|
| Sonnet 5.5 | `06d8c51`, `a117952` | #131 | Ngoài kế hoạch | Nguyễn Thanh Tùng (07/12) |
| Sonnet 5.5 | `15f83ca`, `c7aceee`, `42fee1a`, `a1fee7b` | #132 | Việc 4, 13 | Nguyễn Thanh Tùng (07/12) |
| Sonnet 5.5 | 24 commit: `657f235`, `37c68f1`, `055b4e5`, `a5bbfeb`, `742e81a`, `bb3dfe3`, `b15923e`, `104cb7f`, `1b01c05`, `925b4d1`, `3066621`, `ca0059b`, `6704ddf`, `5161f0e`, `0e881f6`, `281658d`, `620e5b5`, `8e042a7`, `04eadbe`, `2ca9e63`, `a02d2a2`, `084d380`, `43f7030`, `6dcbce0` | #133 | Việc 3 | Trần Đức Tùng (07/12) |
| Sonnet 5.5 | `fe190aa`, `b63577b` | #134 | Việc 3 | Trần Đức Tùng (07/12) |
| Sonnet 5.5 | `219f223` | #136 | Ngoài kế hoạch | Trần Đức Tùng (07/12) |
| Sonnet 5.5 | `291594f`, `6c8c90b`, `d956d9d` | #139 | Ngoài kế hoạch | Nguyễn Thanh Tùng (09/12) |
| Sonnet 5.5 | `2ef8909`, `f6425e7` | #147 | Việc 6, 12 | Nguyễn Thanh Tùng (10/12) |

### Trần Đức Tùng

| Model | Commit | PR | Việc | Người duyệt và gộp |
|---|---|---|---|---|
| Opus 5.5 | `0929b18`, `622d60b`, `b79fbff` | #135 | Việc 1 | Trương Thanh Vui (07/12) |
| Opus 5.5 | `7708c0c`, `461e8b9`, `02b34e2` | #137 | Việc 2 | Nguyễn Thanh Tùng (07/12) |
| Opus 5.5 | `b4a6f32`, `7686609` (thiếu nhãn) | #145 | Ngoài kế hoạch | Nguyễn Thanh Tùng (10/12) |

### Commit lệch quy ước nhãn

| Commit / PR | Lệch | Ghi chú |
|---|---|---|
| `b4a6f32`, `7686609` (Trần Đức Tùng, PR #145) | Có dùng AI nhưng thiếu `[AI]` và `Co-Authored-By` | Đã gộp, không sửa lịch sử |
| Tiêu đề PR #132, #133, #134 (Trương Thanh Vui), #135, #145 (Trần Đức Tùng), #144 (Nguyễn Thanh Tùng) | Thiếu `[AI]` ở tiêu đề PR | Các commit trong PR đủ nhãn, trừ PR #145 |
| `15f83ca`, `c7aceee` (Trương Thanh Vui) | Tiêu đề ghi "tuần 9" | Là việc tuần 10; tài liệu đã sửa ở `a1fee7b`, tiêu đề commit giữ nguyên |
| `f6425e7` (Trương Thanh Vui) | Tiêu đề ghi "46 -> 146 MB" | Số đúng là 93 → 146 MB; báo cáo 01 ghi đúng |

Commit không ghi nhận dùng AI: `a846a75`, `0db07bc` (Trương Thanh Vui sửa biên bản 14, PR #131); `c5af27a` (Trần Đức Tùng thêm ảnh minh chứng, PR #137); `254d05d` (Trần Đức Tùng, việc 5, PR #143); `2a27f5e` (Trần Đức Tùng bấm Update branch ở PR #141).

## 4. Sai sót của AI phát hiện trong tuần

### Nguyễn Thanh Tùng

1. **PR #148, ca kiểm thử mới bị lỗi (10/12).** Hàm phụ trong `test_user_list_scope.py` trùng tên tham số nên `server-tests` trên CI báo đỏ; AI đẩy lên khi chưa chạy được vì máy không có Python. Thanh Tùng gửi ảnh CI, AI sửa ở `d30f287`.
2. **PR #144, nhãn "Hết hạn" (10/12).** Bản đầu ghi "Hết hạn" cho cả đề thi trực tuyến chưa tới giờ; AI đọc lại thay đổi và sửa trước khi commit. Trang Môn học còn cùng lỗi nhưng AI chỉ báo lại vì nằm ngoài các tệp đã chọn; Thanh Tùng yêu cầu sửa, bổ sung ở `e1db92a`.
3. **Việc 8, dữ liệu thử trên web thật (10/12).** AI tạo bài tập và ghi chú thử trong Giải tích 1, sau đó mới nhận ra mọi lớp học môn này đều thấy và bài tập có thể được chọn làm cột điểm. Chưa xóa, cần dọn sau khi thử xong.
4. **Việc 8, yêu cầu quá mức (10/12).** AI nhiều lần đòi buổi thử có quan sát, bấm giờ với người ngoài nhóm. Thanh Tùng nêu việc này quá xa so với một buổi chạy thử nhỏ trong tuần; AI chuyển phần đó thành không bắt buộc.
5. **Mã hóa bản sao lưu (10/12).** Lệnh kiểm tra để trống mật khẩu nên báo "Wrong password?", phải chạy lại. Câu AI viết về thư mục gốc chưa mã hóa làm Thanh Tùng hiểu nhầm là tệp nén chưa mã hóa; AI kiểm tra lại và giải thích.
6. **Việc 11, sơ đồ quá cao (10/12).** AI mới kiểm tra cú pháp Mermaid trước khi đẩy; xem trên GitHub mới thấy sơ đồ tổng quan quá cao, thu gọn ở `ac5c686`.

### Trương Thanh Vui

1. **Quên biên bản sửa lỗi (05/12, trang Thống kê).** AI commit và đẩy mã mà chưa viết biên bản theo quy ước; Thanh Vui nhắc, AI mới thêm biên bản 14.
2. **Thiếu chức năng giáo viên nhắn riêng sinh viên (09/12, Liên hệ).** Bản đầu chỉ cho giáo viên trả lời; Thanh Vui phát hiện thiếu khi đọc biên bản, AI bổ sung ở `d956d9d`. Biên bản 18 cũng chỉ có sau khi Thanh Vui hỏi.
3. **Hướng dẫn chạy lệnh sai chỗ (10/12, SMART).** AI đưa lệnh `ssh` để chạy từ máy cá nhân trong khi Thanh Vui đang ở sẵn trong máy chủ nên bị từ chối khóa; không ảnh hưởng bài tự kiểm tra đang chạy. AI đưa lại lệnh không có `ssh`.
4. **Lỗi gõ ở tiêu đề commit `f6425e7` (10/12).** Ghi "46 -> 146 MB" thay vì "93 -> 146 MB"; commit đã đẩy nên không viết lại lịch sử.

Hai số trong kế hoạch lệch thực tế, AI đếm lại và sửa kèm bằng chứng (không phải sai sót của AI): việc 4 ghi 10 lượt 403, thực tế 12; việc 13 ghi 6 gói, thực tế 8.

### Trần Đức Tùng

1. **Việc 1, cấu hình ESLint thiếu (07/12).** Mã Playwright do AI soạn làm `npm run lint` báo 4 lỗi trong `playwright.config.mjs`, sau đó báo hơn 1.000 lỗi do quét cả thư mục báo cáo tự sinh `playwright-report/`. Phát hiện khi chạy lint trước khi commit; đã sửa `eslint.config.js`, còn 0 lỗi.
2. **Việc 2, lần đầu làm thiếu phần thay thế (07/12).** Bản `7708c0c` mới bỏ kiểm thử cũ, chưa có kiểm thử máy chủ thay cho quyền quy chế điểm, học phí, chương trình đào tạo, khóa luận, và CI chưa chạy đủ các bộ kiểm thử. Đức Tùng yêu cầu sửa theo nhận xét của thầy; đã bổ sung 37 ca ở `461e8b9`.

## 5. Ghi chú đối chiếu với GitHub (11/12/2026)

Đã đối chiếu 20 PR (#131–#150), tất cả đã gộp vào `master`. Các chỗ sửa hoặc bổ sung so với bản nháp của từng người:

1. **Khoảng thời gian.** Bản nháp của Thanh Vui ghi 05/12 – 11/12; kế hoạch tuần 10 là 07/12 – 12/12. Phần làm sáng 05/12 (việc 4, 13, trang Thống kê) vẫn giữ vì các PR được gộp ngày 07/12.
2. **Commit và nhãn còn thiếu.** Bản nháp của Thanh Vui thiếu `219f223` (PR #136); bản nháp của Đức Tùng thiếu `c5af27a` (PR #137).
3. **Biên bản 13 chưa có trên `master`.** Bản nháp của Thanh Vui ghi AI đã thêm biên bản 14 và 13; commit biên bản 13 (`3f8d8fa`) mới nằm trên nhánh `chore/bo-nhan-trang-thai-he-thong`, chưa gộp.
4. **Việc 5 (PR #143)** không có trong bản nháp của Đức Tùng và commit không có nhãn, nên ghi là không ghi nhận dùng AI.
5. **Ba phiên của Thanh Vui chưa có mô tả:** "Công cụ điền phiếu Google Form", "Phiếu khảo sát số 2", "Cập nhật bài nộp CI/CD"; chỉ liệt kê ở phụ lục.
6. **Việc chưa xong hẳn dù PR đã gộp:** việc 6 (T+30 đạt 2/5 điều kiện), việc 8 (KPI thao tác chưa đo), việc 11 (phân công module chờ xác nhận), PR #148 (chưa cài lên máy chủ lúc 14:59 ngày 10/12).
7. **Không kiểm chứng được từ GitHub:** các lần cài máy chủ dẫn `deploy-log.txt`, vì tệp này chỉ có trên máy chủ.

## Phụ lục: các phiên làm nguồn

| Người dùng | Phiên | Mã | Model | Thời gian |
|---|---|---|---|---|
| Nguyễn Thanh Tùng | Cài Git, cập nhật repo | `f319847b` | Sonnet 5.5 | 08/12 |
| Nguyễn Thanh Tùng | Khung thông báo; mở các phiên việc 7, 8, 10, 11 | `6c7fc2e7` | Opus 5.5 | 08/12 – 10/12 |
| Nguyễn Thanh Tùng | Việc 7 | `b414af83` | Opus 5.5 | 09/12  |
| Nguyễn Thanh Tùng | Việc 8 (chuẩn bị) | `0df63716` | Opus 5.5 | 09/12 |
| Nguyễn Thanh Tùng | Việc 8 (kết quả, nối tiếp `0df63716`) | `a016a901` | Opus 5.5 | 09/12 – 10/12 |
| Nguyễn Thanh Tùng | Sửa lỗi Dashboard, Deadline, Trắc nghiệm, Môn học | `935d3af8` | Opus 5.5 | 10/12 |
| Nguyễn Thanh Tùng | Mã hóa bản sao lưu | `ad2db03f` | Opus 5.5 | 10/12 |
| Nguyễn Thanh Tùng | Việc 10 | `bb21b59e` | Opus 5.5 | 10/12 |
| Nguyễn Thanh Tùng | Quyền đọc danh sách tài khoản | `96464c3b` | Opus 5.5 | 10/12 |
| Nguyễn Thanh Tùng | Việc 11 | `0fc56f73` | Opus 5.5 | 10/12 |
| Nguyễn Thanh Tùng | Phiếu khảo sát | `7d3d9127` | Opus 5.5 | 10/12 |
| Nguyễn Thanh Tùng | Việc 9 (nhật ký AI) | `e39d5084` | Opus 5.5 | 11/12 |
| Trương Thanh Vui | Việc 4, 13, T+30, SMART, kiểm tra việc nợ, bài nộp CI/CD, Liên hệ (phiên chính) | `05acc5f3` | Sonnet 5.5 | 05/12 – 10/12 |
| Trương Thanh Vui | Thống kê, đối chiếu máy chủ, kế hoạch tuần 10, việc 3, đo LCP | `8d539723` | Sonnet 5.5 | 05/12 – 07/12 |
| Trương Thanh Vui | Cài máy chủ `9bc445f`, `c678eb2` | `b644ae97` | Sonnet 5.5 | 07/12 – 09/12 |
| Trương Thanh Vui | Tin tức và Thông báo (phiên khởi đầu) | `b651bf3c` | Sonnet 5.5 | 07/12 |
| Trương Thanh Vui | Liên hệ phòng ban, giảng viên | `0a97a20d` | Sonnet 5.5 | 09/12 – 10/12 |
| Trương Thanh Vui | Công cụ điền phiếu Google Form | `a49d6c4b` | Sonnet 5.5 | 09/12 |
| Trương Thanh Vui | Phiếu khảo sát số 2 | `2f1240ed` | Sonnet 5.5 | 10/12 |
| Trương Thanh Vui | Cập nhật bài nộp CI/CD (phiên riêng) | `2921b91d` | Sonnet 5.5 | 10/12 |
| Trần Đức Tùng | Việc 1 | `39ea1006`, `40c56c9b`, `b1db7077` | Opus 5.5 | 07/12 |
| Trần Đức Tùng | Việc 2 | `b1db7077` | Opus 5.5 | 07/12 |
| Trần Đức Tùng | Ngoài kế hoạch: trang Quy chế điểm | `57a62c25`, `7a688e2e` | Opus 5.5 | 10/12 |
