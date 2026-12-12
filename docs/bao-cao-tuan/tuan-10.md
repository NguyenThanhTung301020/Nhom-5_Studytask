# Báo cáo tuần 10

**Đề tài:** Xây dựng website quản lý deadline học tập cho sinh viên (sản phẩm: StudyTask)  
**GVHD:** TS. Huỳnh Xuân Phụng  
**Nhóm:**  
- Nguyễn Thanh Tùng (24TX810027)  
- Trần Đức Tùng (24TX810026)  
- Trương Thanh Vui (24TX810021)  

**Thời gian:** 07/12 – 12/12/2026

**Repo GitHub (public):** https://github.com/NguyenThanhTung301020/Nhom-5_Studytask  

---

## Phần 1. Tóm tắt

- **Nguyễn Thanh Tùng:** cập nhật [D3] mục 17, thử PWA trên điện thoại Android thật ([PR140], [PR142]); soạn hướng dẫn và biên bản thử nghiệm nhóm sinh viên, có 12 lượt trả lời khảo sát, chưa đo KPI thao tác ([PR141], [PR146]); ghi tình trạng và minh chứng cho [D3] mục 3, 4, 12 và cả 11 nhận xét của [Bảng 2] ([PR149]); viết tài liệu kiến trúc tổng quan, đề xuất bảng phân công 16 module ([PR150]); kiểm tra, phê duyệt và gộp [PR130], [PR131], [PR132], [PR137], [PR139], [PR143], [PR145], [PR147].
- **Trần Đức Tùng:** viết kiểm thử đầu-cuối Playwright cho 3 luồng chính, chạy trong CI, 3/3 ca đạt ([PR135]); bỏ kiểm thử rules Firestore, thay bằng kiểm thử máy chủ, thêm 37 ca về quyền quy chế điểm, học phí, chương trình đào tạo, khóa luận ([PR137]); vẽ mới 7 sơ đồ lớp, tuần tự, hoạt động và cập nhật 8 sơ đồ Use Case, DFD theo hệ thống hiện tại ([PR143]); kiểm tra, phê duyệt và gộp [PR133], [PR134], [PR136], [PR140], [PR141], [PR146], [PR148], [PR149], [PR150].
- **Trương Thanh Vui:** sửa script triển khai chạy được trên PowerShell 5.1, xử lý cảnh báo ESLint theo từng tệp, đo lại LCP và Lighthouse ([PR133], [PR134]); tìm nguyên nhân các lượt 403 `GET sharedData/global`, kết luận không phải lỗi mã ([PR132]); nâng các gói chờ trên máy chủ, còn 0 gói ([PR132]); đóng mốc T+30 với kết luận 2/5 điều kiện đạt, cài cảnh báo `smartd` qua email ([PR147]); kiểm tra, phê duyệt và gộp [PR135], [PR138], [PR142], [PR144].

**Ngoài kế hoạch** (không tính vào khối lượng theo kế hoạch; phát sinh khi thử trên web thật, khi rà lại [Bảng 2] hoặc để giữ hệ thống nhất quán):
- Nguyễn Thanh Tùng: sửa khung thông báo tràn mép màn hình trên điện thoại ([PR138]); sửa số liệu sai và thứ tự việc cần làm ở Dashboard, Deadline, Trắc nghiệm, Môn học, phát hiện khi chạy thử việc 8 ([PR144]); sinh viên không còn đọc được cả danh sách tài khoản (nhận xét số 4 của GVPB), đã có ca kiểm thử, chưa cài lên máy chủ ([PR148]).
- Trần Đức Tùng: sửa giao diện trang Quy chế điểm, thay danh sách môn dài bằng ô chọn có tìm kiếm, gọn hơn trên máy tính và điện thoại ([PR145]).
- Trương Thanh Vui: trang Thống kê lọc theo học kỳ, biểu đồ theo môn dạng thanh ngang ([PR131]); quyền đăng Tin tức và Thông báo theo đơn vị, có tệp đính kèm và lưu trữ công văn ([PR136]); liên hệ phòng ban và giảng viên, gửi kèm tệp minh chứng ([PR139]).

---

## Phần 2. Tự đánh giá của các thành viên

### 2.1. Nguyễn Thanh Tùng

**Việc làm được:**
- Việc 7: cập nhật [D3] mục 17 theo mã thực tế, dẫn [PR127] và lý do dời thông báo đẩy ([PR140], Trần Đức Tùng kiểm tra, phê duyệt và gộp). Bổ sung phần còn thiếu của tuần 9: thử trên điện thoại Android thật, cài lên màn hình, mở như ứng dụng, nhận thông báo nhắc deadline và bấm mở trang Deadline đều đạt, có 6 ảnh; chưa thử iPhone vì nhóm không có máy ([PR142], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Việc 10: [D3] mục 3, 4 ghi đã làm kèm minh chứng; mục 12 ghi đã có CI, chưa tự động triển khai, và lý do triển khai thủ công bằng `deploy.sh --prebuilt`; [Bảng 2] có cột "Tình trạng" cho cả 11 nhận xét ([PR149], Trần Đức Tùng kiểm tra, phê duyệt và gộp).
- Ngoài kế hoạch: [PR138], [PR144], [PR148] như nêu ở Phần 1. Phần sửa ở [PR144], [PR148] cần thử lại trên web thật sau khi máy chủ cập nhật.

**Việc đạt được một phần:**
- Việc 8, [D3] mục 18: soạn hướng dẫn thử nghiệm gồm 9 nhiệm vụ và phiếu khảo sát ([PR141]); biên bản ghi đủ số người, thời gian, phản hồi theo yêu cầu của thầy, lấy từ khảo sát người dùng đã có: 12 lượt trả lời, 11 người tự khai là sinh viên; điểm trung bình của sinh viên từ 3,91 đến 4,55 trên 5 ([PR146], Trần Đức Tùng kiểm tra, phê duyệt và gộp). **Còn thiếu:** chưa tổ chức buổi thử có quan sát, chưa đo tỉ lệ hoàn thành, thời gian thao tác, thời gian tra cứu, tỉ lệ nộp đúng hạn.
- Việc 11: tài liệu `docs/thiet-ke/08` có sơ đồ kiến trúc, luồng đăng nhập, luồng dữ liệu, phân quyền, triển khai, kiểm thử và hướng dẫn giải thích module cho từng thành viên ([PR150], Trần Đức Tùng kiểm tra, phê duyệt và gộp). **Còn thiếu:** bảng phân công module mới là bản đề xuất, ba thành viên chưa xác nhận.

### 2.2. Trần Đức Tùng

**Việc làm được:**
- Việc 1: kiểm thử đầu-cuối bằng Playwright trên bản dựng thực tế và API Python tạm thời với 3 luồng: đăng nhập (mật khẩu sai bị từ chối, mật khẩu đúng đăng nhập thành công), sinh viên nộp bài PDF, sinh viên làm trắc nghiệm và máy chủ chấm điểm. Cả 3/3 ca đều đạt, được chạy trong CI ở job `e2e`; nhóm lập biên bản và cập nhật [D3] mục 13 ([PR135], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Việc 2: bỏ `firestore.rules`, `firebase.json`, hai tệp kiểm thử rules, hai script và ba gói Firebase; bỏ bước Java và Emulator trong CI. Phần thay thế: viết `tests/server/test_module_roles.py` 37 ca, đưa đủ các bộ kiểm thử máy chủ vào CI. `test`, `server-tests`, `e2e` đều đạt; [D3] mục 5, 13, 21 và [Bảng 2] mục 7 cập nhật; không đổi `utils/firebase.js` ([PR137], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Việc 5: vẽ mới 1 sơ đồ lớp tổng quát, 3 sơ đồ tuần tự và 3 sơ đồ hoạt động cho ba luồng đăng nhập, nộp bài tập, làm trắc nghiệm, đúng phạm vi thầy chấp thuận; cập nhật sơ đồ Use Case và 7 sơ đồ DFD theo kiến trúc máy chủ riêng; bỏ các bản cũ ([PR143], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Ngoài kế hoạch: sửa giao diện trang Quy chế điểm, chọn môn bằng ô mở ra có tìm kiếm; chỉ đổi giao diện, không đổi cách tính điểm hay phân quyền ([PR145], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Kiểm tra, phê duyệt và gộp: script triển khai và cảnh báo ESLint ([PR133]), số đo Lighthouse ([PR134]), quyền đăng tin và biểu mẫu ở máy chủ ([PR136]), [D3] mục 17 ([PR140]), tài liệu và kết quả thử nghiệm nhóm sinh viên ([PR141], [PR146]), thu hẹp danh sách tài khoản ([PR148]), tình trạng [D3] và [Bảng 2] ([PR149]), tài liệu kiến trúc ([PR150]).

### 2.3. Trương Thanh Vui

**Việc làm được:**
- Việc 3: sửa `trien-khai-tu-may-ca-nhan.ps1` để tương thích với PowerShell 5.1 và chạy thử thành công trên máy chủ; xử lý cảnh báo ESLint theo từng tệp, giảm từ 41 xuống còn 1 cảnh báo. Cảnh báo còn lại nằm trong tệp kiểm thử rules, sau đó được loại bỏ khi thực hiện việc 2. Nhóm đo lại bằng Lighthouse: thiết bị di động đạt 89/100, LCP 3,46 s; máy tính đạt 99/100, LCP 0,77 s. LCP trên thiết bị di động chưa cải thiện so với số liệu cũ 2,9 s; kết quả đã được ghi rõ tại [D3] mục 9 ([PR133], [PR134], Trần Đức Tùng kiểm tra, phê duyệt và gộp).
- Việc 4: phân tích nguyên nhân các yêu cầu `GET sharedData/global` trả về HTTP 403. Ghi nhận tổng cộng 12 lượt: 10 lượt do script kiểm thử `smoke_live.py` gửi yêu cầu khi chưa đăng nhập và 2 lượt do điện thoại bị mất phiên đăng nhập. Các trường hợp này không liên quan đến phân quyền đọc dữ liệu theo môn học nên không cần sửa mã nguồn; kết quả được ghi tại [báo cáo 01] mục 8.4h ([PR132], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Việc 12: ghi nhận các chỉ số hoạt động của ổ đĩa và tốc độ ghi vào [báo cáo 01] mục 8.4i; kiểm tra thành công việc gửi cảnh báo thử qua email bằng `smartd` ([PR147], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Việc 13: nâng các gói chờ trên máy chủ, còn 0 gói; web chạy bình thường sau khi cài, không cần khởi động lại máy ([PR132]).

**Việc đạt được một phần:**
- Việc 6: tổng hợp kết quả mốc T+30, hiện kết luận có 2/5 điều kiện đạt. Tỷ lệ truy cập từ bên ngoài đạt 100%; không ghi nhận mã HTTP 500 trong khoảng 7,9 ngày liên tục kể từ khi triển khai bản sửa [PR106]. [Báo cáo 01] mục 8.4i và 8.6 đã được cập nhật ([PR147]). **Còn thiếu:** RSS của API vẫn vượt ngưỡng; nhóm chưa có đủ số liệu đo trong điều kiện máy chủ không triển khai bản cập nhật trong vài ngày và chưa xác định được nguyên nhân.

---

## Phần 3. Phản hồi nhận xét của giảng viên

| Ý kiến của thầy | Thực tế tuần 10 | Minh chứng |
|---|---|---|
| (1a) Đồng ý bỏ kiểm thử rules Firestore, thay bằng bộ test máy chủ trong CI cùng vài ca Playwright luồng chính | **Đạt:** đã bỏ kiểm thử rules; CI chạy đủ bộ kiểm thử máy chủ (thêm 37 ca về quyền) và 3 ca Playwright (đăng nhập, nộp bài, làm trắc nghiệm) | [PR135], [PR137] |
| (1b) Chấp thuận phạm vi sơ đồ: một sơ đồ lớp tổng quát, sơ đồ tuần tự và hoạt động cho 3 luồng chính | **Đạt:** vẽ đủ 1 sơ đồ lớp, 3 sơ đồ tuần tự, 3 sơ đồ hoạt động; cập nhật thêm Use Case và DFD | [PR143] |
| (1c) Đồng ý dời thông báo đẩy khi đóng ứng dụng ra ngoài phạm vi đợt này, phần đã thực hiện trong mục 17 đã hoàn tất | **Đạt về phần kỹ thuật:** [D3] mục 17 đã ghi phần hoàn thành và phần được dời; có ảnh thử nghiệm trên điện thoại Android thật. **Còn lại:** [D3] mục 17 và [Bảng 2] mục 11 vẫn ghi "chờ ý kiến"; nhóm dự kiến cập nhật cách ghi trạng thái trong tuần 11 theo ý kiến của thầy | [PR140], [PR142] |
| (2) Thử nghiệm bản thu nhỏ với sinh viên phải làm trong tuần 10, ghi đủ số người, thời gian, phản hồi | **Đạt một phần:** biên bản ghi đủ ba thông tin: 12 lượt trả lời (11 người tự khai là sinh viên, 1 người tự khai là giảng viên), ngày 26/11/2026 từ 14:57 đến 15:19, kèm phản hồi. Số liệu lấy từ khảo sát nhóm bạn ngoài lớp đã làm ở tuần 8; tuần 10 nhóm chưa mời được người thử trực tiếp nên chưa có buổi thử mới và chưa đo KPI thao tác, chuyển tuần 11 | [PR141], [PR146], [biên bản thử nghiệm] |
| (3) Trích số cảnh báo ESLint kèm commit đếm; xử lý theo từng tệp; đo lại LCP và Lighthouse so với 2,9 s, 72 | **Đạt về việc thống kê và xử lý cảnh báo:** `c96c3a3`: 0 lỗi, 41 cảnh báo; `10786d4` (sau [PR133]): 0 lỗi, 1 cảnh báo; `8938832` (sau [PR150]): 0 lỗi, 0 cảnh báo. Kết quả Lighthouse: di động 89/100, LCP 3,46 s; máy tính 99/100, LCP 0,77 s. Điểm Lighthouse cao hơn 72; **LCP di động chưa cải thiện so với 2,9 s**. Do số liệu cũ không ghi rõ điều kiện đo nên phép so sánh LCP chỉ mang tính tham khảo. | [PR133], [PR134], [PR137] |
| (4) Đóng mốc T+30: đủ 4 điều kiện còn lại kèm số liệu | **Đạt một phần:** báo cáo hiện mô tả số liệu của 4 điều kiện và kết luận chung là 2/5 điều kiện đạt. Điều kiện 4 **đạt**: tỷ lệ truy cập từ bên ngoài đạt 100% trong khoảng 6,8 ngày. Điều kiện 1 **chưa đạt**: có 1 lần gián đoạn do mất điện ngày 22/11. Điều kiện 2 **chưa đạt** nếu tính toàn bộ kỳ theo dõi (62 mã HTTP 500), mặc dù có khoảng 7,9 ngày liên tục không phát sinh mã HTTP 500 kể từ khi triển khai [PR106]. Điều kiện 3 **chưa đạt**: RSS của API là 146 MB, vượt ngưỡng 60 MB và chưa rõ nguyên nhân. Điều kiện thứ 5 chưa được mô tả cụ thể trong đoạn tổng hợp này, cần đối chiếu với [báo cáo 01] mục 8.6 trước khi nộp. | [PR147], [báo cáo 01] mục 8.6 |
| Việc ngoài kế hoạch ghi riêng, không tính khối lượng là đúng, nhưng 8 PR một tuần là nhiều | Nhóm tiếp thu ý kiến của thầy. Các PR ngoài kế hoạch chủ yếu phát sinh do nhóm phát hiện lỗi và điểm chưa phù hợp khi triển khai, sử dụng trên web thật nên xử lý luôn; nhóm không có ý làm thay phần việc của thành viên khác hay tự ý đẩy nhanh tiến độ khi chưa xin phép thầy. Từ tuần 11, nhóm hạn chế việc ngoài kế hoạch, không mở thêm chức năng mới; lỗi mới phát hiện sẽ được ghi nhận, phân công cho các thành viên còn lại và đưa vào kế hoạch tuần. Các việc ngoài kế hoạch của tuần 10 nêu riêng ở Phần 1, không tính vào khối lượng | [PR131], [PR136], [PR138], [PR139], [PR144], [PR145], [PR148] |

---

## Phần 4. Tình trạng các việc trong kế hoạch tuần 10

| # | Việc | Người phụ trách | Tình trạng | Minh chứng |
|---|---|---|---|---|
| 1 | Kiểm thử đầu-cuối bằng Playwright cho các luồng chính và chạy trong CI | Trần Đức Tùng | **Đạt:** 3/3 ca kiểm thử đạt, chạy trong CI (job `e2e`); [D3] mục 13 đã cập nhật; Trương Thanh Vui phê duyệt và gộp | [PR135] |
| 2 | Loại bỏ phần kiểm thử Firestore không còn sử dụng | Trần Đức Tùng | **Đạt:** đã loại bỏ phần không còn sử dụng và thay bằng kiểm thử máy chủ; `test:logic`, `server-tests` và CI đều đạt; [D3] mục 5, 13, 21 đã cập nhật; Nguyễn Thanh Tùng phê duyệt và gộp | [PR137] |
| 3 | Hoàn tất phần mã sau khi chuyển Vite: script PowerShell 5.1, cảnh báo ESLint, đo lại LCP và Lighthouse | Trương Thanh Vui | **Đạt về các đầu việc đã triển khai:** script đã chạy thành công trên máy chủ; cảnh báo ESLint giảm từ 41 xuống 1 sau [PR133] và về 0 sau việc 2; số đo được ghi tại [D3] mục 9. LCP di động chưa cải thiện; Trần Đức Tùng phê duyệt và gộp | [PR133], [PR134] |
| 4 | Phân tích nguyên nhân các lượt `GET sharedData/global` trả về HTTP 403 | Trương Thanh Vui | **Đạt:** đã phân tích 12 lượt ghi nhận; nguyên nhân được trình bày tại [báo cáo 01] mục 8.4h. Đây không phải lỗi mã nguồn nên không có PR sửa; Nguyễn Thanh Tùng phê duyệt và gộp | [PR132] |
| 5 | Vẽ lại sơ đồ lớp, tuần tự và hoạt động theo kiến trúc máy chủ riêng | Trần Đức Tùng | **Đạt:** đã tạo 7 sơ đồ mới và cập nhật 8 sơ đồ Use Case, DFD trong thư mục tài liệu thiết kế; Nguyễn Thanh Tùng phê duyệt và gộp | [PR143] |
| 6 | Đóng mốc T+30: tỷ lệ truy cập từ bên ngoài, mã HTTP 500 và RSS của API | Trương Thanh Vui | **Đạt một phần:** tỷ lệ truy cập từ bên ngoài đạt 100%; không phát sinh mã HTTP 500 trong khoảng 7,9 ngày liên tục kể từ khi triển khai [PR106]; kết luận tại mục 8.6 là 2/5 điều kiện đạt. **Còn lại:** RSS của API vẫn vượt ngưỡng và cần đo thêm trong điều kiện không triển khai bản cập nhật; Nguyễn Thanh Tùng phê duyệt và gộp | [PR147] |
| 7 | [D3] mục 17: cập nhật theo phần PWA đã thực hiện và ghi rõ lý do dời thông báo đẩy | Nguyễn Thanh Tùng | **Đạt về phần kỹ thuật:** [D3] mục 17 đã cập nhật và có ảnh thử nghiệm trên Android; Trần Đức Tùng phê duyệt, gộp [PR140]; Trương Thanh Vui phê duyệt, gộp [PR142] | [PR140], [PR142] |
| 8 | [D3] mục 18: thử bản thu nhỏ với một nhóm sinh viên, đo KPI | Nguyễn Thanh Tùng | **Đạt một phần:** biên bản có số người, thời gian, phản hồi từ khảo sát 12 lượt trả lời; [D3] mục 18 dẫn liên kết đến biên bản. **Còn lại:** đo KPI thao tác, chuyển tuần 11; Trần Đức Tùng phê duyệt và gộp | [PR141], [PR146] |
| 9 | Nhật ký AI và báo cáo tuần 10 | Cả nhóm | **Đạt:** báo cáo tuần 10 là tài liệu này; nhật ký AI tuần 10 đã tổng hợp phần của ba thành viên | [Báo cáo tuần 10], [Nhật ký AI tuần 10] |
| 10 | Cập nhật tình trạng [D3] mục 3, 4, 12 và cột "Tình trạng" cho [Bảng 2] | Nguyễn Thanh Tùng | **Đạt:** mỗi mục có tình trạng và minh chứng; Trần Đức Tùng phê duyệt và gộp | [PR149] |
| 11 | Tài liệu kiến trúc tổng quan và bảng phân công module | Nguyễn Thanh Tùng | **Đạt một phần:** có `docs/thiet-ke/08`, đủ tên người phụ trách 16 module. **Còn lại:** bảng phân công là bản đề xuất, ba thành viên chưa xác nhận; Trần Đức Tùng phê duyệt và gộp | [PR150] |
| 12 | Theo dõi ổ đĩa và cài cảnh báo `smartd` | Trương Thanh Vui | **Đạt:** thông số được ghi nhận ổn định ở mức 77 lần/giờ tại [báo cáo 01] mục 8.4i; `smartd` gửi được cảnh báo thử qua email; Nguyễn Thanh Tùng phê duyệt và gộp. Tên và ý nghĩa của thông số "193" cần được đối chiếu lại với báo cáo vận hành trước khi nộp | [PR147] |
| 13 | Cài các gói chờ trên máy chủ | Trương Thanh Vui | **Đạt:** nâng 8 gói (kế hoạch ghi 6), còn 0 gói chờ; web chạy bình thường; Nguyễn Thanh Tùng phê duyệt và gộp | [PR132] |

**Việc định kỳ theo quy ước 02:** làm song song, không tính vào kế hoạch tuần.

---

## Phần 5. Kế hoạch tuần 11 (14/12 – 19/12/2026)

Kế hoạch lấy từ các việc chưa xong của tuần 10, các mục còn "Đạt một phần" ở [Bảng 2] và [D3], ý kiến của thầy ở Phần 3 và các điểm còn thiếu về dữ liệu, hiển thị khi nhóm rà lại web (việc 6–8). Các mục đã làm xong không đưa lại; chỉ hoàn thiện các trang đã có, không mở thêm chức năng mới. Việc có sửa mã làm trước, để phần còn lại chỉ sửa lỗi và viết báo cáo.

**Thứ tự chung:** các công việc có sửa mã (việc 1–8) được thực hiện từ đầu tuần. Các công việc kiểm thử trên website thực tế (việc 9, 10) chỉ bắt đầu sau khi Trương Thanh Vui xác nhận đã cập nhật mã từ GitHub lên máy chủ. Chỉ triển khai lên máy chủ những thay đổi đã được gộp vào nhánh `master`.

**Nhóm A: bắt buộc**

| # | Công việc | Người phụ trách | Kết quả cần đạt |
|---|---|---|---|
| 1 | Kiểm tra cấu trúc và kiểu dữ liệu ở máy chủ khi ghi deadline, bài tập, tài liệu, lịch học, điểm nhập tay; hiện mới kiểm tra quyền ghi ([Bảng 2] mục 8; [D3] mục 5) | Nguyễn Thanh Tùng | PR có ca kiểm thử trong `tests/server/`, CI đạt; [Bảng 2] mục 8 cập nhật tình trạng |
| 2 | Kiểm tra tỉ lệ điểm của quy chế ở máy chủ (giới hạn từng tỉ lệ, tổng 100%); hiện chỉ kiểm tra ở giao diện, gọi thẳng API vẫn lưu được tỉ lệ sai ([D3] mục 8) | Trần Đức Tùng | PR có ca kiểm thử trong `tests/server/`: tỉ lệ sai bị từ chối, tỉ lệ đúng lưu được; CI đạt |
| 3 | Bổ sung ca Playwright cho luồng giáo viên: giao bài tập, nhập điểm, sinh viên xem được điểm; 3 ca hiện có mới thử đăng nhập và luồng sinh viên ([D3] mục 13) | Trần Đức Tùng | Ca mới chạy đạt trong CI (job `e2e`); biên bản kiểm thử cập nhật |
| 4 | Cải thiện LCP trên di động: tải trước `logo.png`, tải `chart.js` và Bootstrap JS không chặn hiển thị; đo lại bằng Lighthouse cùng điều kiện với lần đo tuần 10 ([Bảng 2] mục 6; [D3] mục 9) | Nguyễn Thanh Tùng | PR và số đo trước, sau ghi vào [D3] mục 9 |
| 5 | Tìm nguyên nhân RSS của API tăng (146 MB, ngưỡng 60 MB): đo theo thời gian khi không triển khai, xem ảnh hưởng của `sharedData/global` khoảng 3,8 MB mỗi lần đọc (điều kiện 3 mốc T+30) | Trương Thanh Vui | Kết luận có rò rỉ bộ nhớ hay không kèm số đo, ghi vào [báo cáo 01]; nếu do lỗi mã thì có PR sửa |
| 6 | Bảng điểm chi tiết cho sinh viên: trang Bảng điểm hiện chỉ có điểm tổng kết từng học phần, cần hiện thêm điểm thành phần (chuyên cần, bài tập, giữa kỳ, cuối kỳ) | Trương Thanh Vui | PR: sinh viên mở từng học phần xem được điểm thành phần và tỉ lệ của mình, khớp với điểm tổng kết; CI đạt |
| 7 | Hoàn thiện dữ liệu khóa luận trong CSDL: trang công bố khóa luận đã tra cứu được theo sinh viên, giảng viên hướng dẫn, nhưng mới có 1 khóa luận mẫu, tên nhập bằng chữ và toàn văn chỉ là đường link. Bổ sung khóa luận cho cả khóa, tệp minh chứng lưu trên máy chủ, liên kết với tài khoản sinh viên và giảng viên hướng dẫn | Trương Thanh Vui | PR và dữ liệu đã cập nhật lên máy chủ: mỗi khóa luận gắn với tài khoản sinh viên, giảng viên hướng dẫn và có tệp minh chứng; máy chủ kiểm tra quyền khi tải tệp lên, tải về; CI đạt |
| 8 | Hiển thị môn học theo trạng thái: trang Môn học đã mặc định chỉ hiện học kỳ hiện tại; phần còn lại là Bảng điểm của giáo viên và các ô chọn môn ở Quy chế điểm, Deadline, Trắc nghiệm vẫn liệt kê cả học phần chưa đến kỳ. Ẩn các học phần này, chỉ hiện trong Chương trình đào tạo | Trương Thanh Vui | PR có ca kiểm thử: học phần chưa đến kỳ không còn ở các trang trên; Bảng điểm của sinh viên không ghi "Đang học" cho học phần chưa đến kỳ; CI đạt |
| 9 | Thử lại trên web thật các phần mới sửa: sinh viên không đọc được cả danh sách tài khoản ([PR148]), số liệu Dashboard, Deadline, Trắc nghiệm, Môn học ([PR144]) ([Bảng 2] mục 4) | Trần Đức Tùng | Kết quả thử ghi vào tài liệu sửa lỗi 19, 21; [Bảng 2] mục 4 cập nhật tình trạng |
| 10 | [D3] mục 18, phần còn lại: cho nhóm sinh viên thử theo hướng dẫn 9 nhiệm vụ, đo KPI thao tác ([Bảng 2] mục 3) | Nguyễn Thanh Tùng | Biên bản có số người, thời gian, phản hồi của lần thử mới; có tỉ lệ hoàn thành, thời gian thao tác, thời gian tra cứu; [D3] mục 18 cập nhật |
| 11 | Nhật ký AI và báo cáo tuần 11: mỗi thành viên gửi phần của mình (việc đã làm, tự đánh giá, nhật ký AI có mã phiên), tổng hợp thành bản chung | Cả nhóm | `docs/ai-log/tuan-11.md` và `docs/bao-cao-tuan/tuan-11.md`; báo cáo có link commit, PR, tệp; Phần 3 phản hồi đủ nhận xét của thầy tuần 10 |

**Nhóm B: làm khi nhóm A đúng tiến độ**

| # | Công việc | Người phụ trách | Kết quả cần đạt |
|---|---|---|---|
| 12 | Chốt bảng phân công module ở tài liệu thiết kế 08 và tổ chức buổi thuyết trình chéo trong nhóm ([Bảng 2] mục 2) | Nguyễn Thanh Tùng | Ba thành viên xác nhận bảng phân công; ghi chép buổi thuyết trình: ai trình bày module nào, câu hỏi và trả lời |
| 13 | Cập nhật [D3] mục 17 và [Bảng 2] mục 2, 11 theo ý kiến của thầy và kết quả tuần 10 (thông báo đẩy đã được đồng ý dời; tài liệu kiến trúc đã có) | Trần Đức Tùng | Các mục không còn ghi "chờ ý kiến" hay việc đã xong |
| 14 | Lập đề cương báo cáo tổng kết: cấu trúc chương, nội dung lấy từ tài liệu nào trong repo, phần nào còn thiếu | Trần Đức Tùng | Đề cương trong `docs/`, có tên người viết từng phần |
| 15 | Kiểm tra project Firebase cũ đã bị xóa hẳn sau hạn khôi phục 11/12/2026 ([biên bản gỡ Firebase]) | Nguyễn Thanh Tùng | Ảnh chụp minh chứng; biên bản gỡ Firebase cập nhật kết quả |

**Xin ý kiến giảng viên:**
1. Thử nghiệm bản thu nhỏ ([D3] mục 18): nhóm đã có số người, thời gian, phản hồi từ khảo sát ngày 26/11 (12 lượt trả lời của nhóm bạn ngoài lớp), nhưng tuần 10 chưa mời được người thử trực tiếp và chưa đo KPI thao tác. Nhóm xin làm phần này trong tuần 11. Thầy có đồng ý không, và cần tối thiểu bao nhiêu người tham gia?
2. Mốc T+30: điều kiện 1 (cúp điện ngày 22/11) và điều kiện 2 (các mã HTTP 500 trước khi sửa) không thể đạt khi tính cả kỳ 30 ngày. Thầy có chấp nhận đóng mốc với kết luận 2/5 như hiện nay, hay cần đo lại một kỳ mới?
3. Triển khai tự động ([D3] mục 12): CI đã chạy cho mọi PR, còn đưa bản mới lên máy chủ vẫn làm thủ công bằng `deploy.sh --prebuilt`, vì máy chủ nằm trong mạng nhà, không mở cổng ra Internet và không có Node.js. Nhóm đề xuất giữ cách làm này và ghi rõ lý do. Thầy có đồng ý không?

---

## Phần 6. Khai báo công cụ AI

Trong tuần 10, nhóm sử dụng Claude Code (Anthropic), gồm Claude Opus 5.5 (Nguyễn Thanh Tùng và Trần Đức Tùng) và Claude Sonnet 5.5 (Trương Thanh Vui; Nguyễn Thanh Tùng sử dụng một phiên để hỗ trợ cài đặt Git), cho các công việc sau:
- cập nhật [D3] mục 17 và biên bản thử PWA; hướng dẫn và biên bản thử nghiệm nhóm sinh viên; tình trạng [D3], [Bảng 2]; tài liệu kiến trúc tổng quan; tổng hợp nhật ký AI tuần 10 (Nguyễn Thanh Tùng);
- mã kiểm thử Playwright và job `e2e`; dọn kiểm thử Firestore, viết ca kiểm thử quyền trên máy chủ; soạn nháp biên bản kiểm thử (Trần Đức Tùng);
- sửa script triển khai, xử lý cảnh báo ESLint, đo Lighthouse; điều tra lượt 403; nâng gói chờ, đóng mốc T+30, cảnh báo `smartd` (Trương Thanh Vui);
- phần ngoài kế hoạch: khung thông báo trên điện thoại, số liệu Dashboard, Deadline, Trắc nghiệm, thu hẹp danh sách tài khoản (Nguyễn Thanh Tùng); giao diện trang Quy chế điểm (Trần Đức Tùng); trang Thống kê, Tin tức và Thông báo, liên hệ phòng ban và giảng viên (Trương Thanh Vui).

Chi tiết từng việc, phần sinh viên tự kiểm tra và các sai sót của AI được ghi trong `docs/ai-log/tuan-10.md`. Lệch quy ước nhãn: tiêu đề [PR132], [PR133], [PR134], [PR135], [PR144], [PR145] thiếu `[AI]`; các commit trong những PR này đủ nhãn, trừ `b4a6f32`, `7686609` ([PR145]) thiếu `[AI]` và `Co-Authored-By`.

---

## Ghi chú đối chiếu trước khi nộp

Các nội dung dưới đây cần được xác minh với tài liệu hoặc dữ liệu gốc. Báo cáo không tự suy đoán hoặc thay đổi các thông tin chưa đủ căn cứ:

1. **Mốc T+30:** phần tổng hợp hiện nêu kết luận 2/5 điều kiện đạt nhưng mới mô tả cụ thể điều kiện 1–4. Cần đối chiếu [báo cáo 01] mục 8.6 để bổ sung hoặc xác nhận nội dung điều kiện thứ 5.
2. **Thông số ổ đĩa:** câu cũ ghi "chỉ số 193" và tốc độ khoảng 77 lần/giờ nhưng chưa nêu tên thông số. Cần kiểm tra [báo cáo 01] mục 8.4i để ghi đúng tên và ý nghĩa của chỉ số; trong bảng công việc, bản hiệu đính tạm thời chỉ giữ lại thông tin tốc độ.
3. **Commit `8938832`:** commit này được dùng làm mốc ESLint trong Phần 3 nhưng chưa xuất hiện trong Phụ lục A. Cần xác minh commit có thuộc phạm vi tuần 10 và bổ sung đúng người thực hiện, ngày, nội dung nếu phù hợp.
4. **Đường dẫn biên bản gỡ Firebase:** tên tệp trong URL hiện có chuỗi `sutdytask`. Cần kiểm tra đường dẫn thực tế trên GitHub trước khi sửa vì không thể kết luận đây chỉ là lỗi chính tả hay tên tệp đã được đặt như vậy.
5. **Tên phiên bản Claude:** cần đối chiếu lịch sử sử dụng thực tế để xác nhận chính xác tên các model được khai báo trong Phần 6.

---

## Phụ lục A. Commit trong tuần 10

Danh sách dưới đây gồm các commit đã được gộp vào `master` cho những công việc nêu trong báo cáo, bao gồm cả các phần được gộp sau thời điểm nộp báo cáo tuần 9.

### Nguyễn Thanh Tùng

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `d019f04` | 08/12 | Ngoài kế hoạch: khung thông báo tràn mép trái trên điện thoại | [PR138] |
| `7d09c8c` | 09/12 | Việc 7: cập nhật [D3] mục 17 | [PR140] |
| `8c494bb` | 09/12 | Việc 8: hướng dẫn và biên bản thử nghiệm nhóm sinh viên | [PR141] |
| `c7a1571` | 09/12 | Việc 7: ảnh thử PWA trên điện thoại Android thật | [PR142] |
| `c940033` | 10/12 | Ngoài kế hoạch: Dashboard, Deadline, Trắc nghiệm hiện đúng số liệu | [PR144] |
| `e1db92a` | 10/12 | Ngoài kế hoạch: trang Môn học ghi đúng đề hết hạn, dẫn đề thi trực tuyến sang Lịch thi | [PR144] |
| `43234a7` | 10/12 | Việc 8: kết quả thử nghiệm nhóm sinh viên, [D3] mục 18 | [PR146] |
| `b565da9` | 10/12 | Ngoài kế hoạch: sinh viên không còn đọc được cả danh sách tài khoản | [PR148] |
| `d30f287` | 10/12 | Ngoài kế hoạch: sửa hàm phụ trong ca kiểm thử danh sách tài khoản | [PR148] |
| `ed58df2` | 10/12 | Việc 10: tình trạng [D3] mục 3, 4, 12 và [Bảng 2] | [PR149] |
| `bf2f747` | 10/12 | Việc 10: cập nhật [Bảng 2] mục 4 theo [PR148] | [PR149] |
| `71d4b8e` | 10/12 | Việc 11: tài liệu kiến trúc tổng quan và phân công module | [PR150] |
| `ac5c686` | 10/12 | Việc 11: thu gọn sơ đồ kiến trúc tổng quan | [PR150] |

### Trần Đức Tùng

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `f1e03ac` | 04/12 | Việc 9 tuần 9: báo cáo tuần 9 (cả nhóm) | [PR130] |
| `0929b18` | 07/12 | Việc 1: kiểm thử đầu-cuối Playwright 3 luồng chính | [PR135] |
| `622d60b` | 07/12 | Việc 1: biên bản kiểm thử Playwright, cập nhật [D3] mục 13 | [PR135] |
| `b79fbff` | 07/12 | Việc 1: job `e2e` trong CI | [PR135] |
| `7708c0c` | 07/12 | Việc 2: bỏ kiểm thử Firestore Emulator | [PR137] |
| `461e8b9` | 07/12 | Việc 2: kiểm thử quyền trên máy chủ, CI chạy đủ bộ kiểm thử, biên bản | [PR137] |
| `c5af27a` | 07/12 | Việc 2: bổ sung minh chứng kiểm thử vào biên bản | [PR137] |
| `02b34e2` | 07/12 | Việc 2: minh chứng CI trong biên bản | [PR137] |
| `254d05d` | 09/12 | Việc 5: sơ đồ lớp, tuần tự, hoạt động; cập nhật Use Case và DFD | [PR143] |
| `b4a6f32` | 10/12 | Ngoài kế hoạch: trang Quy chế điểm chọn môn bằng ô mở ra có tìm kiếm | [PR145] |
| `7686609` | 10/12 | Ngoài kế hoạch: tài liệu sửa lỗi 20 (trang Quy chế điểm) | [PR145] |

### Trương Thanh Vui

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `06d8c51` | 05/12 | Ngoài kế hoạch: trang Thống kê lọc theo học kỳ, biểu đồ ngang | [PR131] |
| `a117952`, `a846a75`, `0db07bc` | 05/12 | Ngoài kế hoạch: tài liệu sửa lỗi 14 (trang Thống kê) | [PR131] |
| `15f83ca` | 05/12 | Việc 4: nguyên nhân các lượt 403 `GET sharedData/global` | [PR132] |
| `c7aceee` | 05/12 | Việc 13: nâng 8 gói chờ trên máy chủ | [PR132] |
| `42fee1a`, `a1fee7b` | 05/12, 07/12 | Việc 4, 13: sửa câu chữ và nhãn tuần trong [báo cáo 01] | [PR132] |
| `657f235` | 07/12 | Việc 3: script triển khai chạy được trên PowerShell 5.1 | [PR133] |
| `37c68f1`, `055b4e5`, `a5bbfeb`, `742e81a`, `bb3dfe3`, `b15923e`, `104cb7f`, `1b01c05`, `925b4d1`, `3066621`, `ca0059b`, `6704ddf`, `5161f0e`, `0e881f6`, `281658d`, `620e5b5`, `8e042a7`, `04eadbe`, `2ca9e63`, `a02d2a2`, `084d380`, `43f7030` | 07/12 | Việc 3: xử lý cảnh báo ESLint, mỗi commit một tệp (22 tệp) | [PR133] |
| `6dcbce0` | 07/12 | Việc 3: tài liệu sửa lỗi 15 | [PR133] |
| `fe190aa` | 07/12 | Việc 3: script triển khai đã chạy thật trên máy chủ | [PR134] |
| `b63577b` | 07/12 | Việc 3: đo lại LCP, Lighthouse, ghi vào [D3] mục 9 | [PR134] |
| `219f223` | 07/12 | Ngoài kế hoạch: Tin tức và Thông báo, quyền đăng theo đơn vị, lưu trữ công văn | [PR136] |
| `291594f` | 09/12 | Ngoài kế hoạch: liên hệ phòng ban và giảng viên, gửi kèm tệp | [PR139] |
| `6c8c90b` | 09/12 | Ngoài kế hoạch: tài liệu liên hệ phòng ban và giảng viên | [PR139] |
| `d956d9d` | 09/12 | Ngoài kế hoạch: giáo viên nhắn riêng trước cho sinh viên mình dạy | [PR139] |
| `2ef8909` | 10/12 | Việc 6, 12: đóng mốc T+30, cảnh báo `smartd` qua email | [PR147] |
| `f6425e7` | 10/12 | Việc 6: đo lại RSS của API | [PR147] |

## Phụ lục B. Kiểm tra, phê duyệt và gộp PR trong tuần 10

| PR | Người mở | Review | Người gộp | Ngày gộp |
|---|---|---|---|---|
| [PR130] | Trần Đức Tùng | Nguyễn Thanh Tùng phê duyệt | Nguyễn Thanh Tùng | 04/12 |
| [PR131] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt | Nguyễn Thanh Tùng | 07/12 |
| [PR132] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt | Nguyễn Thanh Tùng | 07/12 |
| [PR133] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: script chạy được trên PowerShell 5.1, cảnh báo xử lý đúng theo từng tệp | Trần Đức Tùng | 07/12 |
| [PR134] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: số đo và kết luận LCP di động chưa cải thiện ghi trung thực | Trần Đức Tùng | 07/12 |
| [PR135] | Trần Đức Tùng | Trương Thanh Vui phê duyệt | Trương Thanh Vui | 07/12 |
| [PR136] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: kiểm tra quyền ghi tin, biểu mẫu và tải công văn ở máy chủ chặt chẽ | Trần Đức Tùng | 07/12 |
| [PR137] | Trần Đức Tùng | Nguyễn Thanh Tùng phê duyệt | Nguyễn Thanh Tùng | 07/12 |
| [PR138] | Nguyễn Thanh Tùng | Trương Thanh Vui phê duyệt | Trương Thanh Vui | 09/12 |
| [PR139] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt | Nguyễn Thanh Tùng | 09/12 |
| [PR140] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: nội dung mục 17 khớp mã và biên bản PWA | Trần Đức Tùng | 09/12 |
| [PR141] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: hướng dẫn và biên bản khớp mã máy chủ, không lộ thông tin người tham gia | Trần Đức Tùng | 09/12 |
| [PR142] | Nguyễn Thanh Tùng | Trương Thanh Vui phê duyệt | Trương Thanh Vui | 09/12 |
| [PR143] | Trần Đức Tùng | Nguyễn Thanh Tùng phê duyệt | Nguyễn Thanh Tùng | 09/12 |
| [PR144] | Nguyễn Thanh Tùng | Trương Thanh Vui phê duyệt | Trương Thanh Vui | 10/12 |
| [PR145] | Trần Đức Tùng | Nguyễn Thanh Tùng phê duyệt | Nguyễn Thanh Tùng | 10/12 |
| [PR146] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: số liệu khớp, ghi rõ phần KPI chưa đo | Trần Đức Tùng | 10/12 |
| [PR147] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt | Nguyễn Thanh Tùng | 10/12 |
| [PR148] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: sinh viên chỉ còn nhận hồ sơ của mình và họ tên giáo viên dạy mình | Trần Đức Tùng | 10/12 |
| [PR149] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: tình trạng các mục khớp minh chứng, phần chưa làm ghi rõ | Trần Đức Tùng | 10/12 |
| [PR150] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: tài liệu khớp mã nguồn, giới hạn hiện tại ghi rõ | Trần Đức Tùng | 10/12 |

## Phụ lục C. Link GitHub

- [PR106] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/106
- [PR127] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/127
- [PR130] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/130
- [PR131] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/131
- [PR132] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/132
- [PR133] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/133
- [PR134] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/134
- [PR135] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/135
- [PR136] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/136
- [PR137] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/137
- [PR138] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/138
- [PR139] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/139
- [PR140] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/140
- [PR141] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/141
- [PR142] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/142
- [PR143] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/143
- [PR144] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/144
- [PR145] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/145
- [PR146] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/146
- [PR147] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/147
- [PR148] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/148
- [PR149] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/149
- [PR150] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/150
- [D3] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/03-giu-bo-sua-them.md
- [Bảng 2] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/01-nhan-xet-gvhd-gvpb.md
- [báo cáo 01] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/01-bao-cao-suc-khoe-may-chu.md
- [biên bản thử nghiệm] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/kiem-thu/bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md
- [biên bản gỡ Firebase] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/02-bien-ban-go-firebase-sutdytask.md
- [Nhật ký AI tuần 10] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/ai-log/tuan-10.md
- [Báo cáo tuần 10] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tuan/tuan-10.md

[PR106]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/106
[PR127]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/127
[PR130]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/130
[PR131]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/131
[PR132]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/132
[PR133]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/133
[PR134]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/134
[PR135]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/135
[PR136]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/136
[PR137]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/137
[PR138]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/138
[PR139]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/139
[PR140]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/140
[PR141]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/141
[PR142]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/142
[PR143]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/143
[PR144]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/144
[PR145]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/145
[PR146]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/146
[PR147]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/147
[PR148]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/148
[PR149]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/149
[PR150]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/150
[D3]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/03-giu-bo-sua-them.md
[Bảng 2]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/01-nhan-xet-gvhd-gvpb.md
[báo cáo 01]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/01-bao-cao-suc-khoe-may-chu.md
[biên bản thử nghiệm]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/kiem-thu/bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md
[biên bản gỡ Firebase]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/02-bien-ban-go-firebase-sutdytask.md
[Nhật ký AI tuần 10]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/ai-log/tuan-10.md
[Báo cáo tuần 10]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tuan/tuan-10.md
