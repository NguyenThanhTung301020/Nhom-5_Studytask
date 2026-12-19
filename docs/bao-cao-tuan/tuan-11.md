# Báo cáo tuần 11

**Đề tài:** Xây dựng website quản lý deadline học tập cho sinh viên (sản phẩm: StudyTask)  
**GVHD:** TS. Huỳnh Xuân Phụng  
**Nhóm:**  
- Nguyễn Thanh Tùng (24TX810027)  
- Trần Đức Tùng (24TX810026)  
- Trương Thanh Vui (24TX810021)  

**Thời gian:** 14/12 – 19/12/2026

**Repo GitHub (public):** https://github.com/NguyenThanhTung301020/Nhom-5_Studytask  

---

## Phần 1. Tóm tắt

- **Nguyễn Thanh Tùng:** máy chủ kiểm tra cấu trúc, kiểu dữ liệu khi ghi deadline, bài tập, tài liệu, lịch học, điểm nhập tay ([PR153]); giảm LCP di động, trang thật di động 87 → 93 điểm, LCP 3,57 → 2,96 s, chưa dưới mốc 2,9 s ([PR164], [PR177]); thử nghiệm với 15 sinh viên theo 9 nhiệm vụ, SUS 64,3, chưa đo thời gian thao tác ([PR175], [PR179]); xác nhận project Firebase cũ đã bị xóa hẳn ([PR180]); chốt bảng phân công 16 module và ghi chép trao đổi chéo từ lịch sử review, chưa có buổi thuyết trình trực tiếp ([PR181]); kiểm tra, phê duyệt và gộp [PR154], [PR155], [PR161], [PR162], [PR163], [PR167], [PR174], [PR176].
- **Trần Đức Tùng:** máy chủ kiểm tra tỉ lệ quy chế điểm, 17 ca kiểm thử ([PR152]); ca Playwright luồng giáo viên, 4/4 ca đạt trong CI ([PR154]); thử lại trên web thật [PR144], [PR148] ([PR165]); cập nhật [D3] mục 17, [Bảng 2] mục 2, 11 ([PR163]); đề cương báo cáo tổng kết ([PR176]); kiểm tra, phê duyệt và gộp [PR153], [PR156], [PR157], [PR158], [PR159], [PR166], [PR168], [PR171], [PR175], [PR177], [PR178], [PR179], [PR181]; phê duyệt [PR160].
- **Trương Thanh Vui:** tìm nguyên nhân RSS của API tăng, kết luận không thấy rò rỉ bộ nhớ, có bản sửa ([PR155]); số đo RSS trên máy chủ thật sau khi cài bản sửa ([PR182]); ghi nhận hai lần khởi động lại máy chủ ([PR166]); Bảng điểm có điểm thành phần ([PR157], [PR160]); khóa luận gắn tài khoản, tệp minh chứng trên máy chủ, theo nhóm 1–3 sinh viên, thư viện tham khảo ([PR158], [PR159], [PR161], [PR162], [PR178]); ẩn học phần chưa đến kỳ ([PR156]); kiểm tra, phê duyệt và gộp [PR152], [PR164], [PR165], [PR169], [PR170], [PR172], [PR173], [PR180].

**Ngoài kế hoạch** (không tính vào khối lượng theo kế hoạch):
- Nguyễn Thanh Tùng: lọc tài khoản theo lớp, xuất danh sách lớp ([PR169]); ô tìm ở trang Xếp lịch học và Lịch thi ([PR171]).
- Trần Đức Tùng: 6 sơ đồ thiết kế ([PR170]); trang Lịch theo tháng ([PR172]); ô tìm ở trang Tin tức và Thông báo ([PR173]).
- Trương Thanh Vui: chuông và thông báo đẩy tin nhắn Liên hệ ([PR167], [PR168]); sắp xếp danh sách lớn ([PR174]).

---

## Phần 2. Tự đánh giá của các thành viên

### 2.1. Nguyễn Thanh Tùng

**Việc làm được:**
- Việc 1: máy chủ kiểm tra cấu trúc, kiểu dữ liệu khi ghi deadline, bài tập, tài liệu, lịch học, điểm nhập tay; dữ liệu sai bị từ chối (400), không ghi vào CSDL. Phần kiểm tra chạy sau bước kiểm tra quyền nên quyền không đổi; mục cũ không đổi vẫn ghi lại được, chạy thử trên bản sao CSDL không có mục nào bị chặn. Kiểm thử `tests/server/test_shared_validation.py` chạy trong CI; sửa lỗi 22, [Bảng 2] mục 8, [D3] mục 5 cập nhật ([PR153], Trần Đức Tùng kiểm tra, phê duyệt và gộp).
- Việc 4: giảm LCP trên di động: tải trước `logo.png`, Chart.js chỉ nạp khi mở trang Thống kê, Bootstrap JS không chặn hiển thị; thêm ca kiểm thử logic và e2e ([PR164], Trương Thanh Vui kiểm tra, phê duyệt và gộp). Đo lại trên trang thật sau khi cập nhật máy chủ, 5 lượt mỗi chế độ: di động 87 → 93 điểm, LCP 3,57 → 2,96 s; máy tính 99 điểm, LCP 0,86 → 0,83 s. LCP di động vẫn chưa dưới mốc 2,9 s; không còn đủ thời gian giảm tiếp, nhóm nhận khuyết điểm và ghi vào hạn chế của đề tài. Sửa lỗi 30, [D3] mục 9, [Bảng 2] mục 6 cập nhật ([PR177], Trần Đức Tùng kiểm tra, phê duyệt và gộp).
- Việc 10: tổ chức lần thử mới với nhóm sinh viên theo 9 nhiệm vụ: 15 người, mỗi người một tài khoản thử riêng, chia 2 đợt. Theo tự khai: hoàn thành 133/133 lượt, 90/133 (67,7%) không cần hỗ trợ; SUS trung bình 64,3/100; 11/15 người muốn dùng tiếp. Có kịch bản, phiếu ghi nhận, công cụ tính KPI `scripts/kiem-thu/tong-hop-thu-nghiem.py` và minh chứng 15 phiếu ẩn danh; [D3] mục 18, [Bảng 2] mục 3 cập nhật ([PR175], [PR179], Trần Đức Tùng kiểm tra, phê duyệt và gộp). Chưa đo thời gian thao tác, thời gian tra cứu, tỉ lệ nộp đúng hạn vì không bấm giờ từng nhiệm vụ; nhóm ghi nhận là giới hạn phạm vi.
- Việc 15: xác nhận project Firebase cũ đã bị xóa hẳn sau hạn khôi phục: 2 ảnh chụp và kết quả gọi API; biên bản gỡ Firebase cập nhật ([PR180], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Việc 12: chốt bảng phân công 16 module ở tài liệu thiết kế 08, ba thành viên xác nhận; bổ sung tệp mới từ [PR152]–[PR175] vào đúng module. Ghi chép trao đổi chéo theo module lập từ lịch sử review PR (người mở PR trình bày, người review hỏi), 11 lượt hỏi đáp trên 9 module; [Bảng 2] mục 2 cập nhật ([PR181], Trần Đức Tùng kiểm tra, phê duyệt và gộp). Nhóm nhận khuyết điểm: không còn đủ thời gian nên không tổ chức buổi thuyết trình chéo trực tiếp.
- Việc 11: tổng hợp nhật ký AI và báo cáo tuần 11 từ phần của từng thành viên.
- Ngoài kế hoạch: bộ lọc theo lớp ở Quản lý tài khoản, xuất danh sách lớp ra CSV ([PR169], Trương Thanh Vui kiểm tra, phê duyệt và gộp); ô tìm theo từ khóa ở trang Xếp lịch học và Lịch thi, gõ không dấu được ([PR171], Trần Đức Tùng kiểm tra, phê duyệt và gộp).

### 2.2. Trần Đức Tùng

**Việc làm được:**
- Việc 2: máy chủ kiểm tra tỉ lệ điểm của quy chế khi ghi `gradingPolicies`: tổng phải đúng 100%, mỗi tỉ lệ trong giới hạn theo nhóm môn, chuyên cần không quá 20%, bắt buộc có điểm cuối kỳ. Gọi thẳng API với tỉ lệ sai bị từ chối (400), tỉ lệ đúng lưu được, giáo viên vẫn bị chặn ghi như cũ. Kiểm thử `tests/server/test_policy_limits.py` 17 ca, chạy trong CI; biên bản sửa lỗi 23; [D3] mục 8 cập nhật ([PR152], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Việc 3: thêm ca Playwright luồng giáo viên: giáo viên giao bài tập, nhập điểm theo lớp, sinh viên mở Bảng điểm thấy điểm tổng kết. Ca mới dùng môn và tài khoản sinh viên riêng, không ảnh hưởng 3 ca cũ. Cả 4/4 ca đạt, chạy trong CI (job `e2e`); biên bản kiểm thử e2e và [D3] mục 13 cập nhật ([PR154], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Việc 9: thử lại trên web thật sau khi Trương Thanh Vui cập nhật máy chủ. Với [PR148]: tài khoản sinh viên chỉ nhận 6 tài khoản thay vì 1.231 (hồ sơ của mình và 5 giáo viên), hồ sơ người khác trả 403, trang Môn học vẫn hiện tên giảng viên. Với [PR144]: số liệu Dashboard, Deadline, Trắc nghiệm, Môn học khớp nhau, 5/5 mục đạt. Có 6 ảnh minh chứng; tài liệu sửa lỗi 19, 21 và [Bảng 2] mục 4 cập nhật ([PR165], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Việc 13: [D3] mục 17 ghi thông báo đẩy nhắc deadline đã được GVHD đồng ý dời ra ngoài phạm vi đợt này; [Bảng 2] mục 11 chuyển sang "Đạt, đã thay đổi phương án"; [Bảng 2] mục 2 thêm tài liệu kiến trúc [PR150]. Các mục không còn ghi "chờ ý kiến" ([PR163], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Việc 14: đề cương báo cáo tổng kết `docs/bao-cao-tong-ket/00-de-cuong.md` theo mẫu báo cáo đồ án tốt nghiệp của Khoa: 3 phần, 9 chương, 12 phụ lục; mỗi mục có nội dung chính, tài liệu nguồn trong repo, phần còn thiếu và người viết. Nội dung bám hồ sơ đã được GVHD xác nhận (Mục tiêu, Phạm vi, Bản cam kết); bỏ bớt các việc làm thêm không kịp trước hạn nộp; người viết từng mục khớp bảng phân công đã nộp ([PR176], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp). Nhóm nhận khuyết điểm: không còn đủ thời gian nên không thực hiện các việc làm thêm nêu trong đề cương (mục 7).
- Ngoài kế hoạch: bổ sung 6 sơ đồ thiết kế: thành phần, triển khai, ERD (quan hệ logic), tuần tự ghi dữ liệu chung, trạng thái đề trắc nghiệm, trạng thái phiếu xét tốt nghiệp ([PR170], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Ngoài kế hoạch: trang Lịch theo tháng, khung ngày đang chọn cao bằng lưới tháng, cuộn bên trong, có ô tìm và nút thu gọn ([PR172]); trang Tin tức và Thông báo thêm ô tìm kiếm, gõ không dấu được ([PR173]). Hai PR chỉ đổi giao diện, không đổi dữ liệu hay phân quyền; Trương Thanh Vui kiểm tra, phê duyệt và gộp. Chưa thử trên web thật.

### 2.3. Trương Thanh Vui

**Việc làm được:**
- Việc 5: tìm nguyên nhân RSS của API tăng. Kết luận: trong các phép đo không thấy rò rỉ bộ nhớ; RSS tăng theo số lượt đọc `sharedData/global` cùng lúc, vì bộ cấp phát giữ lại phần bộ nhớ đã giải phóng; lặp lại cùng một tải thì đỉnh không tăng. Đã sửa: API trả bộ nhớ đã giải phóng định kỳ, chỉnh cấu hình bộ cấp phát, nginx nén JSON. Trên API thử với tải giả lập, sau các đợt 50 người dùng ảo RSS đứng ở khoảng 58 MB (trước 130–173 MB), đỉnh 112 MB (trước 545 MB); đổi lại phản hồi chậm hơn. Kết quả ghi vào [báo cáo 01] mục 8.4j, 8.7 ([PR155], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp). Bản sửa đã cài lên máy chủ; theo dõi RSS trên máy chủ thật khoảng 3 ngày (443 lần đo): thường 40–55 MB, không tăng dần, giảm so với trước khi sửa (80 MB, đỉnh 248 MB); còn 2/443 lần vượt 60 MB thoáng qua và đỉnh khi nhiều yêu cầu cùng lúc 85–96 MB ([báo cáo 01] mục 8.4l; [PR182], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp). Kế hoạch theo dõi 2–3 tuần nhưng không còn đủ thời gian, nên điều kiện 3 chỉ ghi đạt một phần; nhóm nhận khuyết điểm. Ghi nhận hai lần khởi động lại máy chủ ngày 15/12 vào [báo cáo 01] mục 8.4k ([PR166], Trần Đức Tùng kiểm tra, phê duyệt và gộp).
- Việc 6: trang Bảng điểm cho sinh viên xem điểm thành phần (chuyên cần, bài tập, giữa kỳ, cuối kỳ) và tỉ lệ từng học phần, dùng chung cách tính với điểm tổng kết nên số liệu khớp ([PR157], Trần Đức Tùng kiểm tra, phê duyệt và gộp); trên màn hình rộng điểm thành phần hiện thành cột ([PR160], Trần Đức Tùng phê duyệt). Sửa lỗi 25. Chưa thử trên web thật bằng tài khoản đăng nhập.
- Việc 7: khóa luận gắn với tài khoản sinh viên và giảng viên hướng dẫn, tệp minh chứng lưu trên máy chủ, máy chủ kiểm tra quyền khi tải lên, tải về ([PR158]); khóa luận theo nhóm 1–3 sinh viên, có sinh viên khóa trước làm lại ([PR159]); Trần Đức Tùng kiểm tra, phê duyệt và gộp. Khóa luận đã hoàn thành vào thư viện tham khảo, sinh viên không liên quan không thấy đề tài đang làm ([PR161]); bộ nạp bảng điểm mẫu các học kỳ trước cho sinh viên khóa trước làm lại ([PR162]); Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp. Dữ liệu đã cài và nạp lên máy chủ; biên bản sửa lỗi 26 và tài liệu phân quyền 03 cập nhật theo mã đã cài ([PR178], Trần Đức Tùng kiểm tra, phê duyệt và gộp). Chưa thử trên web thật bằng tài khoản đăng nhập.
- Việc 8: ẩn học phần chưa đến kỳ ở Bảng điểm của giáo viên và các ô chọn môn ở Quy chế điểm, Deadline, Trắc nghiệm; Bảng điểm của sinh viên không ghi "Đang học" cho học phần chưa đến kỳ. Chỉ lọc phần hiển thị, dữ liệu điểm giữ nguyên; có ca kiểm thử logic ([PR156], Trần Đức Tùng kiểm tra, phê duyệt và gộp). Chưa thử trên web thật bằng tài khoản đăng nhập.
- Ngoài kế hoạch: chuông thông báo có dòng cho tin nhắn Liên hệ, số đếm khớp danh sách ([PR167], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp); thông báo đẩy tin nhắn Liên hệ khi đã đóng ứng dụng, sửa lỗi 32 ([PR168], Trần Đức Tùng kiểm tra, phê duyệt và gộp), chưa thử gửi thật qua dịch vụ đẩy FCM/Apple; bộ sắp xếp cho các danh sách lớn, xuất CSV theo thứ tự đang xem, sửa lỗi 37 ([PR174], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).

---

## Phần 3. Phản hồi nhận xét của giảng viên

Nhận xét của thầy về báo cáo tuần 10 (kết quả: đã duyệt), phần "Việc cần làm":

| Ý kiến của thầy | Thực tế tuần 11 | Minh chứng |
|---|---|---|
| (1) Báo cáo chưa có số giờ của từng thành viên; từ tuần 11 thêm cột giờ vào bảng phân việc | **Đã tiếp thu:** Phần 4 thêm cột "Thời gian push" cho từng việc, ghi thời điểm commit cuối cùng của PR được đẩy lên GitHub (theo lịch sử commit). Kế hoạch tuần 11 lập trước khi có nhận xét nên chưa có cột này | Phần 4 |
| (2) LCP di động 3,46 s, chưa cải thiện so với mốc 2,9 s; tuần 11 ưu tiên xử lý và báo cáo số đo cụ thể sau tối ưu | **Đạt một phần:** đã tối ưu (tải trước `logo.png`, Chart.js chỉ nạp khi mở trang Thống kê, Bootstrap JS không chặn hiển thị). Lighthouse, 5 lượt mỗi chế độ, lấy trung vị: trên máy, di động 86 → 96 điểm, LCP 3,31 → 2,70 s; trên trang thật sau khi cập nhật máy chủ, di động 87 → 93 điểm, LCP 3,57 → 2,96 s; máy tính 99 điểm, LCP 0,86 → 0,83 s. LCP di động trên trang thật đã giảm khoảng 0,6 s nhưng **vẫn chưa dưới mốc 2,9 s**; không còn đủ thời gian giảm tiếp, nhóm nhận khuyết điểm và ghi vào hạn chế của đề tài. Số đo ghi tại [D3] mục 9, [Bảng 2] mục 6 | [PR164], [PR177] |
| (3) Mốc T+30 đạt 2/5 điều kiện, RSS API vẫn vượt ngưỡng; báo cáo tuần 11 nêu rõ hạng mục nào đã xử lý để đủ điều kiện | **Hạng mục đã xử lý là điều kiện 3 (RSS API), đạt một phần; không thực hiện tiếp, nhóm nhận khuyết điểm.** Đã tìm nguyên nhân (không thấy rò rỉ bộ nhớ), sửa trong mã nguồn và cài lên máy chủ. Theo dõi trên máy chủ thật khoảng 3 ngày (443 lần đo): RSS thường 40–55 MB, không tăng dần (trước khi sửa 80 MB, đỉnh 248 MB); còn 2 lần vượt 60 MB thoáng qua và đỉnh khi nhiều yêu cầu cùng lúc 85–96 MB. Kế hoạch theo dõi 2–3 tuần nhưng không còn đủ thời gian, nên chưa ghi "đạt". Điều kiện 1, 2 giữ như đã ghi ở báo cáo tuần 10 (Phần 3, ý 4). Nhóm dừng ở kết luận 2/5 và ghi vào hạn chế của đề tài | [PR155], [PR182] |
---

## Phần 4. Tình trạng các việc trong kế hoạch tuần 11

Cột "Thời gian push" ghi thời điểm commit cuối cùng của PR được đẩy lên GitHub (ngày/tháng giờ:phút, theo lịch sử commit).

| # | Việc | Người phụ trách | Tình trạng | Minh chứng | Thời gian push |
|---|---|---|---|---|---|
| 1 | Kiểm tra cấu trúc và kiểu dữ liệu ở máy chủ khi ghi deadline, bài tập, tài liệu, lịch học, điểm nhập tay | Nguyễn Thanh Tùng | **Đạt:** dữ liệu sai bị từ chối (400); ca kiểm thử trong `tests/server/`, CI đạt; [Bảng 2] mục 8 cập nhật; Trần Đức Tùng phê duyệt và gộp | [PR153] | 14/12 15:23 |
| 2 | Máy chủ kiểm tra tỉ lệ điểm của quy chế (giới hạn từng tỉ lệ, tổng 100%) | Trần Đức Tùng | **Đạt:** tỉ lệ sai bị từ chối (400), tỉ lệ đúng lưu được; 17 ca trong `tests/server/test_policy_limits.py`, CI đạt; [D3] mục 8 cập nhật; Trương Thanh Vui phê duyệt và gộp | [PR152] | 14/12 13:15 |
| 3 | Ca Playwright luồng giáo viên: giao bài tập, nhập điểm, sinh viên xem được điểm | Trần Đức Tùng | **Đạt:** ca mới đạt trong CI (job `e2e`), tổng 4/4 ca; biên bản kiểm thử e2e và [D3] mục 13 cập nhật; Nguyễn Thanh Tùng phê duyệt và gộp | [PR154] | 14/12 16:56 |
| 4 | Cải thiện LCP trên di động, đo lại bằng Lighthouse | Nguyễn Thanh Tùng | **Đạt:** có PR và số đo trước, sau ghi vào [D3] mục 9. Trang thật di động 87 → 93 điểm, LCP 3,57 → 2,96 s, vẫn chưa dưới mốc 2,9 s. **Ghi nhận khuyết điểm của nhóm:** không còn đủ thời gian giảm tiếp LCP di động, ghi vào hạn chế của đề tài | [PR164], [PR177] | 15/12 19:36 (PR164); 18/12 10:00 (PR177) |
| 5 | Tìm nguyên nhân RSS của API tăng (điều kiện 3 mốc T+30) | Trương Thanh Vui | **Đạt một phần:** có kết luận kèm số đo (không thấy rò rỉ) ghi vào [báo cáo 01] mục 8.4j, có PR sửa; Nguyễn Thanh Tùng phê duyệt và gộp. Bản sửa đã cài, theo dõi trên máy chủ thật khoảng 3 ngày: RSS thường 40–55 MB, không tăng dần, còn 2/443 lần vượt 60 MB ([báo cáo 01] mục 8.4l). **Ghi nhận khuyết điểm của nhóm:** không còn đủ thời gian theo dõi 2–3 tuần như kế hoạch nên điều kiện 3 chưa ghi đạt | [PR155], [PR166], [PR182] | 14/12 13:06 (PR155); 16/12 08:52 (PR166); 18/12 11:27 (PR182) |
| 6 | Bảng điểm chi tiết cho sinh viên: điểm thành phần | Trương Thanh Vui | **Đạt:** sinh viên xem được điểm thành phần và tỉ lệ từng học phần, khớp điểm tổng kết; CI đạt; Trần Đức Tùng phê duyệt; chưa thử trên web thật bằng tài khoản đăng nhập | [PR157], [PR160] | 14/12 19:32 (PR157); 15/12 09:07 (PR160) |
| 7 | Hoàn thiện dữ liệu khóa luận trong CSDL | Trương Thanh Vui | **Đạt:** khóa luận gắn tài khoản sinh viên, giảng viên hướng dẫn, có tệp minh chứng; máy chủ kiểm tra quyền tải lên, tải về; dữ liệu đã cập nhật lên máy chủ; CI đạt; chưa thử trên web thật bằng tài khoản đăng nhập | [PR158], [PR159], [PR161], [PR162], [PR178] | 14/12 19:39 (PR158); 15/12 08:27 (PR159); 15/12 09:07 (PR161); 15/12 09:45 (PR162); 18/12 11:31 (PR178) |
| 8 | Hiển thị môn học theo trạng thái: ẩn học phần chưa đến kỳ | Trương Thanh Vui | **Đạt:** học phần chưa đến kỳ không còn ở các trang trong kế hoạch; có ca kiểm thử; CI đạt; Trần Đức Tùng phê duyệt và gộp; chưa thử trên web thật bằng tài khoản đăng nhập | [PR156] | 14/12 14:28 |
| 9 | Thử lại trên web thật [PR148], [PR144] | Trần Đức Tùng | **Đạt:** sinh viên chỉ nhận 6 tài khoản thay vì 1.231; số liệu Dashboard, Deadline, Trắc nghiệm, Môn học đạt 5/5 mục; kết quả ghi vào sửa lỗi 19, 21; [Bảng 2] mục 4 cập nhật; Trương Thanh Vui phê duyệt và gộp. Deadline quá hạn và đề thi trực tuyến chưa thử được trên web thật vì tài khoản thử không có dữ liệu này | [PR165] | 16/12 08:34 |
| 10 | [D3] mục 18: cho nhóm sinh viên thử 9 nhiệm vụ, đo KPI thao tác | Nguyễn Thanh Tùng | **Đạt một phần:** biên bản có số người (15), thời gian, phản hồi, tỉ lệ hoàn thành (tự khai) và SUS; chưa đo thời gian thao tác, thời gian tra cứu; [D3] mục 18 cập nhật | [PR175], [PR179] | 17/12 19:10 (PR175); 18/12 11:49 (PR179) |
| 11 | Nhật ký AI và báo cáo tuần 11 | Cả nhóm | **Đạt:** báo cáo tuần 11 là tài liệu này; nhật ký AI tuần 11 tổng hợp phần của ba thành viên | [Báo cáo tuần 11], [Nhật ký AI tuần 11] | Chưa push |
| 12 | Chốt bảng phân công module ở tài liệu thiết kế 08 và thuyết trình chéo | Nguyễn Thanh Tùng | **Đạt một phần:** bảng phân công 16 module đã chốt, ba thành viên xác nhận ([D08] mục 12.3); ghi chép trao đổi chéo lập từ lịch sử review PR, 11 lượt hỏi đáp trên 9 module; [Bảng 2] mục 2 cập nhật; Trần Đức Tùng phê duyệt và gộp. **Ghi nhận khuyết điểm của nhóm:** không còn đủ thời gian nên không tổ chức buổi thuyết trình chéo trực tiếp như kế hoạch | [PR181] | 18/12 18:48 |
| 13 | Cập nhật [D3] mục 17 và [Bảng 2] mục 2, 11 theo ý kiến GVHD và kết quả tuần 10 | Trần Đức Tùng | **Đạt:** các mục không còn ghi "chờ ý kiến" hay việc đã xong; Nguyễn Thanh Tùng phê duyệt và gộp | [PR163] | 15/12 15:48 |
| 14 | Lập đề cương báo cáo tổng kết | Trần Đức Tùng | **Đạt một phần:** đề cương trong `docs/bao-cao-tong-ket/`, có nguồn, phần còn thiếu và tên người viết từng mục; Nguyễn Thanh Tùng phê duyệt và gộp. **Ghi nhận khuyết điểm của nhóm:** không còn đủ thời gian nên không thực hiện các việc làm thêm nêu trong đề cương (mục 7) | [PR176] | 18/12 16:23 |
| 15 | Kiểm tra project Firebase cũ đã bị xóa hẳn | Nguyễn Thanh Tùng | **Đạt:** có ảnh chụp minh chứng; biên bản gỡ Firebase cập nhật; Trương Thanh Vui phê duyệt và gộp | [PR180] | 18/12 18:08 |

---

## Phần 5. Kế hoạch tuần 12 (21/12 – 26/12/2026)

Tuần 12 ưu tiên sửa các lỗi tồn đọng từ lâu còn ghi trong [Bảng 2]; cập nhật minh chứng trên GitHub cho các lỗi đã sửa nhưng biên bản còn ghi "chưa cài" hoặc "chưa thử trên web thật"; sau đó nộp đủ các minh chứng thầy nêu trên trang Quản lý Đề tài (việc 9–18). Nhóm không tái hiện hay cập nhật các lỗi mới phát sinh. Các hạng mục còn lại do trễ tiến độ được ghi vào hạn chế của đề tài. Việc có sửa mã làm trước; việc sửa lỗi và cập nhật minh chứng trên GitHub (việc 1–8) làm trước để các minh chứng nộp lên trang Quản lý Đề tài dùng đúng tình trạng mới.

**Nhóm A: bắt buộc**

| # | Công việc | Người phụ trách | Kết quả cần đạt |
|---|---|---|---|
| 1 | Thu hẹp quyền ghi điểm nhập tay của giáo viên theo môn được phân công: phần còn lại của [Bảng 2] mục 8 ([D3] mục 5; sổ điểm thuộc module M9) | Trần Đức Tùng | PR có ca kiểm thử trong `tests/server/`: giáo viên chỉ ghi được điểm môn mình dạy; CI đạt; [Bảng 2] mục 8 cập nhật |
| 2 | Đưa lên máy chủ hai quy tắc quy chế điểm còn chỉ kiểm tra ở giao diện: phần chia điểm cho từng bài và điểm tối đa của đề trực tuyến theo cột tính điểm của giáo viên (`gradingColumns`) (biên bản sửa lỗi 23, mục giới hạn; [D3] mục 8) | Trần Đức Tùng | PR có ca kiểm thử trong `tests/server/`: dữ liệu sai bị từ chối (400), dữ liệu đúng lưu được; CI đạt; biên bản 23 cập nhật |
| 3 | Phiếu xét tốt nghiệp: đồng bộ họ tên, lớp, ngành của phiếu với hồ sơ sinh viên; dọn tệp minh chứng sinh viên đã gỡ hoặc thay nhưng còn trên ổ đĩa (tồn đọng từ biên bản sửa lỗi 10 mục "Chưa làm", biên bản 11 mục "Giới hạn đã biết") | Trương Thanh Vui | PR có ca kiểm thử, CI đạt; biên bản 10, 11 cập nhật tình trạng |
| 4 | Cập nhật minh chứng trên GitHub: biên bản sửa lỗi 05, 33, 34 còn ghi "chưa gộp", "chưa cài lên máy chủ" dù PR đã gộp; biên bản 33 còn ghi "chưa thử trên giao diện thật" | Nguyễn Thanh Tùng | Các biên bản ghi đúng tình trạng hiện tại, kèm PR và ngày cài; biên bản 33 có kết quả thử trên web thật |
| 5 | Cập nhật minh chứng trên GitHub: biên bản sửa lỗi 04, 06, 07, 08, 37 còn ghi "chưa cài lên máy chủ"; biên bản 31, 32 còn ghi "chưa commit, đẩy hay cài lên máy chủ"; biên bản 16, 18 còn ghi "chưa chạy trên web đã cài"; biên bản 04, 24, 25 còn ghi "chưa thử trên web thật" hoặc "chưa thử trên giao diện"; [Bảng 2] mục 8 còn ghi "chưa cài lên máy chủ" | Trương Thanh Vui | Các biên bản và [Bảng 2] mục 8 ghi đúng tình trạng, kèm PR và ngày cài; biên bản 04, 16, 18, 24, 25 có kết quả thử trên web thật và ảnh minh chứng; chưa thử trên web thật bằng tài khoản đăng nhập |
| 6 | Cập nhật minh chứng trên GitHub: biên bản sửa lỗi 20, 35, 36 còn ghi "chưa thử trên web thật" | Trần Đức Tùng | Biên bản có kết quả thử trên web thật và ảnh minh chứng |
| 7 | Cập nhật minh chứng trên GitHub: [D3] mục 17 và [Bảng 2] mục 11: còn ghi thông báo đẩy khi đã đóng ứng dụng "chưa triển khai", "dời ra ngoài phạm vi", trong khi thông báo đẩy cho tin nhắn Liên hệ đã làm ở [PR168] | Trần Đức Tùng | [D3] mục 17 và [Bảng 2] mục 11 ghi đúng phần đã làm (thông báo đẩy tin nhắn Liên hệ) và phần vẫn dời (nhắc deadline), kèm PR |
| 8 | Dữ liệu khóa luận trên máy chủ: còn 1 khóa luận mẫu cũ chưa gắn tài khoản, không có tệp minh chứng (biên bản sửa lỗi 26) | Trương Thanh Vui | Khóa luận được gắn tài khoản hoặc gỡ; biên bản 26 cập nhật |
| 9 | Minh chứng trang Quản lý Đề tài: link repository (Git) có đầy đủ lịch sử commit trong suốt kỳ đồ án; cấp quyền truy cập cho hội đồng | Nguyễn Thanh Tùng | Nộp lên trang Quản lý Đề tài: link repository, lịch sử commit xuất tại ngày chốt; hội đồng mở được repository |
| 10 | Minh chứng trang Quản lý Đề tài: Nhật ký sử dụng AI (AI Usage Log) hoặc bản cam kết không sử dụng LLM/AI mang tính đại diện | Nguyễn Thanh Tùng | Nộp lên trang Quản lý Đề tài: nhật ký AI các tuần 1–12 |
| 11 | Minh chứng trang Quản lý Đề tài: tài liệu đặc tả yêu cầu và thiết kế (SRS/SDD) kèm theo các sơ đồ thiết kế | Trần Đức Tùng | Nộp lên trang Quản lý Đề tài: bản phạm vi đã duyệt, các tài liệu thiết kế và sơ đồ |
| 12 | Minh chứng trang Quản lý Đề tài: báo cáo phân tích tĩnh mã nguồn, báo cáo quét secret, tài liệu về coding convention | Trương Thanh Vui | Nộp lên trang Quản lý Đề tài: kết quả ESLint, kết quả quét secret, quy ước mã |
| 13 | Minh chứng trang Quản lý Đề tài: kế hoạch kiểm thử, bộ test case, mã nguồn test tự động, báo cáo độ phủ, danh sách defect và trạng thái | Trần Đức Tùng | Nộp lên trang Quản lý Đề tài: tài liệu kiểm thử, link thư mục test tự động, báo cáo độ phủ, danh sách lỗi theo các biên bản sửa lỗi kèm trạng thái |
| 14 | Minh chứng trang Quản lý Đề tài: tệp cấu hình pipeline, lịch sử các lần chạy và triển khai, link môi trường đã triển khai | Trương Thanh Vui | Nộp lên trang Quản lý Đề tài: tệp cấu hình CI, lịch sử các lần chạy CI, bảng các lần triển khai, link web đang chạy |
| 15 | Minh chứng trang Quản lý Đề tài: báo cáo thực nghiệm người dùng: kịch bản tác vụ, danh sách người tham gia (ẩn danh), dữ liệu thu thập, chỉ số đo, cải tiến đã thực hiện | Nguyễn Thanh Tùng | Nộp lên trang Quản lý Đề tài: kịch bản, biên bản thử nghiệm tuần 10, 11 và kết quả khảo sát, đã ẩn danh |
| 16 | Minh chứng trang Quản lý Đề tài: báo cáo kiểm tra trùng lặp của luận văn; danh mục tài liệu tham khảo có đánh dấu tài liệu ngoại ngữ | Nguyễn Thanh Tùng | Nộp lên trang Quản lý Đề tài: báo cáo kiểm tra trùng lặp theo công cụ Khoa yêu cầu; danh mục tài liệu tham khảo có đánh dấu tài liệu ngoại ngữ |
| 17 | Minh chứng trang Quản lý Đề tài: minh chứng cho các kết quả nổi bật: bài báo, giải thưởng, văn bản xác nhận của đơn vị sử dụng, chứng nhận sở hữu trí tuệ… | Trương Thanh Vui | Nộp lên trang Quản lý Đề tài: các minh chứng nhóm có; loại nhóm không có thì ghi rõ (xem câu 1 xin ý kiến giảng viên) |
| 18 | Minh chứng trang Quản lý Đề tài: báo cáo cuối cùng của đề tài | Nguyễn Thanh Tùng | Nộp lên trang Quản lý Đề tài: báo cáo tổng kết đã ghép các chương thành một tệp |
| 19 | Nhật ký AI và báo cáo tuần 12: mỗi thành viên gửi phần của mình (việc đã làm, số giờ, tự đánh giá, nhật ký AI có mã phiên), tổng hợp thành bản chung | Cả nhóm | `docs/ai-log/tuan-12.md` và `docs/bao-cao-tuan/tuan-12.md`; báo cáo có link commit, PR, tệp; Phần 3 phản hồi đủ nhận xét của thầy tuần 11 |

**Xin ý kiến giảng viên:**
1. Minh chứng tiêu biểu (sách, bài báo, giải thưởng): nhóm hiện chưa có minh chứng thuộc loại này. Nhóm xin ý kiến thầy về cách trình bày hoặc bổ sung phần này trong báo cáo tổng kết.
2. Phạm vi tuần 12: nhóm tập trung sửa các lỗi tồn đọng từ các tuần trước, cập nhật minh chứng cho các lỗi đã sửa và nộp các minh chứng trên trang Quản lý Đề tài; các lỗi mới phát sinh không tái hiện và không xử lý thêm. Nhóm mong nhận góp ý của thầy về phạm vi và thứ tự ưu tiên này.
3. Các hạng mục chưa hoàn thành do trễ tiến độ (điều kiện 3 của mốc T+30, LCP di động trên trang thật còn 2,96 s chưa dưới mốc 2,9 s, buổi thuyết trình chéo trực tiếp, các việc làm thêm nêu trong đề cương): nhóm ghi vào phần hạn chế của đề tài và nhận khuyết điểm. Nhóm mong nhận góp ý của thầy về cách trình bày các hạn chế này trong báo cáo tổng kết.

---

## Phần 6. Khai báo công cụ AI

Trong tuần 11, nhóm sử dụng Claude Code (Anthropic), gồm Claude Opus 5.5 (Nguyễn Thanh Tùng, Trần Đức Tùng) và Claude Sonnet 5.5 (Trương Thanh Vui), cho các công việc sau:
- kiểm tra dữ liệu khi ghi ở máy chủ; giảm LCP di động và đo Lighthouse; kịch bản, công cụ tính KPI và biên bản thử nghiệm; xác nhận xóa Firebase; chốt bảng phân công module, ghi chép trao đổi chéo; tổng hợp nhật ký AI và báo cáo tuần 11 (Nguyễn Thanh Tùng);
- kiểm tra tỉ lệ quy chế điểm ở máy chủ và ca kiểm thử; ca Playwright luồng giáo viên; hướng dẫn thử lại trên web thật và cập nhật [D3], [Bảng 2]; soạn đề cương báo cáo tổng kết (Trần Đức Tùng);
- đo RSS và giảm bộ nhớ API, ghi nhận khởi động lại máy chủ; Bảng điểm có điểm thành phần; khóa luận gắn tài khoản và tệp minh chứng; ẩn học phần chưa đến kỳ (Trương Thanh Vui);
- phần ngoài kế hoạch: lọc tài khoản theo lớp, ô tìm ở trang Xếp lịch (Nguyễn Thanh Tùng); trang Lịch theo tháng, ô tìm trang Tin tức và Thông báo (Trần Đức Tùng); chuông và thông báo đẩy tin nhắn Liên hệ, sắp xếp danh sách lớn (Trương Thanh Vui).

Chi tiết từng việc, phần sinh viên tự kiểm tra và các sai sót của AI được ghi trong `docs/ai-log/tuan-11.md`. Lệch quy ước nhãn: tiêu đề [PR157], [PR163], [PR165], [PR175], [PR176], [PR180] thiếu `[AI]`. Commit thiếu nhãn: `5c08206` ([PR154]) có `Co-Authored-By` nhưng thiếu `[AI]`; `303cc82` ([PR163]), `3b97626` ([PR165]), `9955eae`, `11ef4df` ([PR172]), `4d163e3`, `7879969` ([PR173]), `796dd24`, `966bf1b`, `efa7112`, `f4fea7c` ([PR176]) thiếu `[AI]` và `Co-Authored-By`.

---

## Phụ lục A. Commit trong tuần 11

### Nguyễn Thanh Tùng

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `053a008` | 14/12 | Máy chủ kiểm tra cấu trúc, kiểu dữ liệu khi ghi (việc 1) | [PR153] |
| `f175788` | 14/12 | Ghi mã commit và PR vào nhật ký AI (việc 1) | [PR153] |
| `5831f07` | 14/12 | Bỏ nhật ký AI tuần 11 khỏi PR việc 1 | [PR153] |
| `1d1846b` | 15/12 | Giảm LCP di động: tải trước logo, nạp Chart.js khi cần, Bootstrap JS defer (việc 4) | [PR164] |
| `7b4bc0c` | 16/12 | Bộ lọc theo lớp ở Quản lý tài khoản (ngoài kế hoạch) | [PR169] |
| `d6595bf` | 17/12 | Minh chứng sửa lỗi 33 (ngoài kế hoạch) | [PR169] |
| `156d73b` | 17/12 | Ô tìm theo từ khóa ở trang Xếp lịch học và Lịch thi (ngoài kế hoạch) | [PR171] |
| `7c7c39d` | 17/12 | Kịch bản, phiếu ghi nhận, KPI, biên bản thử nghiệm (việc 10) | [PR175] |
| `6605f09` | 17/12 | Minh chứng khảo sát sau buổi thử (việc 10) | [PR175] |
| `e2f7397` | 17/12 | Biên bản: phiên bản web và dữ liệu nhiệm vụ (việc 10) | [PR175] |
| `019b7fc` | 17/12 | Đối chiếu minh chứng với bảng tính gốc (việc 10) | [PR175] |
| `b308204` | 18/12 | Số đo Lighthouse trang thật sau khi sửa LCP (việc 4) | [PR177] |
| `7397312` | 18/12 | Chốt biên bản thử nghiệm: 2 đợt, 15 tài khoản riêng, giới hạn phạm vi (việc 10) | [PR179] |
| `937be7a` | 18/12 | Xác nhận project Firebase đã bị xóa hẳn (việc 15) | [PR180] |
| `d4e5bce` | 18/12 | Chốt bảng phân công module, ghi chép trao đổi chéo (việc 12) | [PR181] |

Commit gộp PR do Nguyễn Thanh Tùng bấm Merge: `1f598ec` ([PR154]), `cec647c` ([PR155]), `84b5819` ([PR161]), `8319650` ([PR162]), `f39496a` ([PR163]), `c7167cf` ([PR167]), `512b104` ([PR174]), `102c373` ([PR176]), `dc77277` ([PR182]).

### Trần Đức Tùng

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `389efc5` | 14/12 | Máy chủ kiểm tra tỉ lệ quy chế điểm khi ghi `gradingPolicies` (việc 2) | [PR152] |
| `ae3c6f3` | 14/12 | Biên bản sửa lỗi 23, cập nhật [D3] mục 8 (việc 2) | [PR152] |
| `4b6c6ad` | 14/12 | Ca Playwright luồng giáo viên (việc 3) | [PR154] |
| `5c08206` | 14/12 | Điền số PR154 vào biên bản e2e và [D3] mục 13 (việc 3) | [PR154] |
| `e34fc07` | 14/12 | Gộp `master` vào nhánh việc 3 | [PR154] |
| `303cc82` | 15/12 | Cập nhật [D3] mục 17, [Bảng 2] mục 2, 11 (việc 13) | [PR163] |
| `3b97626` | 16/12 | Kết quả thử lại trên web thật [PR144], [PR148], cập nhật [Bảng 2] mục 4 (việc 9) | [PR165] |
| `0b240fe` | 16/12 | Bổ sung 6 sơ đồ thiết kế (ngoài kế hoạch) | [PR170] |
| `9955eae` | 17/12 | Trang Lịch theo tháng: khung ngày cuộn được, có ô tìm và thu gọn (ngoài kế hoạch) | [PR172] |
| `11ef4df` | 17/12 | Biên bản sửa lỗi 35 (ngoài kế hoạch) | [PR172] |
| `4d163e3` | 17/12 | Trang Tin tức và Thông báo thêm ô tìm kiếm (ngoài kế hoạch) | [PR173] |
| `7879969` | 17/12 | Biên bản sửa lỗi 36 (ngoài kế hoạch) | [PR173] |
| `796dd24` | 18/12 | Đề cương chung báo cáo tổng kết (việc 14) | [PR176] |
| `966bf1b` | 18/12 | Chỉnh đề cương theo hồ sơ đã duyệt (việc 14) | [PR176] |
| `3013fd5` | 18/12 | Gộp `master` vào nhánh việc 14 | [PR176] |
| `efa7112` | 18/12 | Sửa Phụ lục J trong đề cương (việc 14) | [PR176] |
| `f4fea7c` | 18/12 | Điều chỉnh người làm, nguồn và tình trạng trong đề cương (việc 14) | [PR176] |

Commit gộp PR do Trần Đức Tùng bấm Merge: `41573d8` ([PR153]), `60a0496` ([PR156]), `906b5a5` ([PR157]), `e888799` ([PR158]), `5a70f78` ([PR159]), `dd7986d` ([PR166]), `09b10fc` ([PR168]), `bc4f71e` ([PR171]), `ee24d8f` ([PR175]), `476a794` ([PR177]), `b261d92` ([PR178]), `f68747a` ([PR179]), `3ff1cdd` ([PR181]).

### Trương Thanh Vui

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `72dae55` | 14/12 | Giảm RSS của API, đo tải, cập nhật báo cáo sức khỏe máy chủ (việc 5) | [PR155] |
| `90f2c4e` | 14/12 | Cập nhật báo cáo sức khỏe máy chủ (việc 5) | [PR155] |
| `cc25d65` | 14/12 | Ẩn học phần chưa đến kỳ ở bảng điểm và ô chọn môn (việc 8) | [PR156] |
| `ed23a7d` | 14/12 | Bảng điểm sinh viên xem điểm thành phần và tỉ lệ (việc 6) | [PR157] |
| `ff7ce79` | 14/12 | Gộp `master` vào nhánh việc 6 | [PR157] |
| `092023b` | 14/12 | Khóa luận gắn tài khoản, tệp minh chứng trên máy chủ có kiểm tra quyền (việc 7) | [PR158] |
| `c2c194c` | 14/12 | Gộp `master` vào nhánh việc 7 | [PR158] |
| `3a53be1` | 15/12 | Khóa luận theo nhóm 1–3 sinh viên (việc 7) | [PR159] |
| `d77300a` | 15/12 | Bảng điểm hiện điểm thành phần thành cột trên màn hình rộng (việc 6) | [PR160] |
| `7090e3e` | 15/12 | Ca e2e đọc điểm tổng kết ở cột cuối của dòng học phần | [PR160] |
| `fca65b6` | 15/12 | Gộp `master` vào nhánh bố cục bảng điểm | [PR160] |
| `a81ee8d` | 15/12 | Khóa luận đã xong vào thư viện tham khảo (việc 7) | [PR161] |
| `21cfbe5` | 15/12 | Gộp `master` vào nhánh thư viện khóa luận | [PR161] |
| `2318eb6` | 15/12 | Bộ nạp bảng điểm mẫu cho sinh viên khóa trước làm lại (việc 7) | [PR162] |
| `a07fda5` | 16/12 | Ghi nhận hai lần khởi động lại máy chủ, mục 8.4k (việc 5) | [PR166] |
| `6e06821` | 16/12 | Chuông thông báo có tin nhắn Liên hệ, số đếm khớp danh sách (ngoài kế hoạch) | [PR167] |
| `7607e47` | 16/12 | Thông báo đẩy tin nhắn Liên hệ (ngoài kế hoạch) | [PR168] |
| `ad572f8` | 17/12 | Bộ sắp xếp danh sách lớn, xuất CSV theo thứ tự đang sắp (ngoài kế hoạch) | [PR174] |
| `179619e` | 17/12 | Biên bản sửa lỗi 37 (ngoài kế hoạch) | [PR174] |
| `67dcd3f` | 18/12 | Cập nhật biên bản 26 và phân quyền khóa luận theo mã đã cài (việc 7) | [PR178] |
| `ff74a49` | 18/12 | Số đo RSS trên máy chủ thật sau khi cài bản sửa, [báo cáo 01] mục 8.4l (việc 5) | [PR182] |

Commit gộp PR do Trương Thanh Vui bấm Merge: `d2c2464` ([PR152]), `24c8905` ([PR160]), `61f9c30` ([PR164]), `25e7cea` ([PR165]), `a4ada9c` ([PR169]), `ed0e3f6` ([PR170]), `c733581` ([PR172]), `5215006` ([PR173]), `ae5f26d` ([PR180]).

---

## Phụ lục B. Kiểm tra, phê duyệt và gộp PR trong tuần 11

| PR | Người mở | Review | Người gộp | Ngày gộp |
|---|---|---|---|---|
| [PR152] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: kiểm thử và sửa lỗi quy chế điểm, có văn bản chứng minh; lưu ý thứ tự số tài liệu do sửa sau [PR153] | Trương Thanh Vui | 14/12 |
| [PR153] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: máy chủ kiểm tra cấu trúc, kiểu dữ liệu sau bước kiểm tra quyền, bỏ qua mục cũ không đổi nên không ảnh hưởng dữ liệu đang có; kiểm thử máy chủ đạt trên bản gộp với `master` | Trần Đức Tùng | 14/12 |
| [PR154] | Trần Đức Tùng | Nguyễn Thanh Tùng phê duyệt | Nguyễn Thanh Tùng | 14/12 |
| [PR155] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: trả bộ nhớ định kỳ và cấu hình bộ cấp phát để giảm RSS, nén JSON ở nginx, script tải chỉ đọc; không đổi logic nghiệp vụ; cần cập nhật máy chủ sau khi gộp mới có hiệu lực | Nguyễn Thanh Tùng | 14/12 |
| [PR156] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: `test:logic` 282/282 đạt; ẩn học phần chưa đến kỳ chỉ lọc phần hiển thị, dữ liệu điểm giữ nguyên | Trần Đức Tùng | 14/12 |
| [PR157] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: `test:logic` 286/286 đạt; điểm thành phần dùng chung cách tính với điểm tổng kết nên số liệu khớp | Trần Đức Tùng | 14/12 |
| [PR158] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: `test_theses` 36/36 cùng `test_notices`, `test_graduation`, `test:logic` đạt; quyền tải lên, tải về tệp minh chứng kiểm tra đúng ở máy chủ | Trần Đức Tùng | 14/12 |
| [PR159] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: máy chủ kiểm tra đúng nhóm 1–3 sinh viên và quyền tải tệp theo thành viên, khóa luận cũ vẫn đọc được | Trần Đức Tùng | 15/12 |
| [PR160] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: chỉ đổi bố cục Bảng điểm, cách tính và dữ liệu không đổi; học phần chưa có điểm, học phần hướng dẫn, môn có thực hành hiển thị đúng | Trương Thanh Vui | 15/12 |
| [PR161] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: lọc khóa luận ở máy chủ, sinh viên không liên quan chỉ thấy bản tham khảo đã xong; kiểm thử máy chủ có các ca chính | Nguyễn Thanh Tùng | 15/12 |
| [PR162] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: script nạp điểm mẫu chỉ đụng tài khoản, học phần có nhãn mẫu, có chạy thử, sao lưu CSDL và kiểm thử nạp, gỡ, không trùng | Nguyễn Thanh Tùng | 15/12 |
| [PR163] | Trần Đức Tùng | Nguyễn Thanh Tùng phê duyệt: chỉ cập nhật tài liệu theo ý kiến GVHD tuần 10, không đổi mã | Nguyễn Thanh Tùng | 15/12 |
| [PR164] | Nguyễn Thanh Tùng | Trương Thanh Vui phê duyệt: có ảnh minh chứng; yêu cầu hoàn thiện phần còn thiếu sau khi gộp và cập nhật máy chủ | Trương Thanh Vui | 16/12 |
| [PR165] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: có ảnh minh chứng và tài liệu ghi nhận, không sửa mã | Trương Thanh Vui | 16/12 |
| [PR166] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: chỉ bổ sung tài liệu ghi nhận hai lần khởi động lại, phân loại rõ có kế hoạch và ngoài kế hoạch | Trần Đức Tùng | 16/12 |
| [PR167] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: tin nhắn Liên hệ vào chuông, số đếm khớp danh sách, bấm mở đúng cuộc trò chuyện; có kiểm thử logic | Nguyễn Thanh Tùng | 16/12 |
| [PR168] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: chạy kiểm thử trên bản gộp với `master`; phần chọn người nhận và đăng ký theo phiên đều ổn | Trần Đức Tùng | 16/12 |
| [PR169] | Nguyễn Thanh Tùng | Trương Thanh Vui phê duyệt: bộ lọc theo lớp cho trang quản lý tài khoản | Trương Thanh Vui | 17/12 |
| [PR170] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: sơ đồ do thành viên vẽ, không đổi mã; nhóm chưa đủ thời gian kiểm tra độ chính xác từng sơ đồ, ghi vào mục khuyết điểm | Trương Thanh Vui | 17/12 |
| [PR171] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: ô tìm hoạt động ở cả hai tab, không ảnh hưởng dữ liệu hay phân quyền | Trần Đức Tùng | 17/12 |
| [PR172] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: sửa lỗi phát hiện trong quá trình thử nghiệm | Trương Thanh Vui | 17/12 |
| [PR173] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: thêm ô tìm kiếm cho trang Tin tức và Thông báo | Trương Thanh Vui | 17/12 |
| [PR174] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: sắp xếp dùng chung, xuất CSV theo thứ tự đang xem, mặc định giữ như cũ; CSV Hồ sơ sinh viên chỉ Admin, phòng ban; có kiểm thử logic | Nguyễn Thanh Tùng | 17/12 |
| [PR175] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: tính lại số liệu từ từng phiếu, trạng thái N1–N9, điểm SUS và các mức đánh giá khớp biên bản, không lộ thông tin người tham gia | Trần Đức Tùng | 18/12 |
| [PR176] | Trần Đức Tùng | Nguyễn Thanh Tùng phê duyệt: chỉ thêm đề cương báo cáo tổng kết (nguồn, phần thiếu, người viết), không đổi mã | Nguyễn Thanh Tùng | 18/12 |
| [PR177] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: tính lại trung vị từng lượt đo; kết luận ghi rõ LCP di động 2,96 s chưa đạt mốc 2,9 s | Trần Đức Tùng | 18/12 |
| [PR178] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: phần phân quyền khóa luận khớp `thesis_view`, `thesis_file_readable` trên máy chủ | Trần Đức Tùng | 18/12 |
| [PR179] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: số liệu 2 đợt (hình thức, thiết bị, giờ gửi) khớp từng phiếu KS01–KS15 | Trần Đức Tùng | 18/12 |
| [PR180] | Nguyễn Thanh Tùng | Trương Thanh Vui phê duyệt: có minh chứng Firebase đã bị xóa | Trương Thanh Vui | 18/12 |
| [PR181] | Nguyễn Thanh Tùng | Trần Đức Tùng phê duyệt: bảng 12.1, 12.4 khớp mã nguồn và người làm các PR #152–#175 | Trần Đức Tùng | 18/12 |
| [PR182] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: chỉ cập nhật tài liệu số đo RSS sau khi cài bản sửa (mục 8.4l), thường 40–55 MB, không thấy rò rỉ, còn theo dõi; không đổi mã | Nguyễn Thanh Tùng | 19/12 |

---

## Phụ lục C. Link GitHub

- [PR144] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/144
- [PR148] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/148
- [PR150] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/150
- [PR152] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/152
- [PR153] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/153
- [PR154] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/154
- [PR155] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/155
- [PR156] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/156
- [PR157] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/157
- [PR158] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/158
- [PR159] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/159
- [PR160] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/160
- [PR161] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/161
- [PR162] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/162
- [PR163] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/163
- [PR164] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/164
- [PR165] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/165
- [PR166] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/166
- [PR167] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/167
- [PR168] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/168
- [PR169] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/169
- [PR170] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/170
- [PR171] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/171
- [PR172] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/172
- [PR173] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/173
- [PR174] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/174
- [PR175] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/175
- [PR176] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/176
- [PR177] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/177
- [PR178] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/178
- [PR179] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/179
- [PR180] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/180
- [PR181] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/181
- [PR182] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/182
- [Báo cáo tuần 11] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tuan/tuan-11.md
- [Bảng 2] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/01-nhan-xet-gvhd-gvpb.md
- [D3] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/03-giu-bo-sua-them.md
- [Nhật ký AI tuần 11] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/ai-log/tuan-11.md
- [báo cáo 01] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/01-bao-cao-suc-khoe-may-chu.md
- [D08] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/thiet-ke/08-kien-truc-tong-quan-va-phan-cong-module.md

[PR144]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/144
[PR148]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/148
[PR150]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/150
[PR152]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/152
[PR153]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/153
[PR154]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/154
[PR155]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/155
[PR156]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/156
[PR157]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/157
[PR158]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/158
[PR159]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/159
[PR160]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/160
[PR161]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/161
[PR162]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/162
[PR163]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/163
[PR164]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/164
[PR165]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/165
[PR166]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/166
[PR167]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/167
[PR168]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/168
[PR169]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/169
[PR170]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/170
[PR171]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/171
[PR172]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/172
[PR173]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/173
[PR174]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/174
[PR175]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/175
[PR176]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/176
[PR177]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/177
[PR178]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/178
[PR179]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/179
[PR180]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/180
[PR181]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/181
[PR182]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/182
[Báo cáo tuần 11]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tuan/tuan-11.md
[Bảng 2]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/01-nhan-xet-gvhd-gvpb.md
[D3]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/phan-tich/03-giu-bo-sua-them.md
[Nhật ký AI tuần 11]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/ai-log/tuan-11.md
[báo cáo 01]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/01-bao-cao-suc-khoe-may-chu.md
[D08]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/thiet-ke/08-kien-truc-tong-quan-va-phan-cong-module.md
