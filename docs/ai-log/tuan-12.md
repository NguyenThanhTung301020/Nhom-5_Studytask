# Nhật ký sử dụng AI – Tuần 12 (20/12 – 26/12/2026)

- **Công cụ:** Claude Code (Anthropic).
- **Model:**
  - Claude Opus 5.6 (`claude-opus-5-6`): Nguyễn Thanh Tùng (việc 4, 9, 10, 19).
  - Claude Opus 5.5 (`claude-opus-5-5`): Trần Đức Tùng (việc 1, 2, 6, 7); Nguyễn Thanh Tùng (cập nhật repo ngày 22/12).
  - Claude Sonnet 5.5 (`claude-sonnet-5-5`): Trương Thanh Vui (20/12 – 21/12).
  - Claude Sonnet 5.6 (`claude-sonnet-5-6`): Trương Thanh Vui (22/12 – 24/12).
- **Người sử dụng:** Nguyễn Thanh Tùng, Trần Đức Tùng, Trương Thanh Vui.
- **Nhãn commit:** commit có AI tham gia ghi `[AI]` ở đầu tiêu đề và có dòng `Co-Authored-By`; các chỗ lệch nêu ở mục 3.
- **Cột "Prompt chính":** câu trong ngoặc kép là lời nhắn nguyên văn của sinh viên, không phải toàn bộ lời nhắn. Prompt dài được rút gọn bằng `...`. Giờ ghi theo giờ Việt Nam.
- **Phạm vi:** số liệu đến 24/12/2026. Phần của Trương Thanh Vui không gồm việc soạn, sửa báo cáo và nội dung nộp.

## 1. Việc trong kế hoạch tuần 12 có dùng AI

Số việc theo Phần 5 báo cáo tuần 11 (`docs/bao-cao-tuan/tuan-11.md`). Các dòng xếp theo số việc.

| Việc | Người dùng | Prompt chính (nguyên văn) | AI tạo ra | Sinh viên kiểm tra / tự làm | Minh chứng |
|---|---|---|---|---|---|
| Việc 1: thu hẹp quyền ghi điểm nhập tay của giáo viên theo môn, lớp học phần ([Bảng 2] mục 8, [D3] mục 5) | Trần Đức Tùng | "Hướng dẫn làm việc 1 tuần 12"; "Kiểm tra file đã sửa"; "Hướng dẫn viết file test_teacher_grades.py"; "Kiểm tra lại các file đã sữa"; "Kiểm tra lại toàn bộ file việc 1 tuần 12" (20/12) | Soạn hàm `foreign_grade_cells` và phần kiểm tra `grades` trong `teacher_shared_ok`; soạn `tests/server/test_teacher_grades.py` (16 ca), biên bản sửa lỗi 40, câu cập nhật cho [Bảng 2] mục 8, [D3] mục 5, biên bản 22; chỉ vị trí sửa; rà lại các tệp sau mỗi lần sửa; chạy kiểm thử: 16/16 ca đạt, trên mã cũ 7 ca không đạt | Tự đưa mã, kiểm thử, bước CI và phần tài liệu vào repo theo hướng dẫn; sửa lại các chỗ được chỉ ra (câu "Còn lại" cũ ở [Bảng 2] chưa xóa); tự mở PR. Trương Thanh Vui duyệt và gộp (21/12) | `e257289`; [PR #187](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/187), CI đạt |
| Việc 2: máy chủ kiểm tra phần chia điểm cho từng bài (2–10%) và đánh giá trực tuyến (≤ 50%) theo cột tính điểm của giáo viên ([D3] mục 8) | Trần Đức Tùng | "Hướng dẫn làm việc 2 tuần 12"; "Kiểm tra file đã sửa"; "Kiểm các file đã sửa"; "tiếp các bước hướng dẫn" (20/12) | Soạn các hàm kiểm tra (`column_rule_errors`, `check_grading_columns`, `auto_weights`, `subject_columns`…), `tests/server/test_policy_columns.py` (18 ca), biên bản sửa lỗi 41; so hàm tỉ lệ tự động với giao diện: khớp 186/186 trường hợp; rà mã đã đưa vào, chỉ ra lời gọi kiểm tra thụt lề sai và đường ghi append còn thiếu kiểm tra; chạy kiểm thử: 18/18 ca đạt, trên mã cũ 5 ca không đạt | Tự đưa mã vào `server/studytask_api.py`, sửa hai lỗi được chỉ ra; tự thêm kiểm thử, bước CI, biên bản 41; tự commit, push, mở PR. Trương Thanh Vui duyệt và gộp (21/12) | `d8fcb9d`; [PR #188](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/188), CI đạt |
| Việc 3: phiếu xét tốt nghiệp lấy họ tên, lớp, ngành theo hồ sơ; dọn tệp minh chứng không còn dùng | Trương Thanh Vui | "Làm việc 3" (20/12 08:15); "Commit và đẩy" (08:21) | Sửa mã, kiểm thử; commit và đẩy nhánh | Tự tạo PR. Nguyễn Thanh Tùng duyệt và gộp (20/12) | `96b0725`; [PR #184](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/184) |
| Việc 4: cập nhật biên bản sửa lỗi 05, 33, 34; thử biên bản 33 trên web thật | Nguyễn Thanh Tùng | "* Hãy thực hiện: Cập nhật minh chứng trên GitHub: biên bản sửa lỗi 05, 33, 34 còn ghi "chưa gộp", "chưa cài lên máy chủ" dù PR đã gộp ... * không tự ý tạo PR" (22/12 10:43, kèm ảnh); "tôi phải đăng nhập bằng tài khoản nào?"; "tôi đã đăng nhập" (10:46); "việc 4 còn công việc nào chưa thực hiện không?" (10:50); "commit và push, tôi sẽ tạo PR" (10:51) | Tra PR, ngày gộp, ngày cài: biên bản 05 (PR #73, cài 22/11), biên bản 33, 34 (PR #169, #171, cài 17/12); dựng lại `master` `d4bb694` để xác nhận web thật chạy đúng bản đó. Thao tác thử trên web thật, chỉ xem, không sửa dữ liệu: biên bản 33 đạt cả 4 bước (48 lớp và mục "Chưa có lớp", tổng 1.261 tài khoản; lớp CNTT22-06 có 23 tài khoản; nội dung CSV khớp); biên bản 34 đạt 3 bước với dữ liệu thật và khổ 375 px giả lập. Soạn `docs/kiem-thu/kiem-thu-web-that-viec4-tuan-12.md`, 7 ảnh; commit và push | Tự đăng nhập tài khoản Quản trị viên (AI không nhập mật khẩu); yêu cầu không tự tạo PR; tự mở PR. Trần Đức Tùng duyệt và gộp (22/12) | `1e32aaa`; [PR #194](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/194) |
| Việc 5: minh chứng gộp, cài đặt; thử trên web thật bằng 4 tài khoản | Trương Thanh Vui | "chờ PR trên gộp làm các việc khác" (20/12 08:29); "Tiếp tục công việc tiếp theo ( tôi có thể đăng nhập để bạn lấy minh chứng ) Tuy nhiên cần ghi rõ tôi phải đăng nhập tài khoản nào" (08:52); "Commit và đẩy" (09:00) | Cập nhật biên bản 04, 16, 18, 24, 25 và minh chứng; kiểm tra trên trình duyệt; commit và đẩy | Tự đăng nhập 4 tài khoản. Nguyễn Thanh Tùng duyệt và gộp (20/12) | `1320493`, `8eabc37`; [PR #185](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/185) |
| Việc 6: thử trên web thật và cập nhật biên bản sửa lỗi 20, 35, 36 | Trần Đức Tùng | "Hướng dẫn làm việc 6 tuần 12"; "kiểm tra còn bước chụp ảnh minh chứng nào nữa"; "kiểm tra còn những gì về việc 6"; "Tiếp hướng dẫn về các phần của việc 6"; "kiểm tra về những hình ảnh minh chứng đã chụp"; "Che tên dùm tôi"; "Kiểm tra các file của việc 6 tuần 12 đã ổn chưa nêu ổn hãy push lên dùm tôi" (21/12) | Soạn các bước thử theo vai trò và cỡ màn hình; đối chiếu ảnh với từng bước, chỉ ra ảnh còn thiếu hoặc chưa chứng minh được; soạn `docs/kiem-thu/kiem-thu-web-that-viec6-tuan-12.md` và phần cập nhật biên bản 20, 35, 36; che họ tên trên 4 ảnh; commit và push | Tự đăng nhập web thật bằng tài khoản Quản trị viên, Phòng Đào tạo, giáo viên, sinh viên, tự thao tác và chụp 35 ảnh; tự ghi phần biên bản 20; tự mở PR. Kết quả: các mục đạt, còn giới hạn chữ trên nút "Điểm BT", "Chuyên cần" xuống hai dòng ở 1440 px. Trương Thanh Vui duyệt và gộp (22/12) | `9a81ebe`; [PR #191](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/191) |
| Việc 7: [D3] mục 17, [Bảng 2] mục 11 ghi đúng tình trạng thông báo đẩy | Trần Đức Tùng | "Hướng dẫn làm việc 7 tuần 12"; "Kiểm tra về các file đã sửa"; "kiểm tra lại các file của việc 7 tuần 12 đã ổn chưa nếu ổn hãy push lên dùm tôi" (21/12) | Đối chiếu biên bản 32 và PR #168, soạn câu chữ cho hai mục: thông báo đẩy tin nhắn Liên hệ đã làm, nhắc deadline vẫn dời; rà lại, chỉ ra cụm từ về Firebase Cloud Messaging dễ hiểu nhầm; commit và push | Tự sửa hai tệp theo hướng dẫn; tự mở PR. Trương Thanh Vui duyệt và gộp (22/12) | `36e3caf`; [PR #192](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/192) |
| Việc 8: khóa luận demo đầu tiên đã gắn tài khoản | Trương Thanh Vui | "Tài khoản Trần Minh Khoa thuộc sinh viên đầu tiên do nhóm tự tạo và nó là tài khoản demo đầu tay của nhóm ( không phải tài khoản giả lập như các CSDL hiện tại ) 3 ..." (20/12 08:41); "tôi đã sửa nội dung thành thế này . xem giúp tôi" (08:48) | Ghi biên bản 26; commit và đẩy | Quyết định giữ tài khoản demo, giải thích mã đăng nhập, tự sửa nội dung. Nguyễn Thanh Tùng duyệt và gộp (20/12) | `f8ed817`; [PR #185](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/185) |
| Việc 12: quy ước mã nguồn, phân tích tĩnh, quét secret | Trương Thanh Vui | "Tiếp tục việc khác trong lúc chờ PR trên được gộp" (20/12 08:34); "Phân tích mã nguồn thiếu các kiểm tra chuyên sâu cũng như file thao tác" (21/12 14:20); "Cho phép tải" (14:21) | Quy ước mã nguồn, kết quả phân tích tĩnh và quét secret (đẩy lên GitHub); script `chay-phan-tich.ps1` và hướng dẫn thao tác chạy ESLint, Ruff, Bandit, Gitleaks (không đẩy git) | Yêu cầu bổ sung kiểm tra chuyên sâu; cho phép tải công cụ. Nguyễn Thanh Tùng duyệt và gộp PR (20/12) | `1320493`; [PR #185](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/185) |
| Việc 14: thao tác CI/CD, triển khai; cài máy chủ | Trương Thanh Vui | "Làm tiếp việc 14" (21/12 14:26); "Cài rồi cập nhật gói" (14:28); "cập nhật máy chủ với PR mới nhất giúp tôi" (24/12 08:53) | `thu_so_lieu.py` và hướng dẫn thao tác (không đẩy git); chạy script cài `fe5aab4` (21/12) và `c639256` (24/12), kiểm tra sau cài | Tự nhập mật khẩu `sudo` trên máy chủ | Nhật ký triển khai trên máy chủ |
| Việc 17: minh chứng cho kết quả nổi bật | Trương Thanh Vui | "Đây là các nhận xét của giáo viên về tuần 11 và có liên quan trực tiếp đến phần việc 12 14 và 17 . hãy thực hiện việc 17 ( ghi nhận là chưa có , hạn chế của nhóm và ..." (21/12 13:58) | Tài liệu `docs/bao-cao-tong-ket/01-minh-chung-ket-qua-noi-bat.md`; commit và đẩy | Cung cấp nhận xét, yêu cầu ghi là chưa có. Trần Đức Tùng duyệt và gộp (21/12) | `5d70b2b`; [PR #189](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/189) |

## 2. Việc ngoài kế hoạch hoặc hỗ trợ có dùng AI

| Việc | Người dùng | Prompt chính (nguyên văn) | AI tạo ra | Sinh viên kiểm tra / tự làm | Minh chứng |
|---|---|---|---|---|---|
| Hỗ trợ: cập nhật repo trên máy | Nguyễn Thanh Tùng | "hãy cập nhật github 'https://github.com/NguyenThanhTung301020/Nhom-5_Studytask' về đường dẫn này 'D:\Zalo Received Files\Đồ Án'" (22/12 10:32) | Đưa `master` trên máy chậm 106 commit về bản mới nhất; giữ nguyên các tệp chưa commit | – | Không có commit |
| Bảng điểm sinh viên: tỉ lệ và điểm tổng kết khớp Bảng điểm giáo viên | Trương Thanh Vui | "Đối chiếu với PR chờ gộp để tránh lỗi" (20/12 09:13) | Sửa mã, kiểm thử, đối chiếu với PR đang chờ gộp; commit và đẩy | Tự mở PR. Trần Đức Tùng duyệt và gộp (20/12) | `a3727d2`; [PR #186](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/186) |
| Thử trên web thật sau khi cài `fe5aab4` | Trương Thanh Vui | "Thử luôn" (21/12 14:29); "Ghi và đẩy" (14:32) | Kiểm tra chỉ đọc, ảnh minh chứng, biên bản 38, 39; commit và đẩy | Tự đăng nhập, tự mở PR. Trần Đức Tùng duyệt và gộp (21/12) | `a071a5c`; [PR #190](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/190) |
| Yêu cầu bổ sung tuần 12: RSS, sự cố điện, link demo | Trương Thanh Vui | "cập nhật thêm theo các nhận xét và yêu cầu này giúp tôi" (22/12 09:18); "Lưu ý ghi nhận việc máy chủ khởi động lại vào hôm qua ( khoản chưa đến 1s là do sự cố điện bên ngoài )" (09:42) | Bảng theo dõi yêu cầu, mục 8.4m và 8.4n báo cáo sức khỏe máy chủ, sửa link demo; commit và đẩy | Nêu nguyên nhân máy chủ khởi động lại. Trần Đức Tùng duyệt và gộp (22/12) | `0c746d0`, `7ce6924`; [PR #193](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/193) |
| Giảm LCP trên di động: tách mã từng trang (tiếp việc 4 tuần 11) | Trương Thanh Vui | "Tối ưu LCP" (22/12 09:44); "PR trước đó vẫn chưa mở . Gộp 2 PR làm 1 và push" (09:52) | `utils/lazyPage.js`, sửa `app.js`, 2 ca kiểm thử, biên bản 42; đo trên máy 2,37 → 1,57 s (giả lập Playwright, không phải Lighthouse) | Yêu cầu gộp 2 nhánh, tự mở PR. Trần Đức Tùng duyệt và gộp (22/12) | `132420f`, `bae7253`, `d3332a8`, `1c2c544`; [PR #193](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/193) |
| Kiểm tra sau cài `c639256`, đo LCP và RSS | Trương Thanh Vui | "Đã đăng nhập" (24/12 09:10); "Tôi cần bạn cập nhật hoàn thành trong hôm nay vì nhiều hạn mục không thể cập nhật theo từng sẽ không kịp tiến độ" (09:13) | Mở thử 19 trang quản trị, đo giả lập LCP web thật 1,78 s, đọc RSS đến 24/12, cập nhật 3 tài liệu; commit và đẩy | Tự đăng nhập tài khoản quản trị, tự mở PR. Nguyễn Thanh Tùng duyệt và gộp (24/12) | `f434875`; [PR #195](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/195) |

## 3. Commit có AI tham gia

### Nguyễn Thanh Tùng

| Model | Commit | PR | Việc | Người duyệt và gộp |
|---|---|---|---|---|
| Opus 5.6 | `1e32aaa` | #194 | Việc 4 | Trần Đức Tùng (22/12) |

### Trương Thanh Vui

| Model | Commit | PR | Việc | Người duyệt và gộp |
|---|---|---|---|---|
| Sonnet 5.5 | `96b0725` | #184 | Việc 3 | Nguyễn Thanh Tùng (20/12) |
| Sonnet 5.5 | `1320493`, `f8ed817`, `8eabc37` | #185 | Việc 5, 8, 12 | Nguyễn Thanh Tùng (20/12) |
| Sonnet 5.5 | `a3727d2` | #186 | Ngoài kế hoạch | Trần Đức Tùng (20/12) |
| Sonnet 5.5 | `5d70b2b` | #189 | Việc 17 | Trần Đức Tùng (21/12) |
| Sonnet 5.5 | `a071a5c` | #190 | Ngoài kế hoạch | Trần Đức Tùng (21/12) |
| Sonnet 5.6 | `0c746d0`, `7ce6924`, `132420f`, `bae7253`, `d3332a8`, `1c2c544` | #193 | Ngoài kế hoạch | Trần Đức Tùng (22/12) |
| Sonnet 5.6 | `f434875` | #195 | Ngoài kế hoạch | Nguyễn Thanh Tùng (24/12) |

### Trần Đức Tùng

| Model | Commit | PR | Việc | Người duyệt và gộp |
|---|---|---|---|---|
| Opus 5.5 | `e257289` (thiếu `Co-Authored-By`) | #187 | Việc 1 | Trương Thanh Vui (21/12) |
| Opus 5.5 | `d8fcb9d` | #188 | Việc 2 | Trương Thanh Vui (21/12) |
| Opus 5.5 | `9a81ebe` | #191 | Việc 6 | Trương Thanh Vui (22/12) |
| Opus 5.5 | `36e3caf` | #192 | Việc 7 | Trương Thanh Vui (22/12) |

### Commit lệch quy ước nhãn

| Commit / PR | Lệch | Ghi chú |
|---|---|---|
| `e257289` (Trần Đức Tùng, PR #187) | Có `[AI]` ở tiêu đề nhưng thiếu dòng `Co-Authored-By` | Đã gộp, không sửa lịch sử |
| `d8fcb9d`, `9a81ebe`, `36e3caf` (Trần Đức Tùng, PR #188, #191, #192) | Tiêu đề PR có `[AI]`; tiêu đề commit chưa có `[AI]`, thiếu `Co-Authored-By` | Đã gộp, không sửa lịch sử |
| Mô tả PR #194 (Nguyễn Thanh Tùng) | Có tóm tắt, các mục của mẫu PR để trống | Đã gộp, không sửa |
| `1c2c544` (Trương Thanh Vui, PR #193) | Commit gộp nhánh tài liệu vào nhánh LCP | Có nhãn, ghi để đối chiếu số commit |

## 4. Sai sót của AI phát hiện trong tuần

### Nguyễn Thanh Tùng

1. **Việc 4, báo "đã xong" quá sớm (22/12).** AI báo "Việc 4 đã xong" khi các thay đổi mới nằm trên máy, chưa commit và push. Thanh Tùng hỏi lại còn việc nào chưa làm; AI đối chiếu với kết quả cần đạt và xác nhận việc 4 chưa hoàn tất trên GitHub, sau đó commit và push `1e32aaa` khi được yêu cầu.
2. **Việc 4, ảnh chụp lần đầu khó đọc (22/12).** Ảnh chụp trang quản trị ở khổ 1440 px bị thu nhỏ nên khó đọc. AI tự phát hiện khi xem lại ảnh và chụp lại ở khổ 507 px.

### Trương Thanh Vui

1. **Số biên bản trùng (22/12).** AI đánh số biên bản LCP là 40 trong khi 40, 41 đã có; AI đổi thành 42 bằng commit `bae7253`.
2. **Mô tả sai script triển khai.** Bản nháp của AI ghi script chạy lint, kiểm thử và tự sao lưu trước khi cài; thực tế không. AI đọc lại script và sửa; bản nháp sai không đưa lên git.

### Trần Đức Tùng

1. **Việc 1, mã mẫu bản đầu sai (20/12).** Hàm `foreign_grade_cells` AI đưa lần đầu dùng khóa dạng cặp (sinh viên, môn), trong khi hàm so sánh dùng `json.dumps` không nhận khóa này, nên máy chủ sẽ báo lỗi 500. Bản đó còn bỏ sót trường hợp ghi đè cả tài liệu mà không kèm `grades`, khi đó điểm bị xóa sạch mà không bị chặn. Phát hiện khi rà lại vị trí sửa, trước khi đưa vào repo; bản sửa có ca kiểm thử cho trường hợp xóa sạch điểm.

## 5. Ghi chú đối chiếu với GitHub (24/12/2026)

Đã đối chiếu 12 PR của tuần 12 (#184–#195); tất cả đã gộp vào `master`. Các chỗ sửa hoặc bổ sung so với bản của từng người:

1. **PR #195 đã gộp.** Bản của Trương Thanh Vui ghi "chờ duyệt"; thực tế Nguyễn Thanh Tùng duyệt và gộp lúc 09:47 ngày 24/12.
2. **Số commit có AI tham gia trong tuần 12:** 19, gồm Nguyễn Thanh Tùng 1, Trần Đức Tùng 4, Trương Thanh Vui 14 (có 1 commit gộp nhánh). 15 commit đủ nhãn, 4 commit lệch nhãn (mục 3).
3. **[D3] mục 8.** Bản của Trần Đức Tùng ghi cả biên bản 23 và [D3] mục 8 còn ghi hai quy tắc "chưa đưa lên máy chủ". Trên `master`, câu này chỉ có ở biên bản 23 (mục Giới hạn); [D3] mục 8 thì chưa ghi phần đã làm ở tuần 12.

## Phụ lục: các phiên làm nguồn

| Người dùng | Phiên | Mã | Model | Thời gian |
|---|---|---|---|---|
| Nguyễn Thanh Tùng | Cập nhật repo; việc 4 | `a57239b8` | Opus 5.5, Opus 5.6 | 22/12 |
| Trương Thanh Vui | Phiên chính: việc 3, 5, 8, 12, 14, 17; LCP; cài máy chủ | `05acc5f3` | Sonnet 5.5, Sonnet 5.6 | 20/12 – 24/12 |
| Trương Thanh Vui | Tỉ lệ Bảng điểm sinh viên | `ffde8458` | Sonnet 5.5 | 20/12 |
| Trần Đức Tùng | Việc 1, việc 2 | `7a688e2e` | Opus 5.5 | 20/12 |
| Trần Đức Tùng | Việc 6 (phần đầu) | `512227dd` | Opus 5.5 | 21/12 |
| Trần Đức Tùng | Việc 6 (phần cuối), việc 7 | `57a62c25` | Opus 5.5 | 21/12 |

[Bảng 2]: ../phan-tich/01-nhan-xet-gvhd-gvpb.md
[D3]: ../phan-tich/03-giu-bo-sua-them.md
