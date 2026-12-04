# Báo cáo tuần 9

**Đề tài:** Xây dựng website quản lý deadline học tập cho sinh viên (sản phẩm: StudyTask)  
**GVHD:** TS. Huỳnh Xuân Phụng  
**Nhóm:**  
- Nguyễn Thanh Tùng (24TX810027)  
- Trần Đức Tùng (24TX810026)  
- Trương Thanh Vui (24TX810021)  

**Thời gian:** 30/11 – 05/12/2026

**Repo GitHub (public):** https://github.com/NguyenThanhTung301020/Nhom-5_Studytask  

---

## Phần 1. Tóm tắt

- **Nguyễn Thanh Tùng:** thử tay 7 ca T1–T7 trên web thật, phát hiện và sửa lỗi "Hủy nộp" không xóa bài nộp ([PR109], [PR119]); đưa hai bản sao lưu mới (có PDF kho sách) lên Google Drive, chỉ người được chia sẻ xem được, tài liệu 15 có link và ngày của bản mới ([PR111]); rà khổ hẹp các vai trò còn lại, sửa 3 chỗ cuộn ngang, thử G4 trên Android và iPhone, 9/9 mục đạt ([PR124], [PR126], [PR128]); PWA tối thiểu: manifest, cài lên màn hình, nhắc deadline khi trang đang mở ([PR127]); review và gộp [PR101], [PR102], [PR103], [PR107], [PR110], [PR112], [PR115]–[PR120].
- **Trần Đức Tùng:** thử nhập danh sách lớp CSV/Excel trên web thật, đạt 11/11 ca, đã dọn tài khoản thử ([PR108]); cập nhật [D05] mục 4, 5.1, 7 và [D3] mục 5, 11, 15 theo máy chủ riêng, [D05] không còn mục "Chưa làm" ([PR101]); đánh giá khả thi đọc thẳng tệp `.xlsx`, kết luận không làm trong đợt này, có tài liệu riêng `docs/phan-tich/05` ([PR113]); xác nhận không còn sách chưa rõ giấy phép trên trang Thư viện; review và gộp [PR100], [PR104], [PR105], [PR106], [PR109], [PR114], [PR121], [PR122], [PR123], [PR124], [PR128].
- **Trương Thanh Vui:** cập nhật GitHub vào server, xóa 398 PDF sách đã gỡ (khoảng 28 GB) ([PR100]); đưa ESLint vào CI, chuyển Vite + JSX, cập nhật [D3] mục 9 ([PR103], [PR104], [PR121]); sửa API trả mã 500 khi trình duyệt ngắt kết nối ([PR106]); đo mốc T+30, thử khôi phục đạt, có giám sát truy cập từ ngoài ([PR122]); chép bản sao lưu mới có PDF kho sách ra ổ ngoài ([PR100]); kiểm tra bảo mật trước nghiệm thu ([PR107], [PR123]); làm thay phần dọn bài nộp thử và chạy lại T1–T7, 7/7 đạt ([PR119], [PR120]); chụp lại trang Chương trình ĐT trên điện thoại thật ([PR128]); review và gộp [PR108], [PR111], [PR113], [PR125], [PR126], [PR127].

**Đổi người thực hiện so với kế hoạch:**
- Việc 4: kế hoạch giao Nguyễn Thanh Tùng; phần dọn bài nộp thử và chạy lại T1–T7 sau triển khai do Trương Thanh Vui thực hiện vì phải thao tác trên máy chủ ([PR119], [PR120]).
- Việc 10: phần chụp lại trang Chương trình ĐT trên điện thoại thật do Trương Thanh Vui thực hiện ([PR128]).
- Việc 13: kế hoạch giao Trương Thanh Vui và Trần Đức Tùng; Trương Thanh Vui thực hiện toàn bộ ([PR107], [PR123]) vì phần kiểm tra làm trên máy chủ và mạng nhà. Trần Đức Tùng review và gộp [PR123].

**Ngoài kế hoạch** (không tính vào khối lượng theo kế hoạch; phát sinh khi thử trên web thật hoặc để giữ hệ thống nhất quán):
- Nguyễn Thanh Tùng: sửa lỗi "Hủy nộp" không xóa tệp, dòng `submission_files` và sự kiện trong `activities`, phát hiện khi dọn bài nộp thử ở việc 4; có ca kiểm thử ([PR119]).
- Trương Thanh Vui: sửa trang Hồ sơ SV-GV và Bảng điểm hiển thị thiếu danh sách tài khoản ([PR105]); giáo viên xem được email, SĐT sinh viên, bỏ trang hồ sơ trùng của Admin ([PR110]); Dashboard theo 5 vai trò ([PR112]); nhập điểm theo cả lớp, chi tiết xét tốt nghiệp, lọc và xuất CSV ([PR114]); quản lý lớp hiện toàn bộ sinh viên, có tìm kiếm ([PR115]); sửa lỗi toàn vẹn dữ liệu bảng điểm toàn khóa với xét tốt nghiệp, thêm khóa 2022–2026 làm khóa xét tốt nghiệp, công nợ chỉ hiện khi bị từ chối vì học phí ([PR116]); thay logo do nhóm thiết kế ([PR117]); bỏ nhãn trạng thái hệ thống, sắp lại thứ tự Tab trang đăng nhập ([PR118]).

---

## Phần 2. Tự đánh giá của các thành viên

### 2.1. Nguyễn Thanh Tùng

**Việc làm được:**
- Việc 4: thử tay 7 ca T1–T7 trên web thật, nộp tệp PDF thử bằng tài khoản sinh viên. T1 tải tệp có `private, no-store`, `nosniff`; T2 không đăng nhập bị chặn 401; T3 sinh viên khác cùng lớp bị chặn 403; T4 giáo viên tải được; T5 tệp `.exe` và `.exe` đổi đuôi `.pdf` đều bị từ chối; T6 lịch tháng khớp lịch tuần; T7 tháng có 4 tuần không thừa hàng. Khi dọn bài nộp thử, phát hiện "Hủy nộp" không xóa bài nộp, ghi lại kèm các bước kiểm tra lại ([PR109], Trần Đức Tùng review và gộp). Phần dọn bài nộp thử và chạy lại sau triển khai do Trương Thanh Vui làm thay.
- Việc 7, phần tải lên Google Drive: hai bản sao lưu mới (có PDF kho sách) lên thư mục trong "Drive của tôi", quyền Bị hạn chế, hai thành viên còn lại chỉ có quyền Người xem; mở link khi không đăng nhập bị chuyển sang trang đăng nhập; tài liệu 15 ghi link và ngày của cả 3 bản ([PR111], Trương Thanh Vui review và gộp).
- Việc 10: rà khổ hẹp 5 vai trò ở 4 khổ (320, 375, 412, 512 px), tìm 3 chỗ cuộn ngang (Môn học, Chương trình ĐT, Bảng điểm) và sửa; `test:logic` 260/260, khổ 1280 px không đổi ([PR124]). Thử trên Android và iPhone bằng tài khoản sinh viên, giáo viên, Admin, chụp lại hai trang Admin sau khi máy chủ cập nhật; biên bản G4 đạt 9/9 ([PR126], [PR128]).

**Việc đạt được một phần:**
- Việc 12, [D3] mục 17: PWA tối thiểu gồm manifest, biểu tượng, nút cài trong bảng Tùy chỉnh, hướng dẫn cài trên iPhone; nhắc deadline hôm nay và ngày mai khi trang đang mở, mỗi mốc nhắc một lần; `public/sw.js` không lưu đệm để điện thoại không giữ bản cũ. 6 ca kiểm thử, `test:logic` 266/266, ESLint 0 lỗi; thử trên trình duyệt máy tính: manifest không lỗi, đủ điều kiện cài. Biên bản ghi lý do dời thông báo đẩy khi đã đóng ứng dụng ([PR127], Trương Thanh Vui review và gộp). **Còn thiếu:** ảnh thử trên điện thoại thật.
- Việc 2: mục 17, 18 của [D3] chưa cập nhật cột "Quyết định" và "Tuần"; chuyển tuần 10.

### 2.2. Trần Đức Tùng

**Việc làm được:**
- Việc 3: thử nhập danh sách lớp trên web thật theo [D3] mục 14, đạt 11/11 ca: Admin và Phòng Đào tạo thấy nút nhập; tải mẫu CSV mở bằng Excel không lỗi dấu; tệp có dòng lỗi báo lỗi theo dòng, chưa gửi lên máy chủ; tệp hợp lệ tạo đúng số tài khoản, tài khoản đã có thì bỏ qua, không ghi đè; dán từ Excel nhận đúng 4 cột; sinh viên mới đăng nhập được; giáo viên chỉ xem, gọi thẳng API bị chặn 403. Đã xóa tài khoản thử và tệp mật khẩu ban đầu sau khi xong ([PR108], Trương Thanh Vui review và gộp).
- Việc 8: [D05] mục 4, 5.1, 7 ghi theo máy chủ riêng (phân quyền nằm ở máy chủ, hạn đề tính đến hết ngày theo giờ Việt Nam ở cả máy chủ và giao diện), không còn mục "Chưa làm"; [D3] mục 5, 11, 15 bỏ mô tả Firestore, Firebase cũ, ghi đúng hệ thống đang chạy ([PR101], Nguyễn Thanh Tùng review và gộp).
- Việc 14: chọn cách ghi lý do thay vì viết chức năng đọc thẳng `.xlsx`. Tài liệu `docs/phan-tich/05-danh-gia-kha-thi-doc-xlsx.md` đánh giá khả năng làm, việc phải làm và độ khó, rủi ro khi thêm thư viện ngoài, so với lợi ích; kết luận không làm trong đợt này vì hai cách đang có (lưu CSV UTF-8, dán từ Excel) đã thử đạt trên web thật, kèm điều kiện xem lại. [D3] mục 14 dẫn link tới tài liệu này. Sửa theo hai ý review của Trương Thanh Vui ([PR113], Trương Thanh Vui review và gộp).
- Việc 11: rà trang Thư viện trên web thật, không còn sách chưa rõ giấy phép; 33 sách đã gỡ ở [PR78] không còn hiện.
- Việc 10 (review): rà khổ hẹp các vai trò còn lại và sửa 3 chỗ cuộn ngang ([PR124]); chụp lại hai trang Admin trên điện thoại thật sau khi triển khai, đạt ([PR128]).

**Việc đạt được một phần:**
- Việc 2: mục 9 của [D3] đã xong (Trương Thanh Vui). **Còn lại:** mục 13, 17, 18 chưa chốt; chuyển tuần 10: Trần Đức Tùng làm mục 13, Nguyễn Thanh Tùng làm mục 17, 18.

**Việc chưa làm:**
- Việc 13: không tự thực hiện phần của mình vì việc đã đạt trước: Trương Thanh Vui đã kiểm tra bảo mật trước nghiệm thu và điền biên bản 08 mục 6.7 ([PR107]), bổ sung minh chứng bản sao lưu trên Drive ([PR123]).

### 2.3. Trương Thanh Vui

**Việc làm được:**
- Việc 1: cập nhật GitHub vào server, báo nhóm đã cập nhật; xóa 3 thư mục sách đã gỡ trong `library/removed` (398 PDF, khoảng 28 GB), danh mục sách lưu lại ([PR100]).
- Việc 2, [D3] mục 9, theo đúng điều kiện của thầy: đưa ESLint vào CI trước, sửa 8 lỗi, còn 42 cảnh báo ([PR103]); `test:logic` và CI xanh rồi mới bật Vite và JSX (5 tệp `.jsx`), triển khai bằng `deploy.sh --prebuilt` ([PR104]); cập nhật [D3] mục 9 và tài liệu kiểm thử ([PR121]).
- Việc 4 (làm thay Nguyễn Thanh Tùng): gộp `master` vào nhánh sửa lỗi "Hủy nộp", giải xung đột, cài lên máy chủ; chạy lại T1–T7 trên web thật, 7/7 đạt; dọn bài nộp thử; biên bản 18 ([PR119], [PR120]).
- Việc 5: API xử lý trường hợp trình duyệt ngắt kết nối, không còn trả mã 500; có ca kiểm thử `tests/server/test_client_gone.py`; đã cài, từ lúc cài đến mốc T+30 không còn mã 500 do lỗi này ([PR106]).
- Việc 6, mốc T+30: kiểm tra sức khỏe máy chủ, thử khôi phục đạt, đo thời gian phản hồi từ máy cá nhân; điền cột T+30 bảng 8.4, mục 8.4h và kết luận 8.6 [báo cáo 01] (1/5 điều kiện đạt); giám sát truy cập từ ngoài bằng UptimeRobot, có trang trạng thái ([PR122]).
- Việc 7, phần chép: chép bản sao lưu mới nhất có PDF kho sách ra ổ ngoài, thử khôi phục đạt (biên bản 09 mục 7) ([PR100]).
- Việc 10, phần chụp lại: chụp lại trang Chương trình ĐT trên Android và iPhone sau khi máy chủ ổn định, đạt ([PR128]).
- Việc 13: thử cổng từ mạng 4G, tường lửa và quyền chia sẻ Drive bằng tài khoản người xem; điền biên bản 08 mục 6.7, đánh giá lại R1–R5 và quy ước 02 mục 5.1 ([PR107]); bổ sung minh chứng bản sao lưu trên Drive ([PR123]).

---

## Phần 3. Phản hồi nhận xét của giảng viên

| Ý kiến của thầy | Thực tế tuần 9 | Minh chứng |
|---|---|---|
| (1) Chuyển Vite, JSX, ESLint sang tuần 9: đồng ý có điều kiện: đưa ESLint vào CI trước, chỉ bật Vite và JSX khi `test:logic` và CI vẫn xanh, giữ nguyên nền cũ nếu phát sinh lỗi | **Đạt:** làm đúng thứ tự: ESLint vào CI trước ([PR103]), rồi Vite và JSX ([PR104]); CI xanh ở cả hai PR, `test:logic` đạt nên bật Vite; không phát sinh lỗi buộc phải giữ nền cũ. [D3] mục 9 cập nhật ([PR121]). Còn lại: đo LCP, Lighthouse và xử lý 42 cảnh báo ESLint, đưa vào kế hoạch tuần 10 | [PR103], [PR104], [PR121] |
| (2) Thử bản thu nhỏ với một nhóm sinh viên cho [D3] mục 18: chấp nhận làm minh chứng bước đầu, yêu cầu ghi rõ số người, thời gian và phản hồi | **Chưa làm:** tuần 9 chưa tổ chức thử. Chuyển sang tuần 10 (Nguyễn Thanh Tùng), kết quả phải ghi đủ số người, thời gian và phản hồi theo yêu cầu của thầy | – |
| (3) Các phần ngoài kế hoạch đã gộp (trang Tiện ích, ghi chú nhanh, kế hoạch ôn thi): đồng ý giữ, nhưng ghi riêng trong báo cáo tổng kết, không tính vào khối lượng theo kế hoạch; từ tuần 9 hạn chế phát sinh | **Đạt một phần:** các phần tuần 8 được giữ và sẽ ghi riêng trong báo cáo tổng kết. Tuần 9 vẫn còn PR ngoài kế hoạch ([PR105], [PR110], [PR112], [PR114]–[PR118]); lý do từng PR ghi ở Phần 1 | [PR105], [PR110], [PR112], [PR114]–[PR118] |
| Hai điểm sửa ngay trong nhật ký AI tuần 8: trường model có dấu chấm thừa ở cuối; phần của Trần Đức Tùng chưa có mã phiên | **Mã phiên: Đạt:** đã bổ sung 3 phiên của Trần Đức Tùng vào phụ lục ([PR125]) | [PR125] |
| Tuần 9: chạy đủ T1–T7 trên web thật | **Đạt:** 7/7 ca đạt, đã dọn bài nộp thử; sửa thêm lỗi "Hủy nộp" phát hiện khi thử | [PR119], [PR120] |
| Tuần 9: thử G4 trên điện thoại thật | **Đạt:** rà khổ hẹp các vai trò còn lại, sửa 3 chỗ cuộn ngang; ảnh trên Android và iPhone, 9/9 mục không cuộn ngang | [PR124], [PR128] |
| Tuần 9: xử lý lỗi `BrokenPipeError` (API trả 500) theo mục 5 kế hoạch | **Đạt:** bản sửa có ca kiểm thử, đã cài; từ lúc cài đến lúc đo T+30 không còn mã 500 do lỗi này. Theo dõi tiếp ở việc đóng mốc T+30 tuần 10 | [PR106], [PR122] |
| Tuần 9: chuẩn bị mốc T+30 (khoảng 04/12) | **Đạt:** đã đo T+30, thử khôi phục đạt, điền cột T+30 bảng 8.4 và kết luận 8.6 (1/5 điều kiện đạt); giám sát truy cập từ ngoài đã có, chưa đủ số liệu, đóng ở tuần 10 | [PR122] |

---

## Phần 4. Tình trạng các việc trong kế hoạch tuần 9

| # | Việc | Người phụ trách | Tình trạng | Minh chứng |
|---|---|---|---|---|
| 1 | Cập nhật GitHub vào server và xóa 28 GB sách đã gỡ trong `library/removed` | Trương Thanh Vui | **Đạt:** Trương Thanh Vui báo nhóm đã cập nhật; xóa 398 PDF (khoảng 28 GB), danh mục lưu lại | [PR100] |
| 2 | Triển khai phạm vi [D3] mục 9, 13, 17, 18: mỗi mục ghi "làm ở tuần nào" hoặc "không làm trong đợt này" kèm lý do | Cả nhóm | **Đạt một phần:** mục 9 (Vite + JSX + ESLint) đã làm và cập nhật [D3] ([PR103], [PR104], [PR121]). **Còn lại:** mục 13 (Playwright), 17 (PWA), 18 (lớp thật, KPI) chưa cập nhật cột "Quyết định" và "Tuần" trong [D3]; chuyển sang tuần 10 | [PR103], [PR104], [PR121] |
| 3 | Việc 7 tuần 8: thử nhập danh sách lớp CSV/Excel trên web thật | Trần Đức Tùng (Trương Thanh Vui review) | **Đạt:** 11/11 ca đạt; đã dọn tài khoản thử; Trương Thanh Vui Approve và gộp | [PR108] |
| 4 | Việc 8 tuần 8: thử tay 7 ca T1–T7 trên web thật | Nguyễn Thanh Tùng (Trần Đức Tùng review); thực tế Trương Thanh Vui thực hiện | **Đạt:** sửa lỗi "Hủy nộp"; 7/7 ca T1–T7 đạt trên web thật, ghi trong `docs/kiem-thu/ra-soat-d3-muc-15-16-tuan-8.md`; đã dọn bài nộp thử; Trần Đức Tùng Approve và gộp [PR109], Nguyễn Thanh Tùng review và gộp [PR119], [PR120] | [PR109], [PR119], [PR120] |
| 5 | Sửa API không trả mã 500 khi trình duyệt ngắt kết nối (`BrokenPipeError`), xong trước mốc T+30 | Trương Thanh Vui (Nguyễn Thanh Tùng review); thực tế Trần Đức Tùng review | **Đạt:** PR có ca kiểm thử; đã cài, nhật ký không còn mã 500 do lỗi này; Trần Đức Tùng Approve và gộp | [PR106] |
| 6 | Mốc T+30: kiểm tra sức khỏe máy chủ, thử khôi phục; giám sát truy cập từ ngoài có sẵn ở mốc này | Trương Thanh Vui | **Đạt:** thử khôi phục đạt; cột T+30 bảng 8.4 và kết luận 8.6 đã điền (1/5 điều kiện đạt); giám sát truy cập từ ngoài đã có, tỷ lệ truy cập chưa đủ số ngày, đóng ở tuần 10; Trần Đức Tùng Approve và gộp | [PR122] |
| 7 | Bản sao lưu ngoài mới lên Google Drive | Trương Thanh Vui chép; Nguyễn Thanh Tùng tải lên (Trần Đức Tùng review); thực tế Trương Thanh Vui review | **Đạt:** bản sao lưu 26/11 và 30/11 (có PDF kho sách) đã lên Google Drive, tài liệu 15 có link và ngày của bản mới; Trương Thanh Vui Approve và gộp | [PR111] |
| 8 | Cập nhật [D05] mục 4, 5.1, 7 và [D3] mục 5, 11, 15 theo máy chủ riêng | Trần Đức Tùng (Nguyễn Thanh Tùng review) | **Đạt:** [D05] không còn mục "Chưa làm"; [D3] mô tả đúng hệ thống đang chạy; Nguyễn Thanh Tùng Approve và gộp | [PR101] |
| 9 | Nhật ký AI và báo cáo tuần 9 | Cả nhóm | **Đạt:** mỗi thành viên gửi phần của mình, tổng hợp thành bản chung; nhật ký AI ghi đủ mã phiên, model và nhãn commit của cả ba thành viên; báo cáo có link commit, PR, tệp và phản hồi nhận xét của thầy tuần 8 (Phần 3) | [PR129], [Nhật ký AI tuần 9], [Báo cáo tuần 9] |
| 10 | Việc 12 tuần 8, phần còn lại: G4 trên điện thoại thật, rà khổ hẹp các vai trò còn lại | Nguyễn Thanh Tùng (Trần Đức Tùng review) | **Đạt:** sửa 3 chỗ cuộn ngang; ảnh trên Android và iPhone, 9/9 mục không cuộn ngang (Trương Thanh Vui chụp lại trang Chương trình ĐT); Trần Đức Tùng Approve và gộp [PR124], [PR128], Trương Thanh Vui gộp [PR126] | [PR124], [PR126], [PR128] |
| 11 | Việc 6 tuần 8: xác nhận không còn sách chưa rõ giấy phép trên web | Trần Đức Tùng | **Đạt:** đã rà trang Thư viện trên web thật, không còn sách chưa rõ giấy phép (dòng xác nhận ở Phần 2) | [PR78] |
| 12 | [D3] mục 17: PWA tối thiểu | Nguyễn Thanh Tùng (Trần Đức Tùng review); thực tế Trương Thanh Vui review | **Đạt một phần:** có PR (manifest, cài lên màn hình, nhắc deadline khi trang đang mở), kiểm thử trên máy đạt, lý do dời thông báo đẩy khi đóng ứng dụng đã ghi; Trương Thanh Vui Approve và gộp. **Còn lại:** ảnh thử trên điện thoại thật | [PR127] |
| 13 | Kiểm tra bảo mật trước nghiệm thu | Trương Thanh Vui, Trần Đức Tùng (Nguyễn Thanh Tùng review) | **Đạt:** Trương Thanh Vui thực hiện; biên bản 08 mục 6.7 và quy ước 02 mục 5 đã điền; Nguyễn Thanh Tùng Approve và gộp [PR107], Trần Đức Tùng gộp [PR123] | [PR107], [PR123] |
| 14 | Việc 7 tuần 8, phần còn lại: đọc thẳng `.xlsx` hoặc ghi lý do | Trần Đức Tùng (Trương Thanh Vui review) | **Đạt:** chọn ghi lý do; có tài liệu đánh giá khả thi riêng, [D3] mục 14 dẫn link; Trương Thanh Vui Approve và gộp | [PR113] |

**Việc định kỳ theo quy ước 02:** đã làm; kiểm tra sức khỏe máy chủ cùng lúc với việc 1 và ở mốc T+30 (việc 6).

---

## Phần 5. Kế hoạch tuần 10 (07/12 – 12/12/2026)

Kế hoạch lấy từ các mục chưa xong ở [Bảng 2] (nhận xét GVHD, GVPB) và [D3] (giữ, bỏ, sửa, thêm), cùng các việc dời của tuần 9. Các mục đã làm xong trước đó không đưa lại. Việc có sửa mã làm trước, để các tuần sau chỉ còn sửa lỗi và báo cáo.

**Thứ tự chung:** việc có sửa mã (việc 1–4) làm từ đầu tuần; việc thử trên web thật chỉ làm sau khi Trương Thanh Vui báo đã cập nhật GitHub vào server. Chỉ cài lên máy chủ mã đã gộp vào `master`.

**Nhóm A: bắt buộc**

| # | Công việc | Người phụ trách | Kết quả cần đạt |
|---|---|---|---|
| 1 | Kiểm thử đầu cuối bằng Playwright cho luồng chính (đăng nhập, nộp bài, làm trắc nghiệm), chạy trong CI ([Bảng 2] mục 7; [D3] mục 13) | Trần Đức Tùng | PR có ca Playwright chạy trong CI, hoặc [D3] mục 13 ghi "không làm trong đợt này" kèm lý do |
| 2 | Dọn phần kiểm thử Firestore còn sót sau khi chuyển sang máy chủ riêng: CI vẫn chạy `npm run test:rules` (Emulator trên `firestore.rules`) dù máy chủ không dùng tệp này; gồm `firestore.rules`, `firebase.json`, `tests/firestore.rules*.test.mjs`, `scripts/mutate.mjs` và hai lệnh `test:rules` trong `package.json`. **Không** đổi `utils/firebase.js` (`initFirebase()` nay là lớp gọi API, chỉ giữ tên cũ) ([Bảng 2] mục 8; [D3] mục 5, 21) | Trần Đức Tùng | PR bỏ phần không còn dùng hoặc ghi lý do giữ; `test:logic`, `server-tests` và CI đạt; [D3] mục 5, 21 không còn nhắc rules test |
| 3 | Hoàn tất phần mã sau khi chuyển Vite: sửa `scripts/van-hanh/trien-khai-tu-may-ca-nhan.ps1` chạy được trên PowerShell 5.1; xử lý 41 cảnh báo ESLint (đếm trên `master` `441fb06`) theo từng tệp, không sửa hàng loạt; đo lại LCP và Lighthouse ([Bảng 2] mục 6; [D3] mục 9) | Trương Thanh Vui | PR sửa script và cảnh báo, CI đạt; số đo LCP, Lighthouse so với số cũ (2,9 s; 72/100) ghi vào [D3] mục 9 |
| 4 | Tìm nguyên nhân 10 lượt `GET sharedData/global` trả 403 từ 30/11, liên quan phân quyền đọc theo môn ([D3] mục 7) | Trương Thanh Vui | Nguyên nhân ghi vào [báo cáo 01] mục 8.4h; nếu do lỗi mã thì có PR sửa kèm ca kiểm thử |
| 5 | Vẽ lại sơ đồ lớp, tuần tự, hoạt động theo kiến trúc máy chủ riêng (hiện chỉ có Use Case, DFD mới; [Bảng 2] mục 2, TC2 phân tích thiết kế) | Trần Đức Tùng | Sơ đồ trong `docs/so do/`, khớp hệ thống đang chạy |
| 6 | Đóng mốc T+30 ([báo cáo 01] mục 8.6): tỷ lệ truy cập từ ngoài sau đủ 7 ngày (khoảng 08–10/12); xác nhận không còn mã 500 sau bản sửa [PR106]; đo lại RSS của API (127 MB, ngưỡng 60 MB) sau vài ngày không triển khai | Trương Thanh Vui | Điều kiện 4 có tỷ lệ truy cập ≥ 99% hoặc ghi rõ số đo được; mã 500 và RSS có kết luận; kết luận 8.6 cập nhật |
| 7 | [D3] mục 17: PWA đã làm ở tuần 9 ([PR127]), chỉ cập nhật [D3], không làm lại; ghi lý do dời thông báo đẩy khi đóng ứng dụng ([Bảng 2] mục 11) | Nguyễn Thanh Tùng | [D3] mục 17 ghi đã làm, dẫn [PR127] và phần còn thiếu |
| 8 | [D3] mục 18: thử bản thu nhỏ với một nhóm sinh viên, đo KPI (thầy đã chấp nhận làm minh chứng bước đầu) ([Bảng 2] mục 3) | Nguyễn Thanh Tùng | Biên bản thử ghi rõ số người, thời gian và phản hồi; [D3] mục 18 dẫn link biên bản |
| 9 | Nhật ký AI và báo cáo tuần 10: mỗi thành viên gửi phần của mình (việc đã làm, tự đánh giá, nhật ký AI có mã phiên), tổng hợp thành bản chung | Cả nhóm | `docs/ai-log/tuan-10.md` và `docs/bao-cao-tuan/tuan-10.md`; báo cáo có link commit, PR, tệp; Phần 3 phản hồi đủ nhận xét của thầy tuần 9 |

**Nhóm B: làm khi nhóm A đúng tiến độ**

| # | Công việc | Người phụ trách | Kết quả cần đạt |
|---|---|---|---|
| 10 | Cập nhật tình trạng các mục còn để trống: [D3] mục 3, 4, 12 chưa ghi "đã làm"; mục 12 ghi rõ phần triển khai làm thủ công bằng `deploy.sh --prebuilt` và lý do (máy chủ không có Node); thêm cột "Tình trạng" cho [Bảng 2] | Nguyễn Thanh Tùng | Mỗi mục [D3] và [Bảng 2] có tình trạng và minh chứng |
| 11 | Tài liệu kiến trúc tổng quan và bảng phân công module, mỗi thành viên giải thích được phần mình phụ trách ([Bảng 2] mục 2) | Nguyễn Thanh Tùng | Tài liệu trong `docs/thiet-ke/`, có tên người phụ trách từng module |
| 12 | Theo dõi ổ đĩa mới: đọc lại chỉ số SMART 193 để tính tốc độ; chọn và cài cách nhận cảnh báo `smartd` (máy chủ thiếu `/usr/bin/mail`) | Trương Thanh Vui | Tốc độ chỉ số 193 ghi vào [báo cáo 01]; `smartd` gửi được cảnh báo thử |
| 13 | Cài 6 gói chờ trên máy chủ vào lúc ít người dùng, khởi động lại có kế hoạch nếu cần | Trương Thanh Vui | Không còn gói chờ; web chạy bình thường sau khi cài; ghi vào [báo cáo 01] |


**Xin ý kiến giảng viên:**
1. Kiểm thử tự động ([Bảng 2] mục 7, [D3] mục 13): nhận xét ban đầu đề xuất kiểm thử rules trên Emulator. Hiện hệ thống đã chuyển sang máy chủ riêng, `firestore.rules` không còn được dùng; phân quyền nằm ở máy chủ và đã có bộ kiểm thử máy chủ (`server-tests`) chạy trong CI. Nhóm đề xuất bỏ phần kiểm thử rules, thay bằng kiểm thử máy chủ hiện có cộng thêm vài ca Playwright cho luồng chính (đăng nhập, nộp bài, làm trắc nghiệm). Thầy có đồng ý với cách thay thế này không?
2. Sơ đồ phân tích thiết kế ([Bảng 2] mục 2): do thời gian còn lại không nhiều, nhóm dự kiến vẽ một sơ đồ lớp tổng quát, cùng sơ đồ tuần tự và sơ đồ hoạt động cho 3 luồng chính nêu trên, thay vì vẽ cho tất cả chức năng. Thầy có chấp nhận phạm vi này không?
3. [D3] mục 17 (PWA): nhóm đã làm manifest, cài lên màn hình điện thoại và nhắc deadline khi trang đang mở ([PR127]). Phần thông báo đẩy khi đã đóng ứng dụng cần thêm phần gửi thông báo từ máy chủ và tác vụ chạy định kỳ, nên nhóm đề xuất dời ra ngoài phạm vi đợt này và ghi lý do trong [D3]. Thầy có đồng ý xem phần đã làm là đủ cho mục 17 không?

---

## Phần 6. Khai báo công cụ AI

Trong tuần 9, nhóm sử dụng Claude Code (Anthropic): Claude Opus 5.5 (Nguyễn Thanh Tùng cả 5 phiên; Trần Đức Tùng 1 phiên; Trương Thanh Vui 1 phiên: bảng điểm toàn khóa và khóa xét tốt nghiệp) và Claude Sonnet 5.5 (Trương Thanh Vui 6 phiên còn lại), cho các việc sau:
- cập nhật máy chủ, xóa sách đã gỡ; ESLint, Vite + JSX và cập nhật [D3] mục 9; sửa API trả mã 500; mốc T+30 và giám sát truy cập từ ngoài; chép bản sao lưu; kiểm tra bảo mật trước nghiệm thu (Trương Thanh Vui);
- thử tay T1–T7 trên web thật và sửa lỗi "Hủy nộp"; đưa bản sao lưu lên Google Drive; rà khổ hẹp, sửa cuộn ngang và thử G4 trên điện thoại thật; PWA tối thiểu (Nguyễn Thanh Tùng); dọn bài nộp thử, chạy lại T1–T7 và chụp lại trang Chương trình ĐT (Trương Thanh Vui);
- hướng dẫn thử nhập danh sách lớp trên web thật và soạn tệp kết quả; cập nhật [D05], [D3] theo mã máy chủ; soạn tài liệu đánh giá khả thi đọc thẳng `.xlsx` (Trần Đức Tùng);
- phần ngoài kế hoạch: sửa lỗi "Hủy nộp" (Nguyễn Thanh Tùng); hồ sơ SV-GV, Dashboard theo vai trò, nhập điểm cả lớp, quản lý lớp, bảng điểm toàn khóa và khóa xét tốt nghiệp, logo, trang đăng nhập (Trương Thanh Vui).

Chi tiết từng việc, phần sinh viên tự kiểm tra và các sai sót của AI được ghi trong `docs/ai-log/tuan-09.md`. Commit lệch quy ước nhãn: `fc007df`, `69617ab` ([PR109]) có `Co-Authored-By` nhưng thiếu `[AI]`; tiêu đề [PR109], [PR111], [PR126] thiếu `[AI]` (các commit trong [PR111], [PR126] đủ nhãn). Các commit đã gộp không sửa lịch sử.

---

## Phụ lục A. Commit trong tuần 9

Tổng 47 commit đã gộp vào `master` (tính cả 2 commit gộp `master` vào nhánh có giải xung đột).

### Nguyễn Thanh Tùng

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `fc007df` | 01/12 | Việc 4: kết quả thử tay T1–T7 trên web thật | [PR109] |
| `69617ab` | 01/12 | Việc 4: hoãn dọn bài nộp thử tới khi cập nhật máy chủ | [PR109] |
| `19b4abd` | 01/12 | Ngoài kế hoạch: "Hủy nộp" xóa thật bài nộp, "Cập nhật bài nộp" xóa tệp cũ | [PR119] |
| `2f7bbd2` | 02/12 | Việc 7: ghi hai bản sao lưu mới trên Google Drive vào tài liệu 15 | [PR111] |
| `8b6f18b` | 03/12 | Việc 10: rà khổ hẹp các vai trò còn lại, sửa 3 chỗ cuộn ngang | [PR124] |
| `65cdd1f` | 03/12 | Việc 10: biên bản G4 ghi tình trạng chờ triển khai, hướng dẫn thử trên điện thoại | [PR126] |
| `394bc92` | 03/12 | Việc 10: kết quả thử trên điện thoại thật (Android, iPhone) | [PR126] |
| `febf05a` | 03/12 | Việc 10: hai trang Admin chờ chụp lại | [PR126] |
| `d4a1266` | 03/12 | Việc 12: PWA tối thiểu (manifest, cài lên màn hình, nhắc deadline khi trang đang mở) | [PR127] |
| `1b27b2e` | 03/12 | Việc 12: biên bản PWA ghi tình trạng chờ cập nhật máy chủ | [PR127] |
| `d5f9da0` | 03/12 | Việc 12: kết quả PWA đạt một phần | [PR127] |
| `2649bb7` | 04/12 | Việc 10: chụp lại Quản trị › Bảng điểm, biên bản G4 đạt 9/9 | [PR128] |
| `a4ea1af` | 04/12 | Việc 9: nhật ký AI tuần 9 (cả nhóm) | [PR129] |

### Trần Đức Tùng

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `653f942` | 30/11 | Việc 8: [D05] mục 4, 5.1, 7 và [D3] mục 5, 11, 15 theo máy chủ riêng | [PR101] |
| `7c09b85` | 01/12 | Việc 3: kết quả thử nhập danh sách lớp trên web thật | [PR108] |
| `5564ecf` | 02/12 | Việc 14: lý do không đọc thẳng `.xlsx` ([D3] mục 14) | [PR113] |
| `e625c3d` | 02/12 | Việc 14: tài liệu đánh giá khả thi, [D3] mục 14 dẫn link | [PR113] |
| `c653a0e` | 02/12 | Việc 14: đánh giá công sức theo việc phải làm và độ khó; kết luận trả lời từng ý review | [PR113] |
| `4c9f38e` | 03/12 | Bổ sung mã phiên của Trần Đức Tùng vào nhật ký AI tuần 8 | [PR125] |

### Trương Thanh Vui

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `6655e38` | 30/11 | Việc 1: cập nhật máy chủ, xóa sách đã gỡ; việc 7: chép bản sao lưu ra ổ ngoài | [PR100] |
| `29b8d08` | 30/11 | Việc 1: nhật ký và minh chứng vận hành máy chủ | [PR100] |
| `aa7458d` | 30/11 | Việc 1: kết quả kiểm tra máy chủ | [PR100] |
| `37ea8b9` | 30/11 | Việc 1: xác nhận web chạy tốt | [PR100] |
| `ee54664` | 01/12 | Việc 1: kiểm tra lại máy chủ | [PR102] |
| `50233cf` | 01/12 | Việc 2: ESLint và chạy trong CI ([D3] mục 9, bước 1) | [PR103] |
| `5991cdf` | 01/12 | Việc 2: bật Vite và JSX, triển khai bản dựng ([D3] mục 9, bước 2) | [PR104] |
| `edae4df` | 01/12 | Việc 2: gộp `master` vào nhánh (commit gộp) | [PR104] |
| `6dc121f` | 01/12 | Ngoài kế hoạch: danh sách tài khoản ở Hồ sơ SV-GV, Bảng điểm không còn trống hoặc thiếu | [PR105] |
| `28555cf` | 01/12 | Việc 5: API không trả mã 500 khi trình duyệt ngắt kết nối | [PR106] |
| `da2449a` | 01/12 | Việc 13: kiểm tra bảo mật trước nghiệm thu | [PR107] |
| `5186616` | 02/12 | Ngoài kế hoạch: hồ sơ sinh viên hiện email, SĐT cho giáo viên; bỏ trang của Admin | [PR110] |
| `2f66fa0` | 02/12 | Ngoài kế hoạch: Dashboard theo vai trò | [PR112] |
| `1c9976f` | 02/12 | Ngoài kế hoạch: nhập điểm theo cả lớp, chi tiết xét tốt nghiệp, lọc và xuất CSV | [PR114] |
| `f455e30` | 02/12 | Ngoài kế hoạch: quản lý lớp hiện tất cả sinh viên, tìm kiếm, nhắc việc xét tốt nghiệp | [PR115] |
| `b592844` | 02/12 | Ngoài kế hoạch: bảng điểm toàn khóa nhất quán với xét tốt nghiệp, trang Bảng điểm cho sinh viên | [PR116] |
| `c7bf508` | 02/12 | Ngoài kế hoạch: thêm khóa 2022–2026 làm khóa xét tốt nghiệp | [PR116] |
| `20618c4` | 02/12 | Ngoài kế hoạch: tài liệu bảng điểm toàn khóa, khóa xét tốt nghiệp | [PR116] |
| `bc61ba8` | 02/12 | Ngoài kế hoạch: công nợ khóa xét tốt nghiệp | [PR116] |
| `cbb35db` | 03/12 | Ngoài kế hoạch: thay logo do nhóm thiết kế | [PR117] |
| `b7c9ff5` | 03/12 | Ngoài kế hoạch: bỏ nhãn trạng thái hệ thống, đổi thứ tự Tab trang đăng nhập | [PR118] |
| `3ba4d4a` | 03/12 | Việc 4: gộp `master` vào nhánh sửa lỗi "Hủy nộp", giải xung đột (commit gộp) | [PR119] |
| `d583f50` | 03/12 | Việc 4: biên bản triển khai, dọn bài nộp thử, thử lại T1–T7 (7/7 đạt) | [PR120] |
| `eca5850` | 03/12 | Việc 4: chuẩn hóa tệp minh chứng | [PR120] |
| `eab1a0f` | 03/12 | Việc 2: cập nhật [D3] mục 9 và hai tài liệu kiểm thử | [PR121] |
| `309c2fc` | 03/12 | Việc 6: mốc T+30, điền cột T+30 bảng 8.4 và kết luận 8.6 | [PR122] |
| `d8aab5c` | 03/12 | Việc 13: bổ sung minh chứng bản sao lưu trên Drive vào biên bản 08 mục 6.7 | [PR123] |
| `9d23601` | 04/12 | Việc 10: chụp lại trang Chương trình ĐT trên điện thoại thật | [PR128] |

## Phụ lục B. Review và gộp PR trong tuần 9

| PR | Người mở | Review | Người gộp | Ngày gộp |
|---|---|---|---|---|
| [PR100] | Trương Thanh Vui | Trần Đức Tùng Approve | Trần Đức Tùng | 30/11 |
| [PR101] | Trần Đức Tùng | Nguyễn Thanh Tùng Approve | Nguyễn Thanh Tùng | 30/11 |
| [PR102] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve | Nguyễn Thanh Tùng | 01/12 |
| [PR103] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve | Nguyễn Thanh Tùng | 01/12 |
| [PR104] | Trương Thanh Vui | Trần Đức Tùng Approve | Trần Đức Tùng | 01/12 |
| [PR105] | Trương Thanh Vui | Trần Đức Tùng Approve | Trần Đức Tùng | 01/12 |
| [PR106] | Trương Thanh Vui | Trần Đức Tùng Approve (kế hoạch ghi Nguyễn Thanh Tùng review) | Trần Đức Tùng | 01/12 |
| [PR107] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve | Nguyễn Thanh Tùng | 01/12 |
| [PR108] | Trần Đức Tùng | Trương Thanh Vui Approve | Trương Thanh Vui | 01/12 |
| [PR109] | Nguyễn Thanh Tùng | Trần Đức Tùng Approve | Trần Đức Tùng | 01/12 |
| [PR110] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve | Nguyễn Thanh Tùng | 02/12 |
| [PR111] | Nguyễn Thanh Tùng | Trương Thanh Vui Approve (kế hoạch ghi Trần Đức Tùng review) | Trương Thanh Vui | 02/12 |
| [PR112] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve | Nguyễn Thanh Tùng | 02/12 |
| [PR113] | Trần Đức Tùng | Trương Thanh Vui Approve (sau khi bổ sung tài liệu đánh giá khả thi theo review) | Trương Thanh Vui | 02/12 |
| [PR114] | Trương Thanh Vui | Trần Đức Tùng Approve | Trần Đức Tùng | 02/12 |
| [PR115] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve | Nguyễn Thanh Tùng | 02/12 |
| [PR116] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve | Nguyễn Thanh Tùng | 02/12 |
| [PR117] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve | Nguyễn Thanh Tùng | 03/12 |
| [PR118] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve | Nguyễn Thanh Tùng | 03/12 |
| [PR119] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve (kế hoạch ghi Trần Đức Tùng review) | Nguyễn Thanh Tùng | 03/12 |
| [PR120] | Trương Thanh Vui | Nguyễn Thanh Tùng Approve (kế hoạch ghi Trần Đức Tùng review) | Nguyễn Thanh Tùng | 03/12 |
| [PR121] | Trương Thanh Vui | Trần Đức Tùng Approve: CI, Node 24, các lần cài khớp lịch sử `master`; nhắc bổ sung nguồn cho ý kiến của thầy ở [D3] mục 9 | Trần Đức Tùng | 03/12 |
| [PR122] | Trương Thanh Vui | Trần Đức Tùng Approve: bảng 8.4, 8.4h khớp tệp minh chứng; kết luận 8.6 ghi rõ phần chưa đạt và chưa đo | Trần Đức Tùng | 03/12 |
| [PR123] | Trương Thanh Vui | Trần Đức Tùng Approve: khớp tài liệu 15; phần giới hạn ghi trung thực, không lộ link hay mã tài khoản (kế hoạch ghi Nguyễn Thanh Tùng review) | Trần Đức Tùng | 03/12 |
| [PR124] | Nguyễn Thanh Tùng | Trần Đức Tùng Approve: chỉ đổi style đúng nguyên nhân tràn, không đụng logic lưu điểm hay dữ liệu | Trần Đức Tùng | 03/12 |
| [PR125] | Trần Đức Tùng | Trương Thanh Vui Approve | Trương Thanh Vui | 03/12 |
| [PR126] | Nguyễn Thanh Tùng | Trương Thanh Vui Approve (kế hoạch ghi Trần Đức Tùng review) | Trương Thanh Vui | 04/12 |
| [PR127] | Nguyễn Thanh Tùng | Trương Thanh Vui Approve (kế hoạch ghi Trần Đức Tùng review) | Trương Thanh Vui | 04/12 |
| [PR128] | Trương Thanh Vui | Trần Đức Tùng Approve: ảnh trên điện thoại thật khớp mô tả 7.5–7.6 | Trần Đức Tùng | 04/12 |
| [PR129] | Nguyễn Thanh Tùng | Trương Thanh Vui Approve | Trương Thanh Vui | 04/12 |

## Phụ lục C. Link GitHub

- [PR78] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/78
- [PR100] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/100
- [PR101] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/101
- [PR102] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/102
- [PR103] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/103
- [PR104] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/104
- [PR105] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/105
- [PR106] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/106
- [PR107] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/107
- [PR108] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/108
- [PR109] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/109
- [PR110] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/110
- [PR111] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/111
- [PR112] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/112
- [PR113] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/113
- [PR114] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/114
- [PR115] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/115
- [PR116] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/116
- [PR117] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/117
- [PR118] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/118
- [PR119] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/119
- [PR120] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/120
- [PR121] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/121
- [PR122] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/122
- [PR123] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/123
- [PR124] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/124
- [PR125] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/125
- [PR126] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/126
- [PR127] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/127
- [PR128] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/128
- [PR129] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/129
- [D3] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/03-giu-bo-sua-them.md
- [D05] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/thiet-ke/05-trac-nghiem-tach-dap-an-cham-diem-may-chu.md
- [Bảng 2] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/01-nhan-xet-gvhd-gvpb.md
- [báo cáo 01] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/01-bao-cao-suc-khoe-may-chu.md
- [Nhật ký AI tuần 9] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/ai-log/tuan-09.md
- [Báo cáo tuần 9] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tuan/tuan-09.md

[PR78]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/78
[PR100]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/100
[PR101]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/101
[PR102]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/102
[PR103]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/103
[PR104]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/104
[PR105]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/105
[PR106]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/106
[PR107]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/107
[PR108]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/108
[PR109]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/109
[PR110]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/110
[PR111]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/111
[PR112]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/112
[PR113]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/113
[PR114]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/114
[PR115]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/115
[PR116]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/116
[PR117]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/117
[PR118]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/118
[PR119]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/119
[PR120]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/120
[PR121]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/121
[PR122]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/122
[PR123]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/123
[PR124]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/124
[PR125]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/125
[PR126]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/126
[PR127]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/127
[PR128]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/128
[PR129]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/129
[D3]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/03-giu-bo-sua-them.md
[D05]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/thiet-ke/05-trac-nghiem-tach-dap-an-cham-diem-may-chu.md
[Bảng 2]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/01-nhan-xet-gvhd-gvpb.md
[báo cáo 01]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/01-bao-cao-suc-khoe-may-chu.md
[Nhật ký AI tuần 9]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/ai-log/tuan-09.md
[Báo cáo tuần 9]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tuan/tuan-09.md
