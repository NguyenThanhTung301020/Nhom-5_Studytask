# Bảng 2. Tổng hợp nhận xét của GVHD, GVPB và hướng khắc phục (tuần 1)

Người thực hiện: Nguyễn Thanh Tùng. Dùng cho mục công việc số 6 của báo cáo tuần 1.

Nguồn nhận xét: phiếu nhận xét GVHD (78 điểm – Khá) và GVPB (73 điểm – Khá) ở đợt đánh giá trước.

| # | Nhận xét | Nguyên nhân (nhóm tự phân tích) | Hướng khắc phục | Tuần | Tình trạng |
|---|---|---|---|---|---|
| | **Giáo viên hướng dẫn** | | | | |
| 1 | "Nhóm sinh viên sử dụng AI code để xây dựng ứng dụng" | Không có nhật ký AI, không có lịch sử commit chứng minh quá trình làm việc của từng thành viên | Lập nhật ký AI mỗi tuần; quản lý mã bằng Git, commit nhỏ, đúng tên người làm; commit có mã do AI sinh ghi nhãn [AI] và có thành viên khác review | 1 → hết đợt | **Đang thực hiện** (làm đều đến hết đợt): nhật ký AI đủ các tuần 1–9 ([docs/ai-log](../ai-log/)); mã quản lý bằng Git, gộp qua PR có thành viên khác duyệt ([quy ước 01](../quy-uoc/01-quy-uoc-pull-request-va-gop-nhanh.md)). Một số commit thiếu nhãn `[AI]`, đã khai trong nhật ký của tuần đó |
| 2 | "Chưa hiểu rõ về dự án" | Mã đợt trước phần lớn do AI hỗ trợ sinh; thành viên chưa nắm luồng dữ liệu và lý do thiết kế | Mỗi thành viên phụ trách một nhóm module, phải đọc và giải thích được; viết tài liệu kiến trúc; thuyết trình chéo nội bộ hằng tuần | 1–2, liên tục | **Đạt một phần:** đã có tài liệu kiến trúc máy chủ riêng ([D06]); sơ đồ Use Case, DFD, lớp, tuần tự, hoạt động vẽ lại theo hệ thống hiện tại ([PR143], [sơ đồ](../so%20do/)). Tài liệu kiến trúc tổng quan và bảng phân công module đã có ([D08], [PR150]). Tuần 11: bảng phân công 16 module **đã chốt** 18/12/2026, cả ba thành viên đồng ý ([D08] mục 12.3); trao đổi chéo theo module ghi từ lịch sử review pull request, 11 lượt hỏi đáp trên 9 module ([ghi chép](06-trao-doi-cheo-theo-module.md)). Không tổ chức thêm buổi thuyết trình trực tiếp: nhóm dừng ở phạm vi hiện tại vì không đủ thời gian (đồ án tốt nghiệp hệ không chính quy, 3 sinh viên) |
| 3 | "Tính khả thi áp dụng trong thực tế còn hạn chế" | Chưa thử với lớp thật; có lỗ hổng bảo mật; chưa nhập được danh sách lớp hàng loạt; nhiều tiện ích ngoài nghiệp vụ | Thu gọn vào nghiệp vụ lõi; vá bảo mật; thêm nhập danh sách lớp; thử nghiệm với một lớp học phần thật và đo KPI | 2–11 | **Đạt một phần:** đã bỏ 3 tiện ích ngoài nghiệp vụ ([PR71]); vá bảo mật ([PR26], [PR34], [PR40], [PR52]); nhập danh sách lớp CSV/Excel ([PR87]), thử trên web thật đạt 11/11 ca ([PR108]); thử bản thu nhỏ được GVHD chấp nhận làm minh chứng bước đầu: 12 lượt trả lời khảo sát ngày 26/11/2026 ([PR146], [biên bản](../kiem-thu/bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md)). Tuần 11: lần thử mới ngày 17/12/2026 theo 9 nhiệm vụ, 15 người; theo tự khai hoàn thành 133/133 lượt, 67,7% không cần hỗ trợ; SUS 64,3/100 ([biên bản tuần 11](../kiem-thu/bien-ban-thu-nghiem-nhom-sinh-vien-tuan-11.md), [minh chứng](../kiem-thu/ket-qua-khao-sat-thu-nghiem-17-12.md)). **Còn lại:** chưa thử với một lớp học phần thật; không đo thời gian thao tác, thời gian tra cứu (nhóm dừng ở phạm vi hiện tại vì không đủ thời gian; [D3] mục 18) |
| | **Giáo viên phản biện** | | | | |
| 4 | Mật khẩu lưu dạng văn bản thuần, collection user ai cũng đọc được | Không có máy chủ nên đổi mật khẩu hộ bằng cách đăng nhập ngầm | Xóa trường password; quản lý tài khoản qua Cloud Functions + Admin SDK; tạm thời dùng email đặt lại mật khẩu | 2–3 | **Đã hoàn thành, đã thay đổi phương án:** API trên máy chủ riêng thay Cloud Functions + Admin SDK. Phần mật khẩu đã xong: chỉ lưu dạng băm PBKDF2, hồ sơ `user` không còn mật khẩu, không còn đăng nhập ngầm ([PR26], [PR34], [PR39]; `tests/server/test_users.py`, `tests/server/test_admin_reset.py`). Danh sách `user` đã thu hẹp ([PR148]: sinh viên chỉ đọc hồ sơ của mình và họ tên giáo viên dạy mình; `tests/server/test_user_list_scope.py`), đã cài lên máy chủ và thử lại trên web thật ngày 16/12/2026: sinh viên chỉ nhận 6 tài khoản thay vì 1.231. Giáo viên vẫn nhận cả danh sách để dùng cho các trang quản lý lớp ([sửa lỗi 21](../sua-loi/21-danh-sach-tai-khoan-sinh-vien-doc-het.md)) |
| 5 | Không có tầng backend riêng | Chọn JAMstack thuần, mọi nghiệp vụ ở trình duyệt | Bổ sung Cloud Functions cho nghiệp vụ nhạy cảm: quản lý tài khoản, chấm trắc nghiệm, ghi điểm | 3–4 | **Đã hoàn thành, đã thay đổi phương án:** API Python (`server/studytask_api.py`) trên máy chủ riêng thay Cloud Functions ([PR26], [D06]): quản lý tài khoản, phân quyền, chấm trắc nghiệm và ghi điểm trắc nghiệm đều ở máy chủ ([PR40], [D05]); [D3] mục 11 |
| 6 | Không dùng công cụ build (React UMD, không JSX); LCP 2,9 s, Lighthouse 72/100 | Ưu tiên đơn giản khi triển khai | Chuyển sang Vite + JSX + ESLint, có bước build tối ưu cho production | 5 | **Đạt một phần:** đã có ESLint trong CI ([PR103]), Vite và JSX ([PR104]), đã cài lên máy chủ từ 01/12/2026. Đo lại 07/12/2026: Lighthouse 89/100 (di động), 99/100 (máy tính). Tuần 11 (việc 4): tải trước logo, nạp Chart.js khi cần, Bootstrap JS `defer`; đo trang thật 18/12/2026: di động 93/100, LCP 3,57 → 2,96 s ([sửa lỗi 30](../sua-loi/30-lcp-di-dong-tai-truoc-logo-chart-bootstrap.md)). **Còn lại:** LCP di động 2,96 s, chưa tốt hơn 2,9 s; JSX mới chuyển 5 tệp ([D3] mục 9, [kết quả đo](../kiem-thu/kiem-thu-lighthouse-tuan-10.md)) |
| 7 | Không có kiểm thử tự động | Toàn bộ kiểm thử thủ công | Rules unit test trên Emulator; Vitest cho hàm nghiệp vụ; Playwright cho luồng chính; chạy trong CI. **Điều chỉnh tuần 10** (GVHD đồng ý khi duyệt báo cáo tuần 9): bỏ rules test trên Emulator vì máy chủ riêng không dùng `firestore.rules`, thay bằng bộ test máy chủ `tests/server/` trong CI và các ca Playwright luồng chính; hàm nghiệp vụ kiểm thử bằng `node --test`, không dùng Vitest | 2, 10 | **Đã hoàn thành, đã thay đổi phương án** (GVHD đồng ý): CI chạy `test:logic`, bộ test máy chủ và 3 ca Playwright luồng chính ([PR22], [PR26], [PR135], [PR137]; [kiểm thử Playwright](../kiem-thu/kiem-thu-e2e-playwright.md)); [D3] mục 13 |
| 8 | Security Rules chưa kiểm tra cấu trúc, kiểu dữ liệu | Rules chỉ kiểm tra vai trò, quyền sở hữu | Thêm kiểm tra trường được phép sửa, kiểu dữ liệu, độ dài | 2, 6 | **Đạt một phần, đã thay đổi phương án:** Security Rules thay bằng hàm `can()` trên máy chủ. Đã kiểm tra trường được sửa, kiểu dữ liệu, độ dài ở hồ sơ, nhật ký hoạt động, đề trắc nghiệm, tin tức, biểu mẫu, phiếu tốt nghiệp ([PR29], [PR40], [PR52], [PR136]; `tests/server/`). Tuần 11 (việc 1): deadline, bài tập, tài liệu, lịch học, điểm nhập tay đã kiểm tra trường bắt buộc, kiểu, giới hạn và quan hệ giữa các trường khi ghi, sai trả 400 và không ghi vào CSDL ([sửa lỗi 22](../sua-loi/22-kiem-tra-cau-truc-du-lieu-ghi.md); `tests/server/test_shared_validation.py`, 146 ca); toàn bộ dữ liệu trên bản sao lưu máy chủ 10/12/2026 đều qua kiểm tra. Kiểm tra này đã cài lên máy chủ ngày 15/12 (`e888799`, [PR153]). Tuần 12 (việc 1): giáo viên chỉ ghi được điểm nhập tay của môn mình được phân công, giáo viên đã phân theo lớp chỉ ghi được ở lớp học phần mình dạy; ô điểm môn, lớp khác không sửa, thêm hay xóa được (403) ([sửa lỗi 40](../sua-loi/40-quyen-ghi-diem-giao-vien-theo-mon.md); `tests/server/test_teacher_grades.py`, 16 ca, chạy trong CI). Chưa cài lên máy chủ; [D3] mục 5 |
| 9 | sharedData/global giới hạn 1 MB | Gom toàn bộ dữ liệu chung vào một tài liệu | Tách thành collection theo môn học, có script chuyển dữ liệu | 6 | **Đã hoàn thành, đã thay đổi phương án:** chuyển sang SQLite trên máy chủ riêng nên không còn giới hạn 1 MB của Firestore ([PR26]); không tách collection, thay bằng phân quyền đọc theo môn ở máy chủ ([PR42]; `tests/server/test_shared_scope.py`); [D3] mục 7 |
| 10 | Điểm trung bình không trọng số | Trung bình cộng đơn giản | Trọng số cấu hình theo từng môn | 7 | **Đã hoàn thành:** Phòng Đào tạo đặt trọng số cho từng môn theo quy chế, giáo viên chọn cột tính điểm ([PR2], [PR9], [thiết kế 02](../thiet-ke/02-quy-che-tinh-diem.md); `tests/logic.test.mjs`); [D3] mục 8 |
| 11 | Chưa tải tệp trực tiếp, chưa có thông báo đẩy | Chỉ dùng liên kết ngoài; thông báo chỉ trong ứng dụng | Firebase Storage; PWA + Firebase Cloud Messaging | 8–9 | **Đạt, đã thay đổi phương án:** nộp và tải tệp trực tiếp đã xong, lưu trên máy chủ riêng thay Firebase Storage ([PR26], [PR39]; thử trên web thật 7/7 ca, [PR120]); PWA tối thiểu đã làm, thử trên điện thoại Android thật ([PR127], [PR142]). Thông báo đẩy khi đã đóng ứng dụng: đã làm cho tin nhắn Liên hệ bằng Web Push gửi từ máy chủ riêng, thay phương án Firebase Cloud Messaging ([PR168], cài 16/12; chưa thử gửi thật qua dịch vụ đẩy của trình duyệt (FCM, Apple) trên điện thoại); thông báo đẩy nhắc deadline GVHD đồng ý dời ra ngoài phạm vi đợt này (nhận xét tuần 10) ([D3] mục 17)|

Ghi chú: cột "Tuần" là tuần dự kiến làm, tính từ tuần 1 = 05/10/2026, có thể điều chỉnh theo ý kiến của GVHD.

Cột "Tình trạng" thêm ở tuần 10, ghi theo `master` và hệ thống đang chạy ngày 10/12/2026. Các cột còn lại giữ như tuần 1, nên vẫn nhắc Cloud Functions, Firestore; từ tuần 5 hệ thống chạy trên máy chủ riêng ([D06]).

[D3]: 03-giu-bo-sua-them.md
[D05]: ../thiet-ke/05-trac-nghiem-tach-dap-an-cham-diem-may-chu.md
[D06]: ../thiet-ke/06-chuyen-firebase-sang-may-chu-rieng.md
[PR2]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/2
[PR9]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/9
[PR22]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/22
[PR26]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/26
[PR29]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/29
[PR34]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/34
[PR39]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/39
[PR40]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/40
[PR42]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/42
[PR52]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/52
[PR71]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/71
[PR87]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/87
[PR103]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/103
[PR104]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/104
[PR108]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/108
[PR120]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/120
[PR127]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/127
[PR135]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/135
[PR136]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/136
[PR137]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/137
[PR142]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/142
[PR143]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/143
[PR146]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/146
[PR148]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/148
[D08]: ../thiet-ke/08-kien-truc-tong-quan-va-phan-cong-module.md
[PR150]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/150
[PR153]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/153
[PR168]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/168