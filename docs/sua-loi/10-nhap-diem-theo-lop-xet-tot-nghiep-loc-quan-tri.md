# 10 – Nhập điểm theo cả lớp, xét tốt nghiệp có chi tiết và can thiệp, tìm kiếm/lọc ở trang quản trị

Việc ngoài kế hoạch tuần 9 (02/12/2026). Ba việc độc lập, làm chung một nhánh `fix/tuan9-ngoai-ke-nhap-diem-tot-nghiep-admin`.

## 1. Quản lý lớp học: nhập điểm theo danh sách lớp

### Vấn đề
Tab "Bảng điểm & Chấm điểm" chỉ có chế độ chọn từng sinh viên rồi nhập từng đầu điểm của từng môn. Giáo viên nhập điểm theo danh sách lớp nên phải đổi sinh viên hàng chục lần cho một cột điểm.

### Cách sửa
- `components/GradeGrid.js` (mới) và `utils/gradeGrid.js` (mới, logic thuần có test): bảng cả lớp. Mỗi hàng một sinh viên của học phần đang chọn, mỗi cột một đầu điểm (trắc nghiệm, bài tập, chuyên cần, giữa kỳ, cuối kỳ, thực hành), cột cuối là điểm môn tính ngay (có dấu `*` khi mới tạm tính). Cột hiện ra theo quy chế của môn: giữa kỳ chỉ khi có tỉ trọng, thực hành chỉ khi bật, chuyên cần theo điểm / số buổi có mặt / số lần vắng và đi muộn, môn hướng dẫn chỉ một cột điểm tổng kết.
- Nhập liên tục: Tab sang ô phải (hết hàng xuống hàng sau, do trình duyệt xử lý), Enter xuống ô dưới cùng cột, Shift+Enter lên, mũi tên lên/xuống. Gõ xong rời ô thì mới kiểm tra, nên gõ `8.` hay `8,5` đều được (dấu phẩy được đổi thành dấu chấm).
- Dán từ Excel hoặc Google Sheets: dán một vùng nhiều ô vào ô đang chọn, vùng dán trải ra các ô kế tiếp. Ô không phải số, ngoài 0–10 (hoặc ngoài số buổi / số nguyên với cột đếm) bị bỏ qua và tô đỏ, có thông báo "đã dán N ô, M ô bị bỏ qua". Phần vượt ngoài bảng không dán. Ô trống = xóa điểm.
- Lưu hàng loạt: nút "Lưu điểm" cũ (`saveSharedKey('grades')`), một lần cho cả lớp.
- `components/GradeBook.js`: thêm nút chuyển "Nhập theo lớp" (mặc định) / "Từng sinh viên" (giữ nguyên chế độ cũ để xem chi tiết); chọn học phần theo tên kèm học kỳ.
- Giữ nguyên phân quyền và công thức: danh sách sinh viên vẫn qua `studentInScope`, mọi ô ghi bằng đúng `setGrade` cũ, điểm môn tính bằng `evaluateStudentSubject`. Admin và giáo viên dùng chung (Admin cũng có chế độ này trong tab Bảng điểm).
- Bảng chỉ cuộn ngang bên trong khung của nó (cột tên sinh viên và dòng tiêu đề dính khi cuộn), không làm cuộn ngang cả trang ở 375 px.

## 2. Xét tốt nghiệp: Đào tạo / Admin xem chi tiết và can thiệp

### Vấn đề
Phòng Đào tạo và Admin chỉ thấy một hộp thoại có số liệu sinh viên tự khai và ô duyệt. Không biết sinh viên còn thiếu môn nào so với chương trình khung, không xem được minh chứng riêng cho từng chuẩn đầu ra, không chỉnh được số liệu khi sinh viên thay đổi, không có lịch sử.

### Cách sửa
- `components/GraduationDetail.js` (mới) thay hộp thoại cũ, mở bằng nút "Chi tiết & duyệt":
  - **Thông tin và số liệu**: Đào tạo chỉnh được đợt xét, lớp, ngành, khoa, số TC tích lũy, GPA.
  - **Đối chiếu chương trình khung**: chọn chương trình (mặc định theo ngành), hiện tín chỉ đạt, tổng theo khung, còn thiếu bao nhiêu TC, danh sách môn bắt buộc còn thiếu, module tự chọn còn thiếu, và cảnh báo khi số TC sinh viên khai khác số tính từ bảng điểm. Dùng `checkCurriculum` qua `utils/graduationAudit.js` (logic thuần, có test).
  - **Công nhận / miễn môn**: môn không có điểm trong hệ thống (chuyển trường, miễn) được Đào tạo công nhận bằng nút bên cạnh môn thiếu, lấy tín chỉ từ chương trình khung; bỏ công nhận bằng dấu x. Lưu ở trường `waived` của phiếu.
  - **Chuẩn đầu ra và minh chứng**: từng chuẩn (ngoại ngữ, tin học, GDQP-AN, GDTC) có ô tích do Đào tạo chỉnh được (có nhãn "Đã chỉnh") và link minh chứng sinh viên nộp. Sinh viên có thêm ô link riêng cho từng chuẩn (trường mới `certEvidence`); link chung và kết quả tự kiểm tra vẫn hiển thị.
  - **Kết quả xét**: trạng thái và ý kiến (bắt buộc khi "Cần bổ sung" / "Không đủ điều kiện").
  - **Lịch sử thay đổi**: mỗi lần lưu ghi một mục `{at, by, changes[]}` vào `history` (ví dụ "Số TC tích lũy: 89 → 95"), tối đa 100 mục.
  - **Làm mới dữ liệu**: nạp lại phiếu và bảng điểm, bỏ chỉnh sửa chưa lưu. Khi lưu, nếu sinh viên đã nộp lại phiếu trong lúc đang xem (`submittedAt` đổi) thì không ghi đè bằng số liệu cũ mà tải bản mới và báo.
- Danh sách phiếu có ô tìm theo tên, MSSV, lớp, ngành, đợt.
- Điểm môn đạt khi ≥ 4,0 (`PASS_SCORE`), tính từ bảng điểm giáo viên nhập (`finalScoreFromGrades`).

### Phân quyền ở máy chủ (`can()` cho `graduationApps`)
Đã đúng từ trước và được kiểm lại bằng test: sinh viên chỉ đọc và nộp phiếu của mình, Đào tạo và Admin đọc và ghi tất cả. Bổ sung:
- `history` và `waived` vào nhóm trường chỉ Đào tạo/Admin được ghi (sinh viên tạo hoặc sửa phiếu có các trường này thì bị 403, cũng như `review`).
- `certEvidence` kiểm tra như `evidence`: chỉ khóa `english`, `it`, `gdqp`, `gdtc`, giá trị http(s) tối đa 500 ký tự (giao diện đưa vào `href`); với sinh viên mọi lần nộp, với Đào tạo chỉ khi giá trị đổi.
- `history` (tối đa 100 mục, đúng dạng) và `waived` (tối đa 200 mục, TC 0–50) được kiểm dạng khi Đào tạo/Admin ghi.
- Test mới trong `tests/server/test_graduation.py`: link sai ở `certEvidence`, sinh viên tự ghi `history` / `waived` / `review`, ghi sai dạng bị từ chối, sinh viên đọc phiếu người khác và liệt kê phiếu (chỉ thấy phiếu mình), Đào tạo đọc tất cả.

### Giới hạn
- Điểm trắc nghiệm của sinh viên nằm trong nhật ký hoạt động mà Đào tạo không đọc được, nên khi đối chiếu chỉ xét các cột đã có điểm trong bảng điểm giáo viên. Môn chưa đủ điểm (như học kỳ đang học, chưa có điểm cuối kỳ) chưa được tính; dùng "Công nhận / miễn" cho các trường hợp cần thiết.
- Chỉ tính các môn có trong bảng điểm của hệ thống; điểm của năm cũ đã được xóa theo "Dữ liệu cũ" sẽ không còn để tính.

## 3. Trang quản trị: tìm kiếm, lọc và xuất CSV
- `utils/adminFilter.js` (mới, có test): tìm không phân biệt hoa thường và dấu tiếng Việt, đủ mọi từ khóa; lọc người dùng theo vai trò (sinh viên, giáo viên, phòng ban, quản trị) và trạng thái (còn hạn, quá hạn, chưa phân môn); lọc học phần theo khoa, học kỳ; tạo CSV bằng `toCSV` (chống công thức Excel) có BOM để Excel đọc đúng tiếng Việt.
- **Quản lý tài khoản**: ô tìm (tên, tên đăng nhập, email, SĐT), lọc vai trò và trạng thái, đếm "N/tổng", "Xóa lọc", "Hiện thêm" (50 dòng mỗi lần) và "Xuất CSV (đã lọc)". CSV chỉ có họ tên, tên đăng nhập, vai trò, email, SĐT, số học phần, tên học phần, hạn, trạng thái; không có mật khẩu hay mã nhạy cảm.
- **Phân công môn học**: ô tìm thêm email, nút "Chưa phân môn", nút xuất CSV danh sách đã lọc (kèm học phần được phân).
- **Danh sách học phần** (tab mới): tìm theo mã và tên, lọc khoa và học kỳ, số giáo viên mỗi học phần, xuất CSV.
- Tab Bảng điểm đã có xuất CSV từ trước; tab Ma trận phân quyền chỉ có 5 dòng nên không thêm lọc.
- Trang chỉ Admin vào được; danh sách vẫn lấy từ `getAllUsers` như cũ.

## Kiểm thử
- `npm run test:logic`: 240 ca đạt (thêm các nhóm "bảng nhập điểm cả lớp", "đối chiếu chương trình khung khi xét tốt nghiệp", "lịch sử thay đổi phiếu xét tốt nghiệp", "tìm kiếm, lọc và xuất CSV trang quản trị").
- `npx eslint`: 0 lỗi (40 cảnh báo có sẵn từ trước). `npx vite build`: đạt.
- `tests/server/*.py`: đạt, kể cả `test_graduation.py` mở rộng.
- Chạy thử cục bộ với dữ liệu tạm (`seed_curriculum.py --staff --force-merge` + `seed_semester.py`, thư mục tạm):
  - gvllct01: bảng cả lớp 96 sinh viên; gõ `6,5` rồi Enter xuống ô dưới đúng; `abc` và `11` bị tô đỏ không ghi; dán 4 ô từ Excel (một ô sai) đúng; "Lưu điểm" ghi lên máy chủ (điểm 9.5 có trong `sharedData.grades`).
  - daotao01: mở phiếu, thấy đối chiếu chương trình khung 116 TC, công nhận môn, đổi trạng thái / ý kiến / TC, lưu thì `history` ghi đủ 4 thay đổi và `waived` có môn công nhận.
  - admin01: ba tab có ô tìm, nút xuất CSV; lọc `gvllct` còn 5/1.029 tài khoản.
  - Khổ 375 px: bảng điểm cả lớp, danh sách phiếu, hộp thoại chi tiết phiếu, ba tab quản trị đều không cuộn ngang cả trang (`scrollWidth` = `clientWidth` = 375).

## Chưa làm
- Chưa kiểm khi dán bằng phím Ctrl+V thật từ Excel (đã thử bằng sự kiện dán mô phỏng với dữ liệu tab / xuống dòng đúng định dạng Excel).
- ~~Chưa đồng bộ họ tên, lớp, ngành của phiếu với hồ sơ sinh viên~~ **Đã sửa (tuần 12, việc 3), chưa cài lên máy chủ:** máy chủ điền ba trường này theo hồ sơ khi đọc và ghi phiếu; phiếu đã duyệt hoặc từ chối giữ giá trị lúc xét. Xem [biên bản 38](38-phieu-xet-tot-nghiep-theo-ho-so-don-tep.md).
