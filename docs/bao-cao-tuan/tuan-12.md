# Báo cáo tuần 12

**Đề tài:** Xây dựng website quản lý deadline học tập cho sinh viên (sản phẩm: StudyTask)  
**GVHD:** TS. Huỳnh Xuân Phụng  
**Nhóm:**  
- Nguyễn Thanh Tùng (24TX810027)  
- Trần Đức Tùng (24TX810026)  
- Trương Thanh Vui (24TX810021)  

**Thời gian:** 20/12 – 26/12/2026

**Repo GitHub (public):** https://github.com/NguyenThanhTung301020/Nhom-5_Studytask  

---

## Phần 1. Tóm tắt

- **Nguyễn Thanh Tùng:** biên bản sửa lỗi 05, 33, 34 ghi đúng tình trạng gộp và cài; thử biên bản 33, 34 trên web thật, có 7 ảnh ([PR194]); nộp minh chứng lên trang Quản lý Đề tài việc 9, 10, 15, 16, 18; tổng hợp nhật ký AI tuần 12 ([PR197], [PR198]); kiểm tra, phê duyệt và gộp [PR184], [PR185], [PR195].
- **Trần Đức Tùng:** máy chủ chỉ cho giáo viên ghi điểm nhập tay môn, lớp học phần mình dạy, 16 ca kiểm thử ([PR187]); máy chủ kiểm tra phần chia điểm từng bài và đánh giá trực tuyến theo cột tính điểm, 18 ca kiểm thử ([PR188]); thử trên web thật biên bản 20, 35, 36 bằng 4 vai trò ([PR191]); [D3] mục 17, [Bảng 2] mục 11 ghi đúng tình trạng thông báo đẩy ([PR192]); bổ sung 13 sơ đồ DFD theo chức năng F1–F13 ([PR196]); nộp minh chứng lên trang Quản lý Đề tài việc 11, 13; kiểm tra, phê duyệt và gộp [PR186], [PR189], [PR190], [PR193], [PR194], [PR197], [PR198], [PR199].
- **Trương Thanh Vui:** phiếu xét tốt nghiệp lấy họ tên, lớp, ngành theo hồ sơ, dọn tệp minh chứng không còn dùng ([PR184]); ghi ngày gộp, ngày cài vào 11 biên bản và [Bảng 2] mục 8, thử trên web thật 4 tài khoản; biên bản 26 giữ khóa luận demo đầu tiên, đã gắn tài khoản; quy ước mã nguồn, phân tích tĩnh, quét secret ([PR185]); minh chứng kết quả nổi bật: ghi "chưa có" và hạn chế của nhóm ([PR189]); cài bản mới lên máy chủ (việc 14); nộp minh chứng lên trang Quản lý Đề tài việc 12, 14, 17; kiểm tra, phê duyệt và gộp [PR187], [PR188], [PR191], [PR192], [PR196].

**Ngoài kế hoạch** (không tính vào khối lượng theo kế hoạch):
- Trương Thanh Vui: Bảng điểm sinh viên tính tỉ lệ và điểm tổng kết khớp Bảng điểm giáo viên ([PR186]); thử trên web thật sau khi cài bản mới, biên bản 38, 39 ([PR190]); tách mã từng trang để giảm LCP, bảng theo dõi yêu cầu tuần 12, số liệu RSS, ghi nhận máy chủ khởi động lại do sự cố điện bên ngoài ([PR193]); kiểm tra sau khi cài, đo LCP giả lập trên web thật, RSS ([PR195]); gộp 27 tài liệu không được tham chiếu thành 6 tệp ([PR199]).

---

## Phần 2. Tự đánh giá của các thành viên

### 2.1. Nguyễn Thanh Tùng

**Việc làm được:**
- Việc 4: biên bản sửa lỗi 05 ghi đúng PR [PR73] đã gộp và cài; biên bản 33, 34 ghi đúng [PR169], [PR171] đã gộp và cài. Thử trên web thật bằng tài khoản Quản trị viên, chỉ xem: biên bản 33 đạt cả 4 bước (48 lớp và mục "Chưa có lớp", tổng 1.261 tài khoản; nội dung CSV khớp); biên bản 34 đạt với dữ liệu thật và khổ 375 px; có 7 ảnh trong `docs/kiem-thu/kiem-thu-web-that-viec4-tuan-12.md` ([PR194], Trần Đức Tùng kiểm tra, phê duyệt và gộp). Hạn chế: chưa thử trên điện thoại thật, khổ 375 px mới giả lập trên trình duyệt máy tính.
- Việc 9: nộp lên trang Quản lý Đề tài link repository công khai và lịch sử commit.
- Việc 10: nộp lên trang Quản lý Đề tài nhật ký AI các tuần 1–12.
- Việc 15: nộp lên trang Quản lý Đề tài kịch bản, biên bản thử nghiệm tuần 10, 11 và kết quả khảo sát, đã ẩn danh.
- Việc 16: nộp lên trang Quản lý Đề tài báo cáo kiểm tra trùng lặp và danh mục tài liệu tham khảo có đánh dấu tài liệu ngoại ngữ.
- Việc 18: nộp lên trang Quản lý Đề tài báo cáo tổng kết đã ghép các chương thành một tệp.
- Việc 19: tổng hợp nhật ký AI tuần 12 từ phần của từng thành viên ([PR197]); sửa mục sai sót của AI ở việc 4 ([PR198]); Trần Đức Tùng kiểm tra, phê duyệt và gộp. Tổng hợp báo cáo tuần 12.

### 2.2. Trần Đức Tùng

**Việc làm được:**
- Việc 1: máy chủ chỉ cho giáo viên ghi điểm nhập tay của môn, lớp học phần mình dạy; ô điểm môn, lớp học phần khác phải giữ nguyên, nếu không bị từ chối (403). Bản ghi đè cả tài liệu mà không kèm `grades` (xóa sạch điểm) cũng bị chặn. Admin, Phòng Đào tạo và giáo viên hồ sơ cũ không đổi. Kiểm thử `tests/server/test_teacher_grades.py` 16/16 ca đạt, chạy trong CI; trên mã cũ 7 ca không đạt. Biên bản sửa lỗi 40; [Bảng 2] mục 8, [D3] mục 5, biên bản 22 cập nhật ([PR187], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Việc 2: máy chủ kiểm tra mỗi bài tập chiếm 2–10% điểm môn và đánh giá trực tuyến không quá 50%, khi ghi `gradingPolicies` (400 `bad-policy`) và khi giáo viên ghi `gradingColumns` (400 `bad-columns`), cả khi ghi đè và khi thêm mới. Cách tính tỉ lệ tự động ở máy chủ khớp giao diện ở 186/186 trường hợp. Kiểm thử `tests/server/test_policy_columns.py` 18/18 ca đạt, chạy trong CI; trên mã cũ 5 ca không đạt. Biên bản sửa lỗi 41; biên bản 23 (mục Giới hạn) cập nhật ([PR188], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Việc 6: thử trên web thật bằng tài khoản Quản trị viên, Phòng Đào tạo, giáo viên, sinh viên, ở máy tính, 1440 px và khổ hẹp, cho biên bản 20 ([PR145]), 35 ([PR172]), 36 ([PR173]); chỉ xem, không lưu. Các mục đều đạt. Có 35 ảnh minh chứng, đã che họ tên; kết quả trong `docs/kiem-thu/kiem-thu-web-that-viec6-tuan-12.md`, mục Giới hạn của biên bản 20, 35, 36 cập nhật ([PR191], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Việc 7: [D3] mục 17 và [Bảng 2] mục 11 ghi đúng phần đã làm (thông báo đẩy tin nhắn Liên hệ khi đã đóng ứng dụng, [PR168]) và phần vẫn dời (thông báo đẩy nhắc deadline, GVHD đồng ý ở nhận xét tuần 10) ([PR192], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Việc 11: các sơ đồ thiết kế đã có trên `master` trong `docs/so do/`: sơ đồ lớp, 3 sơ đồ tuần tự, 3 sơ đồ hoạt động, Use Case và 7 DFD (tuần 10, [PR143]); 6 sơ đồ thành phần, triển khai, ERD, tuần tự ghi dữ liệu chung, 2 sơ đồ trạng thái (tuần 11, [PR170]). Tuần này bổ sung 13 sơ đồ DFD theo chức năng F1–F13 (môn học và nội dung học tập, bài tập và nộp bài, trắc nghiệm, Dashboard và thống kê, quy chế điểm và chấm điểm, học phí, chương trình đào tạo và khóa luận, phiếu xét tốt nghiệp, đăng nhập và quản trị tài khoản, hồ sơ và liên hệ, cài đặt, tra cứu danh bạ, chat hỗ trợ) ([PR196], Trương Thanh Vui kiểm tra, phê duyệt và gộp). Đã nộp lên trang Quản lý Đề tài tài liệu SRS/SDD (bản đầy đủ và bản tóm tắt) kèm các sơ đồ. Hạn chế: các sơ đồ vẽ tay còn vài điểm thiếu sót chưa hoàn thiện; nhóm không có thời gian kiểm duyệt lại nội dung các sơ đồ.
- Việc 13: nộp lên trang Quản lý Đề tài kế hoạch kiểm thử, bộ test case (62 ca tiêu biểu), link thư mục test tự động và lần chạy CI, báo cáo độ phủ, danh sách lỗi (48 lỗi: 21 đã đóng, 10 còn mở, kèm lý do chưa sửa). Độ phủ dòng: logic giao diện 78,25% (nhánh 87,16%, hàm 80,49%), API máy chủ 90,95%. Hạn chế: độ phủ chưa đầy đủ: 78,25% chỉ tính 43 tệp được kiểm thử nạp, phần lớn trang giao diện chưa có kiểm thử tự động; CI chưa đo độ phủ, `test_webpush.py` chưa có trong CI; danh sách lỗi còn 10 lỗi mở. Biên bản thử bổ sung 44 ca: 32 đạt, 4 một phần, 1 không đạt (L36), 2 số đo, 5 chưa thử; trong đó đo lại LCP di động bằng Lighthouse trên trang thật 5 lần, trung vị 2,53 s, dưới mốc 2,9 s (L34 đóng); mở CSV bằng Excel, đăng tin và tải công văn, gỡ email ở hai tab, thông báo đẩy tin nhắn Liên hệ khi đã đóng ứng dụng (giả lập Android), ẩn học phần chưa đến kỳ ở Deadline và Trắc nghiệm, deadline quá hạn, dọn tệp minh chứng đã gỡ đều có kết quả.

### 2.3. Trương Thanh Vui

**Việc làm được:**
- Việc 3: phiếu xét tốt nghiệp lấy họ tên, lớp, ngành theo hồ sơ sinh viên; phiếu đã duyệt hoặc từ chối giữ nguyên thông tin lúc xét. Máy chủ xóa tệp minh chứng không còn dùng khi sinh viên nộp lại phiếu và khi xóa tài khoản; lệnh `prune-graduation` mặc định chỉ liệt kê. Sửa thêm: gỡ minh chứng rồi nộp lại thì minh chứng cũ không còn trong phiếu. Có kiểm thử `tests/server/test_graduation.py`, `test:logic` 315/315; biên bản sửa lỗi 38, biên bản 10, 11 cập nhật ([PR184], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Việc 5: ghi ngày gộp, ngày cài vào biên bản sửa lỗi 04, 06, 07, 08, 16, 18, 24, 25, 31, 32, 37 và [Bảng 2] mục 8. Thử trên web thật bằng 4 tài khoản (sinh viên, giáo viên, Phòng Đào tạo, Admin), 19 ảnh, cho biên bản 04, 16, 18, 24, 25. Phát hiện tỉ lệ điểm thành phần ở Bảng điểm sinh viên khác Quy chế điểm ([PR185], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp); lỗi này sửa ở [PR186].
- Việc 8: biên bản 26: giữ khóa luận demo đầu tiên của nhóm, đã gắn tài khoản ([PR185]).
- Việc 12: quy ước mã nguồn (nay ở `docs/quy-uoc/quy-uoc.md`, mục Quy ước mã nguồn), báo cáo phân tích tĩnh và quét secret `docs/kiem-thu/phan-tich-tinh-quet-secret-tuan-12.md`, script `scripts/quet_secret.py` ([PR185]). Gói phân tích chuyên sâu (ESLint, Ruff, Bandit, Gitleaks) nộp kèm trên trang, không đưa lên repo. Đã nộp lên trang Quản lý Đề tài.
- Việc 14: cài bản mới lên máy chủ hai lần (`fe5aab4`, `c639256`) và kiểm tra sau cài, minh chứng là nhật ký triển khai trên máy chủ; gói báo cáo triển khai nộp kèm trên trang, không đưa lên repo; tệp cấu hình CI `ci.yml`, `pr-guard.yml` và lịch sử chạy trên GitHub Actions. Đã nộp lên trang Quản lý Đề tài tệp cấu hình CI, lịch sử các lần chạy CI, bảng các lần triển khai và link web đang chạy.
- Việc 17: minh chứng kết quả nổi bật: bài báo, giải thưởng, văn bản xác nhận của đơn vị sử dụng, chứng nhận sở hữu trí tuệ đều ghi "chưa có"; ghi hạn chế của nhóm, trình bày ở phần Kết luận của báo cáo tổng kết (`docs/bao-cao-tong-ket/01-minh-chung-ket-qua-noi-bat.md`; [PR189], Trần Đức Tùng kiểm tra, phê duyệt và gộp). Đã nộp lên trang Quản lý Đề tài.
- Ngoài kế hoạch: thử trên web thật sau khi cài `fe5aab4`: phiếu xét tốt nghiệp khóa họ tên, lớp, ngành theo hồ sơ; tỉ lệ GEN101 ở Bảng điểm sinh viên khớp phía giáo viên (4/35/11/50); biên bản 38, 39, 3 ảnh ([PR190], Trần Đức Tùng kiểm tra, phê duyệt và gộp). Chưa thử: dọn tệp minh chứng, trang đối chiếu của Phòng Đào tạo.
- Ngoài kế hoạch: theo dõi RSS của API (tiếp điều kiện 3 mốc T+30): khoảng 9 ngày, 1.294 lần đo, trung vị 51 MB, cao nhất 79 MB, 3 lần vượt 60 MB ([báo cáo 01] mục 8.4m, 8.4o; [PR193], [PR195]). Ghi nhận một lần máy chủ khởi động lại do sự cố điện bên ngoài ([báo cáo 01] mục 8.4n).
- Ngoài kế hoạch: Bảng điểm sinh viên tính tỉ lệ theo mọi cột, dùng chung cách tính với Bảng điểm giáo viên, biên bản sửa lỗi 39 ([PR186], Trần Đức Tùng kiểm tra, phê duyệt và gộp).
- Ngoài kế hoạch: tách mã từng trang (tải khi mở), gói JS chính 771 → 256 kB, biên bản sửa lỗi 42; [bảng theo dõi yêu cầu tuần 12][theo dõi tuần 12] ([PR193], Trần Đức Tùng kiểm tra, phê duyệt và gộp). 
- Ngoài kế hoạch: kiểm tra sau khi cài `c639256`: mở lần lượt 19 trang bằng tài khoản quản trị không ghi nhận lỗi; LCP trang đăng nhập giả lập bằng Playwright trên trang thật 1,78 s ([PR195], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Ngoài kế hoạch: gộp 27 tài liệu trong `docs/` không được tham chiếu từ trang đề tài, kế hoạch kiểm thử, SRS và nhật ký AI thành 6 tệp; nội dung giữ nguyên, liên kết cập nhật; tệp Markdown trong `docs/` từ 150 còn 129 ([PR199], Trần Đức Tùng kiểm tra, phê duyệt và gộp).

---

## Phần 3. Phản hồi nhận xét của giảng viên

Nhận xét của thầy về báo cáo tuần 11 (kết quả: **[Cần điền]**), phần "Việc cần làm tuần 12":

| Ý kiến của thầy | Thực tế tuần 12 | Minh chứng |
|---|---|---|
| (1) Tuần 11 nhóm thêm cột "Thời gian push", đó là mốc thời gian, không phải số giờ làm việc; tuần 12 bảng phân việc phải có cột số giờ (dự kiến, thực hiện) từng người | **Đã tiếp thu:** Phần 4 thêm cột "Số giờ (dự kiến / thực hiện)" cho từng việc, ghi số giờ thực hiện theo khung giờ mỗi thành viên tự khai. Cột "Thời gian push" giữ lại để chỉ mốc đẩy lên GitHub, không dùng làm số giờ (nhiều thành viên vừa đi làm vừa thực hiện phân công nên không có thời gian dự kiến và cụ thể) | Phần 4 |
| (2) LCP 2,96 s chưa đạt mốc 2,9 s; theo dõi RSS mới 3 ngày, chưa đủ 2–3 tuần; tuần 12 tiếp tục theo dõi và ghi cách xử lý cả hai vào báo cáo tổng kết | **LCP, đạt:** đã tách mã từng trang (gói JS chính 771 → 256 kB) và cài lên máy chủ; đo lại bằng Lighthouse trên trang thật 5 lần, LCP di động trung vị 2,53 s, cả 5 lần dưới mốc 2,9 s, điểm Performance 95–96. Lần đo này khác máy với lần 18/12 (2,96 s) nên mức giảm chỉ để tham khảo; biên bản 42 trên GitHub chưa ghi số này. **RSS, đang theo dõi:** khoảng 9 ngày, 1.294 lần đo, trung vị 51 MB, cao nhất 79 MB, 3 lần vượt 60 MB; đủ 2 tuần khoảng 29/12, đủ 3 tuần khoảng 05/01/2027. Cách xử lý và số đo của cả hai ghi vào báo cáo tổng kết mục 9.2 | [PR193], [PR195]; biên bản thử bổ sung việc 13 (BS14); [báo cáo 01] mục 8.4o |
| (3) Thầy đồng ý phạm vi tuần 12 nhóm đề xuất; minh chứng tiêu biểu chưa có thì ghi rõ "chưa có"; hạn chế do trễ tiến độ trình bày ở phần kết luận | **Đã tiếp thu:** tuần 12 làm theo phạm vi đã đề xuất (sửa lỗi tồn đọng, cập nhật minh chứng, nộp minh chứng trên trang Quản lý Đề tài). Minh chứng kết quả nổi bật ghi rõ "chưa có" cho từng loại và nêu hạn chế của nhóm. Các hạn chế do trễ tiến độ đưa vào phần Kết luận của báo cáo tổng kết (Phần 3, mục 3. Hạn chế) | [PR189]; `docs/bao-cao-tong-ket/01-minh-chung-ket-qua-noi-bat.md` |

---

## Phần 4. Tình trạng các việc trong kế hoạch tuần 12

Cột "Thời gian push" ghi thời điểm commit cuối cùng của PR được đẩy lên GitHub (ngày/tháng giờ:phút, theo lịch sử commit). Cột "Số giờ" ghi số giờ thực hiện của người phụ trách, tính từ khung giờ tự khai (giờ bắt đầu đến giờ kết thúc); kế hoạch tuần 12 lập trước khi có yêu cầu này nên không có số giờ dự kiến.

| # | Việc | Người phụ trách | Tình trạng | Minh chứng | Thời gian push | Số giờ (dự kiến / thực hiện) |
|---|---|---|---|---|---|---|
| 1 | Thu hẹp quyền ghi điểm nhập tay của giáo viên theo môn được phân công | Trần Đức Tùng | **Đạt:** giáo viên chỉ ghi được điểm môn, lớp học phần mình dạy; 16 ca trong `tests/server/test_teacher_grades.py`, CI đạt; [Bảng 2] mục 8 cập nhật; Trương Thanh Vui phê duyệt và gộp | [PR187] | 20/12 15:04 | Thực hiện: 2 giờ 24 phút<br>(20/12, 12:40–15:04) |
| 2 | Đưa lên máy chủ hai quy tắc quy chế điểm theo cột tính điểm (`gradingColumns`) | Trần Đức Tùng | **Đạt:** dữ liệu sai bị từ chối (400), dữ liệu đúng lưu được; 18 ca trong `tests/server/test_policy_columns.py`, CI đạt; biên bản 23 cập nhật; Trương Thanh Vui phê duyệt và gộp | [PR188] | 20/12 19:47 | Thực hiện: 4 giờ 39 phút<br>(20/12, 15:08–19:47) |
| 3 | Phiếu xét tốt nghiệp đồng bộ với hồ sơ; dọn tệp minh chứng không còn dùng | Trương Thanh Vui | **Đạt:** có ca kiểm thử, CI đạt; biên bản 10, 11 cập nhật tình trạng, biên bản 38; Nguyễn Thanh Tùng phê duyệt và gộp | [PR184] | 20/12 08:21 | Thực hiện: 6 phút<br>(20/12, 08:15–08:21) |
| 4 | Cập nhật minh chứng biên bản sửa lỗi 05, 33, 34 | Nguyễn Thanh Tùng | **Đạt một phần:** các biên bản ghi đúng tình trạng, kèm PR và ngày cài; biên bản 33, 34 có kết quả thử trên web thật, 7 ảnh; Trần Đức Tùng phê duyệt và gộp. **Ghi nhận hạn chế:** chưa thử trên điện thoại thật, các khổ màn hình (1440, 507, 375 px) mới giả lập trên trình duyệt máy tính (mô tả [PR194], mục Chưa thử; biên bản 34) | [PR194] | 22/12 10:51 | Thực hiện: 8 phút<br>(22/12, 10:43–10:51) |
| 5 | Cập nhật minh chứng biên bản sửa lỗi 04, 06, 07, 08, 16, 18, 24, 25, 31, 32, 37 và [Bảng 2] mục 8 | Trương Thanh Vui | **Đạt:** các biên bản và [Bảng 2] mục 8 ghi đúng tình trạng, kèm PR và ngày cài; biên bản 04, 16, 18, 24, 25 có kết quả thử trên web thật và ảnh; Nguyễn Thanh Tùng phê duyệt và gộp | [PR185] | 20/12 09:00 | Thực hiện: 31 phút<br>(20/12, 08:29–09:00) |
| 6 | Cập nhật minh chứng biên bản sửa lỗi 20, 35, 36 | Trần Đức Tùng | **Đạt:** biên bản 20, 35, 36 có kết quả thử trên web thật bằng 4 vai trò và 35 ảnh; Trương Thanh Vui phê duyệt và gộp | [PR191] | 21/12 19:56 | Thực hiện: 4 giờ 44 phút<br>(21/12, 15:12–19:56) |
| 7 | Cập nhật [D3] mục 17 và [Bảng 2] mục 11 về thông báo đẩy | Trần Đức Tùng | **Đạt:** [D3] mục 17 và [Bảng 2] mục 11 ghi đúng phần đã làm (thông báo đẩy tin nhắn Liên hệ, [PR168]) và phần vẫn dời (nhắc deadline), kèm PR; Trương Thanh Vui phê duyệt và gộp | [PR192] | 21/12 20:23 | Thực hiện: 9 phút<br>(21/12, 20:14–20:23) |
| 8 | Dữ liệu khóa luận trên máy chủ (biên bản 26) | Trương Thanh Vui | **Đạt:** khóa luận demo đầu tiên được giữ, đã gắn tài khoản; biên bản 26 cập nhật | [PR185] | 20/12 08:49 | Thực hiện: 8 phút<br>(20/12, 08:41–08:49) |
| 9 | Minh chứng: link repository, lịch sử commit | Nguyễn Thanh Tùng | **Đạt:** đã nộp link repository và lịch sử commit | Repo công khai | | Thực hiện: 1 giờ 30 phút<br>(20/12, 19:00–20:30) |
| 10 | Minh chứng: nhật ký AI các tuần 1–12 | Nguyễn Thanh Tùng | **Đạt:** đã nộp nhật ký AI các tuần 1–12 | [PR197], [PR198] | 24/12 20:27 (PR198) | Thực hiện: 89 giờ 30 phút<br>(21/12 18:30 – 25/12 12:00) |
| 11 | Minh chứng: SRS/SDD và sơ đồ thiết kế | Trần Đức Tùng | **Đạt một phần:** đã nộp tài liệu SRS/SDD kèm sơ đồ; **Ghi nhận:** tuần này có bổ sung 13 sơ đồ DFD theo chức năng, Trương Thanh Vui phê duyệt và gộp. **Ghi nhận hạn chế:** các sơ đồ vẽ tay còn vài điểm thiếu sót chưa hoàn thiện; nhóm không có thời gian kiểm duyệt lại nội dung các sơ đồ | [PR196] | 24/12 17:17 | Thực hiện: 25 giờ 2 phút<br>(24/12 10:36 – 25/12 11:38) |
| 12 | Minh chứng: phân tích tĩnh, quét secret, quy ước mã | Trương Thanh Vui | **Đạt:** đã nộp kết quả phân tích tĩnh, quét secret, quy ước mã; tài liệu đã gộp vào repo | [PR185] | 20/12 08:32 | Thực hiện: 29 giờ 46 phút<br>(20/12 08:34 – 21/12 14:20) |
| 13 | Minh chứng: kế hoạch kiểm thử, test case, test tự động, độ phủ, danh sách lỗi | Trần Đức Tùng | **Đạt một phần:** đã nộp kế hoạch kiểm thử, bộ test case, link thư mục test tự động, báo cáo độ phủ (logic 78,25%, API 90,95%), danh sách 48 lỗi kèm trạng thái. **Ghi nhận hạn chế:** độ phủ chưa đầy đủ: độ phủ logic chỉ tính các tệp được kiểm thử nạp, phần lớn trang giao diện chưa có kiểm thử tự động, CI chưa đo độ phủ; danh sách lỗi còn 10 lỗi mở | | | Thực hiện: 27 giờ 19 phút<br>(24/12 08:31 – 25/12 11:50) |
| 14 | Minh chứng: pipeline, lịch sử chạy và triển khai, link web | Trương Thanh Vui | **Đạt:** đã nộp tệp cấu hình CI, lịch sử chạy CI, bảng các lần triển khai, link web đang chạy | | | Thực hiện: 66 giờ 27 phút<br>(21/12 14:26 – 24/12 08:53) |
| 15 | Minh chứng: báo cáo thực nghiệm người dùng | Nguyễn Thanh Tùng | **Đạt:** đã nộp kịch bản, biên bản thử nghiệm tuần 10, 11 và kết quả khảo sát, đã ẩn danh | | | Thực hiện: 9 giờ<br>(20/12, 13:00–22:00) |
| 16 | Minh chứng: kiểm tra trùng lặp, tài liệu tham khảo | Nguyễn Thanh Tùng | **Đạt:** đã nộp báo cáo kiểm tra trùng lặp, danh mục tài liệu tham khảo. | | | Thực hiện: 51 giờ<br>(21/12 14:00 – 23/12 17:00) |
| 17 | Minh chứng: kết quả nổi bật | Trương Thanh Vui | **Đạt:** đã nộp tài liệu ghi rõ từng loại minh chứng nhóm chưa có ("chưa có"); Trần Đức Tùng phê duyệt và gộp | [PR189] | 21/12 13:59 | Thực hiện: 9 phút<br>(21/12, 13:58–14:07) |
| 18 | Minh chứng: báo cáo cuối cùng của đề tài | Nguyễn Thanh Tùng | **Đạt:** đã nộp báo cáo tổng kết. | | | Thực hiện: 52 giờ<br>(23/12 18:00 – 25/12 22:00) |
| 19 | Nhật ký AI và báo cáo tuần 12 | Cả nhóm | **Đạt:** nhật ký AI tuần 12 tổng hợp phần của ba thành viên, Trần Đức Tùng phê duyệt và gộp; báo cáo tuần 12 là tài liệu này | [PR197], [PR198], [Báo cáo tuần 12] | 24/12 18:37 (PR197); 24/12 20:27 (PR198); báo cáo chưa push | Nhật ký AI: 11 giờ 27 phút<br>(24/12, 09:00–20:27)<br>Báo cáo tuần 12: 47 giờ 19 phút<br>(24/12 18:41 – 26/12 18:00) |

---

## Phần 5. Tổng hợp các hạn chế của việc tuần 11–12

Các hạn chế dưới đây lấy từ các việc đạt một phần và các ghi nhận khuyết điểm ở Phần 4 của báo cáo tuần 11, Phần 4 của báo cáo này, và nhật ký AI tuần 11, 12. "Có thể thực hiện được" là hạn chế xử lý được bằng sửa mã, tài liệu hoặc thử lại bằng thiết bị nhóm đang có. "Không thực hiện được" là hạn chế mà nhóm không xử lý được trong đợt đồ án, kèm lý do; các hạn chế này ghi vào phần Kết luận của báo cáo tổng kết. LCP di động (việc 4 tuần 11) không còn là hạn chế: đo lại bằng Lighthouse trên trang thật, trung vị 2,53 s, dưới mốc 2,9 s (Phần 3, ý 2).

**A. Hạn chế có thể thực hiện được**

| # | Hạn chế | Việc | Hướng xử lý | Người phụ trách việc |
|---|---|---|---|---|
| A1 | Độ phủ chưa đầy đủ: CI chưa đo độ phủ, `test_webpush.py` chưa có trong CI | Việc 13 tuần 12 | Thêm bước đo độ phủ và `test_webpush.py` vào `ci.yml` | Trần Đức Tùng |
| A2 | Hai lỗi dữ liệu còn mở khi xuất CSV tài khoản: cột MSSV trống ở tài khoản nhập từ danh sách lớp (L46); Excel bỏ số 0 đầu của số điện thoại (L47) | Việc 13 tuần 12 | Sửa cách xuất CSV, có ca kiểm thử | Trần Đức Tùng |
| A3 | Bốn lỗi giao diện còn mở: chuông không tự hiện deadline mới (L36); ô chọn môn có dòng trùng tên và mã (L38); Quy chế điểm bị cắt chữ, nút xuống hai dòng ở 1440 px (L40); Hồ sơ đếm sai môn đang học (L48) | Việc 13 tuần 12 | Sửa trong mã giao diện, có ca kiểm thử | Trần Đức Tùng |
| A4 | Hai lỗi số liệu còn mở, chưa tìm nguyên nhân: GEN101 ghi 276 và 245 sinh viên (L37); số môn của Quản trị viên đổi từ 180 thành 160 (L39) | Việc 13 tuần 12 | Tìm nguyên nhân, sửa và thêm ca kiểm thử | Trần Đức Tùng |
| A5 | Các trang thử ở việc 4 (biên bản 33, 34) chưa thử trên điện thoại thật; khổ 375 px mới giả lập trên trình duyệt máy tính | Việc 4 tuần 12 ([PR194]) | Thử lại các bước của biên bản 33, 34 trên điện thoại Android thật, chụp ảnh, cập nhật biên bản | Nguyễn Thanh Tùng |
| A6 | Theo dõi RSS của API chưa đủ 2–3 tuần, điều kiện 3 mốc T+30 mới đạt một phần | Việc 5 tuần 11 ([PR195]; [báo cáo 01] mục 8.4o) | Tiếp tục theo dõi RSS trên máy chủ đến 31/12 (hơn 2 tuần kể từ 15/12), ghi kết luận điều kiện 3 vào [báo cáo 01] | Trương Thanh Vui |

**B. Hạn chế không thực hiện được**

| # | Hạn chế | Việc | Lý do |
|---|---|---|---|
| B1 | Chưa đo thời gian thao tác, thời gian tra cứu, tỉ lệ nộp đúng hạn; tỉ lệ hoàn thành nhiệm vụ là tự khai | Việc 10 tuần 11 | Người tham gia tự thử, không có người quan sát và không bấm giờ từng nhiệm vụ; không còn thời gian tổ chức lại buổi thử có bấm giờ |
| B2 | Không tổ chức buổi thuyết trình chéo trực tiếp | Việc 12 tuần 11 | Không còn đủ thời gian; ghi chép trao đổi chéo lập từ lịch sử review PR |
| B3 | Không thực hiện các việc làm thêm nêu trong đề cương báo cáo tổng kết (mục 7) | Việc 14 tuần 11 | Không còn đủ thời gian |
| B4 | Đề thi trực tuyến mới thử với dữ liệu giả lập | Việc 9 tuần 11 | Web thật chưa có đề thi trực tuyến nào |
| B5 | Độ phủ chưa đầy đủ: độ phủ logic chỉ tính các tệp được kiểm thử nạp, phần lớn trang giao diện chưa có kiểm thử tự động | Việc 13 tuần 12 | Viết kiểm thử tự động cho các trang giao diện cần nhiều thời gian hơn thời gian còn lại của đợt |
| B6 | Hai lỗi còn mở chưa tái hiện được: trang lịch thi tải chậm (L35); CI của `master` lỗi một lần ở `test_migrate.py` (L41) | Việc 13 tuần 12 | Đo lại trang lịch thi đều nhanh (0,03–0,17 s); hai lần chạy CI sau đều đạt, lỗi không lặp lại |
| B7 | Các sơ đồ vẽ tay còn vài điểm thiếu sót chưa hoàn thiện; nhóm chưa kiểm duyệt lại nội dung các sơ đồ | Việc 11 tuần 12 | Tài liệu SRS/SDD kèm các sơ đồ đã nộp lên trang Quản lý Đề tài, không sửa lại được bản đã nộp |
| B8 | Không có bài báo, giải thưởng, văn bản xác nhận của đơn vị sử dụng, chứng nhận sở hữu trí tuệ | Việc 17 tuần 12 | Đề tài là đồ án demo của sinh viên: website chưa được đơn vị nào đưa vào sử dụng chính thức, nhóm chưa công bố bài báo, chưa tham gia giải thưởng hay đăng ký sở hữu trí tuệ cho sản phẩm |

---

## Phần 6. Kế hoạch tuần 13 (27/12/2026 – 02/01/2027)

Kế hoạch tuần 13 lấy từ bảng A ở Phần 5: các hạn chế của việc 5 tuần 11 và việc 4, 13 tuần 12 mà nhóm xử lý được bằng sửa mã, tài liệu hoặc thử lại bằng thiết bị nhóm đang có. Mục đích là đóng 8 lỗi còn mở trong danh sách lỗi đã nộp (L36–L40, L46–L48), đưa độ phủ vào CI có kết quả thử trên điện thoại thật cho biên bản 33, 34 và có kết luận điều kiện 3 mốc T+30 về RSS của API, để minh chứng trên GitHub và báo cáo tổng kết ghi đúng tình trạng. Các hạn chế ở bảng B không đưa vào kế hoạch. Việc sửa lỗi (việc 1–3) làm trước, việc đưa độ phủ vào CI (việc 4) làm sau để đo trên mã đã sửa; việc thử trên điện thoại (việc 5) và theo dõi RSS (việc 6) không phụ thuộc các việc khác.

| # | Công việc | Người phụ trách | Kết quả cần đạt |
|---|---|---|---|
| 1 | Sửa cách xuất CSV tài khoản: cột MSSV trống ở tài khoản tạo bằng chức năng nhập danh sách lớp (L46); Excel bỏ số 0 đầu của số điện thoại (L47) (Phần 5 mục A2; danh sách lỗi của việc 13 tuần 12) | Trần Đức Tùng | PR có ca kiểm thử cho hàm xuất CSV; CI đạt; L46, L47 ghi tình trạng mới kèm PR |
| 2 | Sửa các lỗi giao diện đang mở: chuông không tự hiện deadline mới khi chưa tải lại trang (L36); ô chọn môn có dòng trùng tên và mã (L38); Quy chế điểm bị cắt chữ, nút xuống hai dòng ở 1440 px (L40); Hồ sơ đếm sai môn đang học (L48) (Phần 5 mục A3; danh sách lỗi của việc 13 tuần 12) | Trần Đức Tùng | PR có ca kiểm thử cho phần logic (`npm run test:logic`); CI đạt; các lỗi ghi tình trạng mới kèm PR |
| 3 | Tìm nguyên nhân hai lỗi số liệu: môn GEN101 tab Bảng điểm ghi 276 sinh viên, tab Theo dõi hoạt động ghi 245 (L37); số môn của Quản trị viên lần đầu 180, các lần sau 160 (L39) (Phần 5 mục A4; biên bản thử web thật việc 5, việc 6 tuần 12). Để biết lỗi nằm ở cách đếm của giao diện hay ở dữ liệu | Trần Đức Tùng | Biên bản sửa lỗi mới ghi nguyên nhân của L37, L39; nếu lỗi ở mã thì có PR sửa kèm ca kiểm thử, CI đạt |
| 4 | Thêm bước đo độ phủ và `test_webpush.py` vào CI (Phần 5 mục A1; báo cáo độ phủ của việc 13 tuần 12, mục việc nên làm tiếp). Để độ phủ được đo lại mỗi lần chạy CI, không chỉ đo một lần trên máy | Trần Đức Tùng | PR sửa `.github/workflows/ci.yml`; lần chạy CI có kết quả độ phủ và chạy `test_webpush.py`, đạt |
| 5 | Thử lại các bước của biên bản 33 (lọc tài khoản theo lớp, xuất danh sách lớp) và biên bản 34 (tìm kiếm, xếp lịch học, lịch thi) trên điện thoại Android thật (Phần 5 mục A5; [PR194], mục Chưa thử của `docs/kiem-thu/kiem-thu-web-that-viec4-tuan-12.md`). Để có kết quả trên thiết bị thật, không chỉ giả lập khổ 375 px trên máy tính | Nguyễn Thanh Tùng | Biên bản 33, 34 và `docs/kiem-thu/kiem-thu-web-that-viec4-tuan-12.md` có kết quả thử trên điện thoại thật kèm ảnh; PR cập nhật |
| 6 | Tiếp tục theo dõi RSS của API trên máy chủ đến 31/12 (Phần 5 mục A6; việc 5 tuần 11; [báo cáo 01] mục 8.4o). Để ghi được kết luận điều kiện 3 mốc T+30, thay cho "đạt một phần, đang theo dõi" | Trương Thanh Vui | [báo cáo 01] có mục mới ghi số lần đo, trung vị, cao nhất, số lần vượt 60 MB từ 15/12 đến 31/12 và kết luận điều kiện 3 |
| 7 | Nhật ký AI và báo cáo tuần 13: mỗi thành viên gửi phần của mình (việc đã làm, số giờ, tự đánh giá, nhật ký AI có mã phiên), tổng hợp thành bản chung | Cả nhóm | `docs/ai-log/tuan-13.md` và `docs/bao-cao-tuan/tuan-13.md`; báo cáo có link commit, PR, tệp; Phần 3 phản hồi đủ nhận xét của thầy tuần 12 |

**Xin ý kiến giảng viên:**
1. Theo kế hoạch tuần 12, nhóm đã hoàn thành các việc sửa mã và nộp đủ minh chứng trên trang Quản lý Đề tài. Tuy nhiên, một số việc liên quan đến sửa lỗi và phát triển dự án vẫn còn tồn đọng (Phần 5). Nhóm xin ý kiến thầy: nhóm có nên tiếp tục thực hiện kế hoạch tuần 13 (Phần 6) hay kết thúc và chờ thông báo từ hội đồng ?
2. Nếu thầy đồng ý cho nhóm thực hiện kế hoạch tuần 13, nhóm xin thầy hướng dẫn: nhóm có cần cập nhật các minh chứng mới vào báo cáo cuối cùng và lên trang Quản lý Đề tài hay không, và cập nhật theo cách nào ?
3. Thầy cho nhóm hỏi phương án của nhóm về báo cáo trước hội đồng bằng trực tuyến với lý do nhóm bị trùng với lịch thi kết thúc môn học lại. Phương án này có được chấp nhận không, và thời gian báo cáo cụ thể như thế nào ?

---

## Phần 7. Khai báo công cụ AI

Trong tuần 12, nhóm sử dụng Claude Code (Anthropic), gồm Claude Opus 5.6 (Nguyễn Thanh Tùng), Claude Opus 5.5 (Trần Đức Tùng, Nguyễn Thanh Tùng) và Claude Sonnet 5.5, Sonnet 5.6 (Trương Thanh Vui), cho các công việc sau:
- cập nhật biên bản 05, 33, 34 và thử trên web thật; minh chứng việc 9, 10; tổng hợp nhật ký AI và báo cáo tuần 12 (Nguyễn Thanh Tùng);
- quyền ghi điểm nhập tay của giáo viên và ca kiểm thử; quy tắc cột tính điểm ở máy chủ và ca kiểm thử; thử trên web thật biên bản 20, 35, 36; cập nhật [D3] mục 17, [Bảng 2] mục 11 (Trần Đức Tùng);
- phiếu xét tốt nghiệp theo hồ sơ; cập nhật minh chứng các biên bản và thử trên web thật; biên bản 26; quy ước mã, phân tích tĩnh, quét secret; minh chứng kết quả nổi bật; thao tác CI/CD, cài máy chủ (Trương Thanh Vui);
- phần ngoài kế hoạch: tỉ lệ Bảng điểm sinh viên; thử trên web thật sau khi cài `fe5aab4`; tách mã từng trang giảm LCP; bảng theo dõi yêu cầu tuần 12, RSS, ghi nhận sự cố điện; kiểm tra sau khi cài `c639256`, đo LCP và RSS; gộp tài liệu (Trương Thanh Vui).

Chi tiết từng việc, phần sinh viên tự kiểm tra và các sai sót của AI được ghi trong `docs/ai-log/tuan-12.md`. Lệch quy ước nhãn: `e257289` ([PR187]) có `[AI]` nhưng thiếu `Co-Authored-By`; `d8fcb9d` ([PR188]), `9a81ebe` ([PR191]), `36e3caf` ([PR192]) tiêu đề PR có `[AI]` nhưng commit thiếu `[AI]` và `Co-Authored-By`. Mô tả [PR194] có tóm tắt nhưng các mục của mẫu PR để trống.

---

## Phụ lục A. Commit trong tuần 12

### Nguyễn Thanh Tùng

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `1e32aaa` | 22/12 | Cập nhật biên bản 05, 33, 34, thử trên web thật (việc 4) | [PR194] |
| `934be51` | 24/12 | Nhật ký AI tuần 12 (việc 19) | [PR197] |
| `a26d810` | 24/12 | Sửa mục sai sót của AI trong nhật ký AI tuần 12 (việc 19) | [PR198] |

Commit gộp PR do Nguyễn Thanh Tùng bấm Merge: `81c507d` ([PR184]), `9dd3f39` ([PR185]), `ab1381b` ([PR195]).

### Trần Đức Tùng

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `e257289` | 20/12 | Giáo viên chỉ ghi điểm nhập tay môn, lớp học phần mình dạy (việc 1) | [PR187] |
| `d8fcb9d` | 20/12 | Máy chủ kiểm tra phần chia từng bài và điểm trực tuyến theo cột tính điểm (việc 2) | [PR188] |
| `9a81ebe` | 21/12 | Thử trên web thật biên bản 20, 35, 36 (việc 6) | [PR191] |
| `36e3caf` | 21/12 | [D3] mục 17, [Bảng 2] mục 11 về thông báo đẩy (việc 7) | [PR192] |
| `edda71f` | 24/12 | Bổ sung 13 sơ đồ DFD theo chức năng F1–F13 (việc 11) | [PR196] |

Commit gộp PR do Trần Đức Tùng bấm Merge: `b55d9c7` ([PR186]), `af0ab4b` ([PR189]), `9ef8984` ([PR190]), `b87ca58` ([PR193]), `c639256` ([PR194]), `64ecbe8` ([PR197]), `bea908a` ([PR198]), `5100454` ([PR199]).

### Trương Thanh Vui

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `96b0725` | 20/12 | Phiếu xét tốt nghiệp theo hồ sơ, dọn tệp minh chứng (việc 3) | [PR184] |
| `1320493` | 20/12 | Minh chứng gộp, cài đặt; quy ước mã, phân tích tĩnh, quét secret (việc 5, 12) | [PR185] |
| `f8ed817` | 20/12 | Biên bản 26: giữ khóa luận demo đầu tiên, đã gắn tài khoản (việc 8) | [PR185] |
| `8eabc37` | 20/12 | Thử trên web thật 4 tài khoản, biên bản 04, 16, 18, 24, 25 (việc 5) | [PR185] |
| `a3727d2` | 20/12 | Bảng điểm sinh viên tỉ lệ và điểm tổng kết khớp Bảng điểm giáo viên (ngoài kế hoạch) | [PR186] |
| `5d70b2b` | 21/12 | Minh chứng kết quả nổi bật (việc 17) | [PR189] |
| `a071a5c` | 21/12 | Biên bản 38, 39: kết quả cài và thử trên web thật (ngoài kế hoạch) | [PR190] |
| `0c746d0` | 22/12 | Bảng theo dõi yêu cầu tuần 12, số liệu RSS, link demo (ngoài kế hoạch) | [PR193] |
| `7ce6924` | 22/12 | Ghi nhận máy chủ khởi động lại do sự cố điện bên ngoài (ngoài kế hoạch) | [PR193] |
| `132420f` | 22/12 | Tách mã từng trang giảm LCP (ngoài kế hoạch) | [PR193] |
| `bae7253` | 22/12 | Đổi số biên bản LCP thành 42 | [PR193] |
| `d3332a8` | 22/12 | Cập nhật tình trạng LCP trong bảng theo dõi | [PR193] |
| `1c2c544` | 22/12 | Gộp nhánh tài liệu theo dõi vào nhánh LCP | [PR193] |
| `f434875` | 24/12 | Kết quả cài bản mới, thử trang và đo LCP trên web thật, RSS (ngoài kế hoạch) | [PR195] |
| `894f872` | 25/12 | Gộp 27 tài liệu không được tham chiếu thành 6 tệp (ngoài kế hoạch) | [PR199] |

Commit gộp PR do Trương Thanh Vui bấm Merge: `8832a64` ([PR187]), `fe5aab4` ([PR188]), `bca701f` ([PR191]), `d4bb694` ([PR192]), `c1815ef` ([PR196]).

---

## Phụ lục B. Kiểm tra, phê duyệt và gộp PR trong tuần 12

| PR | Người mở | Review | Người gộp | Ngày gộp |
|---|---|---|---|---|
| [PR184] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: phiếu lấy họ tên, lớp, ngành theo hồ sơ (phiếu đã duyệt, từ chối giữ nguyên); dọn tệp không còn dùng khi nộp lại, xóa tài khoản; lệnh dọn mặc định chỉ liệt kê; có kiểm thử máy chủ | Nguyễn Thanh Tùng | 20/12 |
| [PR185] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: tài liệu và minh chứng, script quét secret chỉ đọc git, không đổi mã; lệch tỉ lệ điểm Bảng điểm sinh viên nên xử lý ở PR riêng | Nguyễn Thanh Tùng | 20/12 |
| [PR186] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: Bảng điểm sinh viên và trang Xét tốt nghiệp dùng chung cách tính với Bảng điểm giáo viên, CI đạt | Trần Đức Tùng | 20/12 |
| [PR187] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: sửa lỗi theo phân công | Trương Thanh Vui | 21/12 |
| [PR188] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: cập nhật tiếp hạng mục tỉ lệ điểm | Trương Thanh Vui | 21/12 |
| [PR189] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: liệt kê đủ các loại minh chứng, ghi rõ nhóm chưa có | Trần Đức Tùng | 21/12 |
| [PR190] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: ảnh khớp nội dung (tỉ lệ GEN101 hai phía cùng 4/35/11/50), có ghi phần chưa thử | Trần Đức Tùng | 21/12 |
| [PR191] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: minh chứng kiểm thử trên web thật | Trương Thanh Vui | 22/12 |
| [PR192] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: chỉ cập nhật 2 tệp tài liệu, không đổi mã | Trương Thanh Vui | 22/12 |
| [PR193] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: tách mã từng trang giữ nguyên phân quyền và dữ liệu, có xử lý khi tệp trang tải hỏng; lint, `test:logic` 322/322, build đạt khi gộp với `master` mới nhất | Trần Đức Tùng | 22/12 |
| [PR194] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: biên bản 05, 33, 34 ghi đúng tình trạng gộp và cài; ảnh khớp số liệu, phần chưa thử nêu rõ | Trần Đức Tùng | 22/12 |
| [PR195] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: chỉ cập nhật tài liệu (kết quả cài, thử trang và LCP trên web thật, RSS), không đổi mã | Nguyễn Thanh Tùng | 24/12 |
| [PR196] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: cập nhật sơ đồ | Trương Thanh Vui | 24/12 |
| [PR197] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: nhật ký AI tuần 12 | Trần Đức Tùng | 24/12 |
| [PR198] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: phần sửa mục sai sót của AI | Trần Đức Tùng | 24/12 |
| [PR199] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: nội dung 27 tài liệu giữ đủ sau khi gộp, không phát sinh link hỏng, không ảnh hưởng mã chương trình | Trần Đức Tùng | 25/12 |

---

## Phụ lục C. Link GitHub

- [PR73] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/73
- [PR143] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/143
- [PR145] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/145
- [PR168] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/168
- [PR169] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/169
- [PR170] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/170
- [PR171] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/171
- [PR172] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/172
- [PR173] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/173
- [PR184] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/184
- [PR185] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/185
- [PR186] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/186
- [PR187] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/187
- [PR188] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/188
- [PR189] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/189
- [PR190] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/190
- [PR191] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/191
- [PR192] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/192
- [PR193] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/193
- [PR194] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/194
- [PR195] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/195
- [PR196] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/196
- [PR197] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/197
- [PR198] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/198
- [PR199] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/199
- [Báo cáo tuần 12] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tuan/tuan-12.md
- [Bảng 2] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/01-nhan-xet-gvhd-gvpb.md
- [D3] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/03-giu-bo-sua-them.md
- [báo cáo 01] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/01-bao-cao-suc-khoe-may-chu.md
- [theo dõi tuần 12] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tong-ket/02-theo-doi-yeu-cau-tuan-12.md

[PR73]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/73
[PR143]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/143
[PR145]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/145
[PR168]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/168
[PR169]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/169
[PR170]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/170
[PR171]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/171
[PR172]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/172
[PR173]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/173
[PR184]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/184
[PR185]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/185
[PR186]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/186
[PR187]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/187
[PR188]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/188
[PR189]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/189
[PR190]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/190
[PR191]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/191
[PR192]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/192
[PR193]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/193
[PR194]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/194
[PR195]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/195
[PR196]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/196
[PR197]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/197
[PR198]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/198
[PR199]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/199
[Báo cáo tuần 12]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tuan/tuan-12.md
[Bảng 2]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/01-nhan-xet-gvhd-gvpb.md
[D3]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/03-giu-bo-sua-them.md
[báo cáo 01]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/01-bao-cao-suc-khoe-may-chu.md
[theo dõi tuần 12]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tong-ket/02-theo-doi-yeu-cau-tuan-12.md
