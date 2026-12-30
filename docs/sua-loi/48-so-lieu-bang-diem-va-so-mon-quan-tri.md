# 48. Số liệu: GEN101 ghi 276 và 245 sinh viên ở hai tab; số môn của Quản trị viên đổi từ 180 thành 160

Người thực hiện: Trần Đức Tùng. Ngày: 30/12/2026. Công cụ AI: Claude Code (`claude-opus-5-5`). Nguồn: L37, L39 trong danh sách lỗi của việc 13 tuần 12; việc 3 tuần 13.

Nhánh `fix/tuan13-viec3-bang-diem-dem-sinh-vien`, cắt từ `origin/master` `6c42420` (sau PR #204).

## Vấn đề

1. **L37.** Trang Quản lý lớp học, môn Triết học Mác - Lênin (GEN101) học kỳ 1 2026-2027: tab "Bảng điểm & Chấm điểm" ghi **276** sinh viên, tab "Theo dõi hoạt động" ghi **245**. Nguồn: [thử web thật tuần 12](../kiem-thu/kiem-thu-web-that-tuan-12.md), dòng 58.
2. **L39.** Trang Quy chế điểm, tài khoản Quản trị viên: ô chọn môn lúc đầu ghi **180** môn, các lần mở sau ghi **160**. Nguồn: [thử web thật việc 6 tuần 12](../kiem-thu/kiem-thu-web-that-viec6-tuan-12.md), dòng 50.

## Đối chiếu số liệu trên web thật

Đăng nhập Quản trị viên, chỉ xem. Số đọc trên trang được so với dữ liệu máy chủ trả về.

| Số liệu | Trên trang | Tính lại từ dữ liệu | Ảnh |
|---|---|---|---|
| Sinh viên | 1.213 | 1.213 | [01](../kiem-thu/anh/so-lieu-viec3-tuan-13/01-thong-ke-sinh-vien-chua-co-mon.jpg) |
| Sinh viên chưa có môn | 31 | 31 (30 khóa 2021-2025, 1 không ghi khóa) | [01](../kiem-thu/anh/so-lieu-viec3-tuan-13/01-thong-ke-sinh-vien-chua-co-mon.jpg), [05](../kiem-thu/anh/so-lieu-viec3-tuan-13/05-30-sinh-vien-2199-chua-co-mon.jpg) |
| GEN101, tab Theo dõi hoạt động | 245 | 245 sinh viên học môn hoặc cùng khóa 2026-2030 | [03](../kiem-thu/anh/so-lieu-viec3-tuan-13/03-theo-doi-hoat-dong-245.jpg) |
| GEN101, tab Bảng điểm | 276 | 245 + 31 sinh viên chưa có môn | [04](../kiem-thu/anh/so-lieu-viec3-tuan-13/04-bang-diem-276.jpg) |
| Tổng học phần | 228 | 228 (6 môn demo không có học kỳ) | [02](../kiem-thu/anh/so-lieu-viec3-tuan-13/02-thong-ke-hoc-phan.jpg) |
| Đang học / đã kết thúc / kế hoạch | 20 / 134 / 68 | 20 / 134 / 68 | [02](../kiem-thu/anh/so-lieu-viec3-tuan-13/02-thong-ke-hoc-phan.jpg) |
| Ô chọn môn ở Quy chế điểm | 160 / 160 môn | 228 − 68 học phần chưa đến kỳ = 160 | [06](../kiem-thu/anh/so-lieu-viec3-tuan-13/06-quy-che-diem-160-mon-sau-tai-lai.jpg) |

Chênh lệch của L37 là 276 − 245 = 31, bằng đúng số sinh viên chưa có môn. Hai danh sách được so theo tên đăng nhập: 31 người chỉ có ở tab Bảng điểm đều có Số môn = 0.

L39 không tái hiện được: tải lại trang và mở ô chọn môn 12 lần đều là 160.

## Nguyên nhân

- **L37, lỗi ở cách đếm của giao diện.** Hai tab lấy danh sách sinh viên theo hai cách:
  - Tab "Theo dõi hoạt động" (`pages/Reports.js`) dùng `offeringRoster` (`utils/scope.js`): sinh viên có môn trong `subjectIds`, hoặc cùng khóa với học phần.
  - Bảng nhập theo lớp ở tab "Bảng điểm" (`components/GradeBook.js`) tự lọc: sinh viên có môn đó **hoặc chưa được gán môn nào**. Vì vậy mỗi sinh viên chưa có môn bị tính vào bảng điểm của mọi môn.
- **L39, không phải lỗi đếm.** Bản hiện tại hiện mọi học phần trừ học phần chưa đến kỳ, và số này khớp dữ liệu. Danh sách học phần trên máy chủ đã khác nhau giữa hai lần mở. Nguyên nhân trùng với lỗi 2 của [biên bản 45](45-khong-ghi-de-du-lieu-khi-tai-trang.md): Admin, giáo viên, Phòng Đào tạo mở hoặc tải lại trang là gửi lại cả danh sách dùng chung vừa đọc, có thể đè lên dữ liệu người khác vừa lưu. Trên web thật, mở trang bằng tài khoản Quản trị viên thì trang tự gửi 9 lệnh `PUT /api/doc/sharedData/global` ngay khi tải xong, dù không bấm lưu.

## Cách sửa

| Tệp | Nội dung |
|---|---|
| `components/GradeBook.js` | Bảng nhập theo lớp lấy sinh viên bằng `offeringRoster(user, allUsers, gridSub)`, cùng cách với tab Theo dõi hoạt động. Sinh viên chưa có môn không còn bị tính vào mọi môn. Giáo viên vẫn chỉ thấy lớp học phần mình dạy |
| `tests/reports.test.mjs` | 2 ca kiểm thử L37 |

L39 không cần sửa thêm trong việc này: lỗi gửi lại danh sách vừa đọc đã được sửa ở PR #203 (biên bản 45).

## Kiểm tra

### Kiểm thử tự động (chạy trong CI)

- "L37: sinh viên chưa có môn không bị tính vào danh sách học phần": sinh viên có `subjectIds` rỗng, sinh viên chưa có `subjectIds`, sinh viên học môn khác đều không có trong danh sách GEN101. Xét cho cả Admin và giáo viên dạy lớp.
- "L37: Bảng điểm theo lớp lấy sinh viên bằng offeringRoster": bảo đảm không quay lại cách lọc cũ. Trả `GradeBook.js` về bản `master` thì ca này hỏng.
- `npm run test:logic` 329/329, `npx eslint components tests`, `npm run build` đều đạt.

### Thử tay (máy cá nhân, API tạm, dữ liệu giả)

Dữ liệu: 1 Quản trị viên, môn GEN101 học kỳ 1 2026-2027, 2 sinh viên học môn, 1 sinh viên chưa có môn.

| Lần thử | Theo dõi hoạt động | Bảng điểm | Kết quả | Ảnh |
|---|---|---|---|---|
| Mã đã sửa | 2 | Sinh viên (2) | Đạt, hai tab bằng nhau | [07](../kiem-thu/anh/so-lieu-viec3-tuan-13/07-thu-tam-theo-doi-hoat-dong-2.jpg), [08](../kiem-thu/anh/so-lieu-viec3-tuan-13/08-thu-tam-bang-diem-2-sau-sua.jpg) |
| Mã `master` (thử ngược) | 2 | Sinh viên (3), có thêm sinh viên chưa có môn | Tái hiện L37 | [09](../kiem-thu/anh/so-lieu-viec3-tuan-13/09-thu-tam-bang-diem-3-truoc-sua.jpg) |

## Giới hạn

- Đã cài lên máy chủ ngày 30/12/2026 (commit `235850b`, 02:24 UTC): tệp khớp mã băm, `smoke_live.py` đạt. Chưa thử tay lại trên web thật sau khi cài.
- PR #203 được cài cùng bản này, nên web thật không còn gửi lại danh sách dùng chung vừa đọc khi mở trang.
- Sau khi cài vẫn còn giới hạn đã ghi ở biên bản 45: mỗi danh sách dùng chung được lưu cả khóa, hai trang cùng sửa thì người lưu sau đè người trước.
- Dữ liệu không lưu lịch sử, nên chưa xác định được 20 học phần dư lúc thấy số 180.