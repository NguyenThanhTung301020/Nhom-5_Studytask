# 46. Xuất CSV: MSSV trống ở tài khoản nhập từ danh sách lớp; Excel bỏ số 0 đầu số điện thoại

Người thực hiện: Trần Đức Tùng. Ngày: 29/12/2026. Công cụ AI: Claude Code (`claude-opus-5-5`). Nguồn: L46, L47 trong danh sách lỗi của việc 13 tuần 12 (phát hiện khi thử trên máy với dữ liệu giả ngày 24/12); việc 1 tuần 13.

Nhánh `fix/tuan13-viec1-xuat-csv`, cắt từ `origin/master` `d5072b4` (sau PR #203).

## Vấn đề

1. **L46.** Xuất CSV danh sách sinh viên thì cột MSSV trống với tài khoản tạo bằng chức năng **Nhập danh sách lớp**. Lỗi có ở trang Hồ sơ sinh viên (Phòng Đào tạo, Phòng Tài chính, giáo viên) và trang Quản lý lớp học (Admin, giáo viên), vì hai nơi này lấy MSSV từ `GET /api/directory`. CSV ở trang Quản trị không bị, vì lấy MSSV thẳng từ tài khoản.
2. **L47.** Mở CSV tài khoản bằng Excel thì số điện thoại mất số 0 đầu: `0901234567` hiện thành `901234567`, cột hẹp thì thành `9.01E+08`. Trong tệp CSV số vẫn đúng. Lỗi có ở cả ba chỗ xuất CSV có cột số điện thoại.

## Nguyên nhân

- **L46:** chức năng nhập danh sách lớp lưu MSSV ở tài khoản (`user.studentId`). `GET /api/directory` (`server/studytask_api.py`) chỉ đọc MSSV ở hồ sơ `userData.profile.studentId`. Tài khoản mới nhập chưa có hồ sơ nên MSSV trống.
- **L47:** Excel tự đổi ô chỉ gồm chữ số thành số nên bỏ số 0 đầu, kể cả khi ô có dấu ngoặc kép trong CSV.

## Cách sửa

| Tệp | Nội dung |
|---|---|
| `server/studytask_api.py` | `GET /api/directory`: MSSV lấy từ hồ sơ, không có thì lấy từ tài khoản (giống cách lấy số điện thoại) |
| `utils/sanitize.js` | Thêm `excelText()`: ô có dạng số 0 và các chữ số được ghi thành `="0901234567"`, Excel hiện đúng là văn bản. Chỉ nhận chuỗi toàn chữ số; giá trị khác vẫn qua `csvCell` nên công thức vẫn bị chặn như trước |
| `utils/adminFilter.js` (`usersToCSV`, trang Quản trị), `pages/Directory.js` (trang Hồ sơ sinh viên), `components/AllStudents.js` (trang Quản lý lớp học) | Cột số điện thoại dùng `excelText()` |

## Kiểm tra

### Kiểm thử tự động (chạy trong CI)

| Tệp | Ca mới | Kết quả |
|---|---|---|
| `tests/server/test_directory.py` | 3 ca: Phòng Đào tạo nhập danh sách lớp tạo được tài khoản; tài khoản vừa nhập có MSSV trong danh bạ (L46); có MSSV trong hồ sơ thì vẫn ưu tiên hồ sơ | 16/16 đạt. Chạy cùng tệp kiểm thử trên mã chưa sửa thì hỏng đúng ca L46 |
| `tests/logic.test.mjs` | 2 ca: `excelText` giữ số 0 đầu, để trống giá trị rỗng, giữ nguyên `+84…` và số không có 0 đầu, vẫn chặn công thức; `usersToCSV` ghi số điện thoại dạng mới, MSSV không đổi (L47) | 327/327 đạt |

`npm run lint` không có lỗi, `npm run build` đạt. `npm run test:coverage` đạt ngưỡng 75%: tổng 78,41% dòng, `utils/sanitize.js` 100%.

CI của PR: kết quả ở mục **Checks** của PR.

### Thử tay (máy cá nhân, API tạm, dữ liệu giả)

API tạm (`server/studytask_api.py serve`, thư mục dữ liệu tạm) và giao diện `npm run dev` chạy từ nhánh sửa. Tài khoản, sinh viên và số điện thoại đều là dữ liệu giả; thư mục dữ liệu đã xóa sau khi thử.

| # | Thao tác | Kết quả | Ảnh |
|---|---|---|---|
| 1 | Phòng Đào tạo nhập 2 sinh viên (`2401001`, `2401002`, lớp `CNTT24-01`) bằng **Nhập danh sách lớp** | Tạo 2 tài khoản `sv2401001`, `sv2401002`, không lỗi | [01](../kiem-thu/anh/xuat-csv-viec1-tuan-13/01-nhap-danh-sach-lop.jpg) |
| 2 | Hồ sơ sinh viên → **Xuất CSV**, mở bằng Excel (L46) | Cột MSSV có `2401001`, `2401002` | [02](../kiem-thu/anh/xuat-csv-viec1-tuan-13/02-excel-ho-so-sinh-vien-co-mssv.png) |
| 3 | Quản trị: thêm số điện thoại `0901234567` cho `sv2401001`; **Xuất CSV (đã lọc)**, mở bằng Excel (L47) | Ô số điện thoại hiện `0901234567`, căn trái (văn bản) | [03](../kiem-thu/anh/xuat-csv-viec1-tuan-13/03-excel-quan-tri-giu-so-0.png) |
| 4 | Cùng dữ liệu bước 3, ghi theo cách cũ (không có `excelText`), mở bằng Excel | Ô hiện `901234567`, mất số 0 đầu | [04](../kiem-thu/anh/xuat-csv-viec1-tuan-13/04-excel-cach-cu-mat-so-0.png) |
| 5 | Hồ sơ sinh viên → **Xuất CSV** lần 2, mở bằng Excel | Đủ MSSV và số điện thoại `0901234567` | [05](../kiem-thu/anh/xuat-csv-viec1-tuan-13/05-excel-ho-so-sinh-vien-du-mssv-sdt.png) |

Ảnh 02, 03, 05 chụp cửa sổ Excel khi mở các tệp CSV tải về từ giao diện. Ảnh 04 là vùng ô Excel của tệp ghi theo cách cũ, xuất thành ảnh. Ở ảnh 03 cột H hẹp nên ô hiện thiếu chữ số cuối; giãn cột thì đủ `0901234567`.

## Giới hạn

- Ô số điện thoại trong CSV có dạng `="0901234567"`; nếu đưa tệp này vào chương trình khác đọc CSV thì cần bỏ `="` và `"`. Chức năng nhập danh sách lớp hiện không đọc tệp xuất này.
- Chỉ áp dụng cho cột số điện thoại. MSSV hiện không có số 0 đầu nên không bọc.
- Hàm `exportCSV` trong `pages/Directory.js` và `components/AllStudents.js` nằm trong component nên chưa có ca kiểm thử riêng; phần L46 ở hai nơi này được kiểm bằng kiểm thử máy chủ (`/api/directory`) và thử tay.
- Phát hiện khi thử tay, chưa sửa: hộp **Sửa tài khoản** ở trang Quản trị để trống ô "Mã số sinh viên" trong phần Hồ sơ học vụ với tài khoản nhập từ danh sách lớp, vì hộp này chỉ đọc MSSV ở hồ sơ (cùng nguyên nhân với L46). Thẻ sinh viên và các tệp CSV vẫn hiện đúng MSSV.
- Bản sửa không thêm MSSV vào hồ sơ `userData` của tài khoản đã nhập trước đây; máy chủ chỉ lấy MSSV từ tài khoản khi trả danh bạ.
- Đã cài lên máy chủ ngày 30/12/2026 (commit `235850b`, 02:24 UTC): tệp khớp mã băm, `smoke_live.py` đạt. Chưa thử tay lại trên web thật sau khi cài.
