# Nhật ký sử dụng AI – Tuần 13 (27/12/2026 – 02/01/2027)

- **Công cụ:** Claude Code (Anthropic).
- **Người sử dụng:** Nguyễn Thanh Tùng, Trần Đức Tùng, Trương Thanh Vui.
- **Model:** ghi theo dòng `Co-Authored-By` của commit, biên bản sửa lỗi hoặc phiên làm việc.
  - `claude-opus-5-6`: Trương Thanh Vui, Nguyễn Thanh Tùng.
  - `claude-sonnet-5-6`: Trương Thanh Vui (30/12).
  - `claude-opus-5-5`: Trần Đức Tùng.
- **Cột "Prompt chính":** lời nhắn nguyên văn, rút gọn bằng `...`. Giờ Việt Nam.

## 1. Các việc có dùng AI

Số việc theo Phần 6 báo cáo tuần 12 (`docs/bao-cao-tuan/tuan-12.md`).

| Việc | Người dùng | Prompt chính (nguyên văn) | AI tạo ra | Sinh viên kiểm tra / tự làm | Minh chứng |
|---|---|---|---|---|---|
| Việc 1: xuất CSV có MSSV, Excel giữ số 0 đầu (L46, L47) | Trần Đức Tùng | "Hướng đẫn làm Việc 1 tuần 13" (29/12 17:43); "Tiế tục hướng L47" (18:01); "Hướng dẫn viết biên bản về L46 và L47" (18:04); "hướng dẫn tôi kiểm thử" (18:11); "Kiểm tra lại các file đã làm việc 1 theo kế hoạch tuần 13 đã làm đủ đạt yêu cầu chưa" (18:30); "Kiểm tra các file việc 1 tuần 13 đã ổn chưa nếu ổn hãy push lên dùm tôi" (18:49) | Sửa mã, ca kiểm thử máy chủ và logic, biên bản 46, ảnh minh chứng | Mở tệp CSV bằng Excel, chụp 3 ảnh (MSSV đã có, số điện thoại giữ số 0 đầu), chọn ảnh đưa vào biên bản; tự mở PR. Trương Thanh Vui duyệt và gộp (29/12) | `b397a2a`, `09040f3`; [PR #204](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/204) |
| Việc 2: chuông, ô chọn môn, Quy chế điểm, Hồ sơ (L36, L38, L40, L48) | Trần Đức Tùng | "Hướng dẫn làm việc 2 kế hoạch tuần 13" (29/12 19:01); "kiểm tra những cái đã làm việc 2 tuần 13 đã đạt các yêu cầu chưa" (20:09); "tiếp tục hướng dẫn làm việc 2" (20:15); "tiếp tục hướng dẫn L40" (20:34); "Hướng dẫn soạn biên bản 47" (20:56); "Kiểm lại các file việc 2 tuần 13 đã ổn chưa nếu ổn hãy push lên dùm tôi" (21:05) | Sửa mã, kiểm thử, biên bản 47, ảnh minh chứng | Tự đưa mã và ca kiểm thử vào các tệp theo hướng dẫn, chạy test:logic và ESLint sau từng lỗi; sửa lại các chỗ được chỉ ra; tự mở PR. Trương Thanh Vui duyệt và gộp (30/12) | `f7a9d77`; [PR #205](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/205) |
| Việc 3: số sinh viên ở Bảng điểm, số môn của Quản trị (L37, L39) | Trần Đức Tùng | "hướng dẫn việc 3 tuần 13" (29/12 21:08); "Hướng dẫn viết biên bản 48" (30/12 08:05); "Hãy kiểm tra các file việc 3 tuần 13 đã ổn chưa nếu ổn thì push lên dùm tôi" (08:22) | Sửa cách đếm, 2 ca kiểm thử, biên bản 48; L39 không tái hiện được | Tự đưa mã và ca kiểm thử vào hai tệp, chạy test:logic, ESLint, build; tự mở PR. Trương Thanh Vui duyệt và gộp (30/12) | `c580d19`; [PR #206](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/206) |
| Việc 4: đo độ phủ tái hiện được, đưa `test_webpush.py` vào CI (nhận lại từ Trần Đức Tùng) | Trương Thanh Vui | "Hạn mục này là Đức Tùng làm nhưng đã chuyển sang Thanh Vui ... thực hiện lại độ phủ . Và thực hiện việc 4 trong báo cáo tuần . Đồng thời phải đáp ứng yêu cầu có thể tái hiện được ..." (29/12 09:50) | `.coveragerc`, `tests/server/do_phu.py`, job `do-phu`, biên bản 43 | Đăng nhập máy chủ và trang đề tài; tự mở PR. Nguyễn Thanh Tùng duyệt và gộp (29/12) | `6234aee`, `06fa0ad`, `214641c`; [PR #202](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/202) |
| Việc 5: thử biên bản 33, 34 trên điện thoại Android thật | Nguyễn Thanh Tùng | "Thực hiện, hướng dẫn việc 5 tuần 13: ..." (29/12 08:32, kèm ảnh); "tôi không thấy ô "Mọi lớp" ở đâu cả" (08:38, kèm ảnh); "... hãy kiểm tra lại. ... đạt hết" (09:15); "hãy sửa lại cập nhật PR: Chỉ cập nhật minh chứng, không sửa lỗi hãy bất cứ thứ gì" (09:20); "hãy cập nhật lại những hình tôi mới chụp" (09:32); "đã hoàn thành việc 5 chưa?" (09:40) | Phiếu thử 16 bước; xác nhận web thật chạy đúng bản `master` `4830497`; đối chiếu ảnh với từng bước; kiểm nội dung 4 tệp CSV và mở bằng Excel; che họ tên, tên đăng nhập trong ảnh tệp "Chưa có lớp"; cập nhật biên bản 33, 34 và `kiem-thu-web-that-viec4-tuan-12.md` kèm 20 ảnh; commit và push | Tự thao tác 16 bước trên Samsung Galaxy A55, báo đạt cả 16 (bước 33-5 không có ảnh); chụp 19 ảnh, chụp lại 11 ảnh ở giao diện sáng; tải 4 tệp CSV; giới hạn PR chỉ gồm minh chứng; cho commit trước, cho push sau; tự mở PR. Trương Thanh Vui duyệt và gộp (29/12) | `6118d9c`; [PR #201](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/201) |
| Việc 6: kết luận theo dõi bộ nhớ API; cài `235850b` lên máy chủ | Trương Thanh Vui | "Các PR đến thời điểm hiện tại đã gộp . Cập nhật vào máy chủ giúp tôi ..." (30/12 09:14); "Làm luôn mục 6" (09:25); "Hãy chốt vào hôm nay ghi nhận team bận vào ngày cuối năm và đầu năm mới" (09:26) | Chạy script cài, đối chiếu mã băm; đọc số đo bộ nhớ, viết mục 8.4p; cập nhật biên bản 45–48 thành "đã cài" | Tự nhập mật khẩu `sudo`; quyết định chốt số liệu ngày 30/12, không sửa thêm mã. Trần Đức Tùng duyệt và gộp (30/12) | `bfa9af6`; [PR #207](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/207) |
| Ngoài kế hoạch: tăng độ phủ kiểm thử tự động API và giao diện | Trương Thanh Vui | "đã gộp PR 202, kiểm tra lại đồng thời đưa ra hướng cải tiến tăng độ phủ ..." (29/12 10:42); "... chỉ làm tự động và không yêu cầu thực hiện lại trên điện thoại ..." (10:51) | Ca kiểm thử API và Playwright, script đo độ phủ giao diện, biên bản 44 | Yêu cầu chỉ kiểm thử tự động; gộp vào một PR, tự mở PR. Trần Đức Tùng duyệt và gộp (30/12) | `5bc03c5`, `0644f1e`, `4784cfa`; [PR #207](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/207) |
| Ngoài kế hoạch: không ghi đè dữ liệu khi vừa tải trang; nút "Đăng tin" | Trương Thanh Vui | "commit và đẩy nhánh lên để mở PR" (29/12 11:55) | Sửa mã, kiểm thử đầu cuối, biên bản 45 (lỗi phát hiện khi viết kiểm thử độ phủ) | Tự mở PR. Nguyễn Thanh Tùng duyệt và gộp (29/12) | `69c0762`; [PR #203](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/203) |

## 2. Commit có AI tham gia

| Người dùng | Model | Commit | PR | Người duyệt và gộp |
|---|---|---|---|---|
| Nguyễn Thanh Tùng | Opus 5.6 | `6118d9c` | #201 | Trương Thanh Vui (29/12) |
| Trương Thanh Vui | Opus 5.6 | `6234aee`, `06fa0ad`, `214641c` | #202 | Nguyễn Thanh Tùng (29/12) |
| Trương Thanh Vui | Opus 5.6 | `69c0762` | #203 | Nguyễn Thanh Tùng (29/12) |
| Trương Thanh Vui | Sonnet 5.6 | `bfa9af6`, `5bc03c5`, `0644f1e`, `4784cfa` | #207 | Trần Đức Tùng (30/12) |
| Trần Đức Tùng | Opus 5.5 (theo biên bản 46) | `b397a2a` | #204 | Trương Thanh Vui (29/12) |
| Trần Đức Tùng | Opus 5.5 (theo biên bản 47) | `f7a9d77` | #205 | Trương Thanh Vui (30/12) |
| Trần Đức Tùng | Opus 5.5 (theo biên bản 48) | `c580d19` | #206 | Trương Thanh Vui (30/12) |

Tổng cộng 12 commit: Nguyễn Thanh Tùng 1, Trương Thanh Vui 8 (có 2 commit gộp nhánh), Trần Đức Tùng 3. Có 9 commit đủ nhãn, 3 commit lệch nhãn.

**Lệch quy ước:**

- `b397a2a`, `f7a9d77`, `c580d19` (Trần Đức Tùng) không có `[AI]` ở đầu tiêu đề và không có dòng `Co-Authored-By`, trong khi biên bản 46–48 khai có dùng AI (tiêu đề PR có `[AI]`).
- `09040f3` (Trần Đức Tùng, PR #204) chỉ đổi tên 4 ảnh và sửa đường dẫn ảnh trong biên bản 46, cũng không có nhãn. Không có biên bản hay prompt nào ghi AI tham gia riêng commit này nên không tính vào bảng trên.
- Mô tả PR #201 (Nguyễn Thanh Tùng) và PR #204 (Trần Đức Tùng) có tóm tắt, các mục của mẫu PR để trống.

Mã nguồn của phần "tăng độ phủ" do phiên `claude-opus-5-6` soạn ngày 29/12; việc commit, gộp `master` và đẩy nhánh làm ở phiên `claude-sonnet-5-6` ngày 30/12, nên dòng `Co-Authored-By` ghi Sonnet 5.6.

## 3. Sai sót của AI phát hiện trong tuần

### Nguyễn Thanh Tùng
- **Việc 5, làm vượt phạm vi (29/12).** AI ghi thêm phần phân tích nguyên nhân lỗi giao diện tối, sửa hai chỗ trong phần ghi ngày 22/12 và đề xuất một phiên sửa lỗi. Thanh Tùng yêu cầu chỉ cập nhật minh chứng; AI đã bỏ các phần này trước khi commit, chỉ giữ một câu ghi nhận chữ khó đọc ở giao diện tối.

### Trương Thanh Vui

- **Việc 4:** bản đầu của `do_phu.py` không gộp được số liệu của `test_submit.sh` trên Linux; phát hiện qua CI, sửa bằng `06fa0ad`.

### Trần Đức Tùng

- **Việc 1, mô tả lỗi L47 chưa đúng (29/12).** Bản nháp biên bản ghi số điện thoại hiện thành `9.01E+08`. Excel chỉ hiện như vậy khi cột hẹp; cột đủ rộng thì hiện `901234567`. Biên bản 46 đã ghi lại là mất số 0 đầu.
- **Việc 2, hướng dẫn L48 thiếu một bước (29/12).** AI nói thêm `inProgressCount` thì kiểm thử vẫn đạt hết, nhưng chạy `test:logic` hỏng 1 ca, vì ca cũ so sánh toàn bộ giá trị trả về. Đã thêm giá trị mới vào ca đó.

## 4. Đối chiếu với GitHub (30/12/2026)

- 7 PR của tuần (#201–#207) đều đã gộp vào `master`, CI đạt.
- Việc 6: theo mô tả PR #207, điều kiện 3 về bộ nhớ API kết luận là **đạt một phần** (2.159 lần đo đến 30/12).
- Bản cài `235850b` đã lên máy chủ ngày 30/12; biên bản 45–48 ghi chưa thử tay lại trên web thật sau khi cài.

## Phụ lục: các phiên làm nguồn

| Người dùng | Phiên | Mã | Model | Thời gian |
|---|---|---|---|---|
| Nguyễn Thanh Tùng | Cập nhật repo; việc 5 | `f238c80a` | Opus 5.6 | 29/12 |
| Nguyễn Thanh Tùng | Soạn và tổng hợp AI-log tuần 13 | `cb014a6d` | Opus 5.6 | 30/12 |
| Trương Thanh Vui | Việc 4, tăng độ phủ | `67894138` | Opus 5.6 | 29/12 |
| Trương Thanh Vui | Không ghi đè dữ liệu | `14113755` | Opus 5.6 | 29/12 |
| Trương Thanh Vui | Cài máy chủ, việc 6, đẩy PR #207 | `05acc5f3` | Sonnet 5.6 | 30/12 |
| Trần Đức Tùng | Việc 1, việc 2 | `7a688e2e` | Opus 5.5 | 29/12 |
| Trần Đức Tùng | Việc 3 | `7a688e2e` | Opus 5.5 | 29/12 – 30/12 |
