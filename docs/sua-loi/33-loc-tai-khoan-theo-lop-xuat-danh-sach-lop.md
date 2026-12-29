# 33. Quản lý tài khoản: lọc theo lớp để xuất danh sách lớp

Việc ngoài kế hoạch tuần (16/12/2026). Nhánh `feat/quan-tri-loc-theo-lop`, [PR169]. Tiếp nối phần 3 của [10](10-nhap-diem-theo-lop-xet-tot-nghiep-loc-quan-tri.md) (tìm kiếm, lọc và xuất CSV ở trang quản trị).

## Vấn đề

Tab **Quản lý tài khoản** (Bảng quản trị) có 1.261 tài khoản nhưng chỉ lọc được theo vai trò ("Tất cả") và trạng thái ("Mọi trạng thái"). Muốn lấy danh sách một lớp, Admin phải gõ tên lớp vào ô tìm. Cách này không chắc chắn vì ô tìm khớp theo chuỗi con trên nhiều trường: gõ `CNTT22-1` thì ra cả `CNTT22-10`, `CNTT22-11`, và ra cả tài khoản có tên hoặc email chứa chuỗi đó.

Ngoài ra, file "Xuất CSV (đã lọc)" không có cột MSSV, lớp hay khóa. Xuất ra rồi cũng không dùng làm danh sách lớp được.

## Cách sửa

### Giao diện (`components/AccountManager.js`)

- Thêm ô chọn **"Mọi lớp"** ngay sau ô "Mọi trạng thái". Ô này tự liệt kê các lớp đang có trong danh sách tài khoản, kèm số tài khoản, ví dụ `Lớp CNTT22-06 (35)`. Cuối danh sách có mục `Chưa có lớp (n)` để tìm tài khoản chưa được gán lớp. Không cần nhập tay danh sách lớp.
- Khi chọn một lớp cụ thể, danh sách **sắp theo MSSV** (không có MSSV thì theo tên đăng nhập), giống danh sách lớp in ra.
- Nút **"Xuất CSV (đã lọc)"** xuất đúng danh sách đang hiện. Tên file kèm tên lớp: `tai-khoan-CNTT22-06-2026-12-16.csv`. Với mục "Chưa có lớp" thì là `tai-khoan-chua-co-lop-<ngày>.csv`.
- Bộ lọc lớp kết hợp được với các bộ lọc có sẵn, ví dụ: Sinh viên + lớp CNTT22-06 + Còn hạn.
- Nút "Xóa lọc" hiện ra khi đang lọc lớp, và bấm thì bỏ luôn bộ lọc lớp.

### Logic (`utils/adminFilter.js`, thuần, có test)

- `classOf(u)`: lớp của tài khoản lấy từ `className`, thiếu thì lấy `classId` (máy chủ cũng đọc lớp theo thứ tự này, ví dụ ở danh sách sinh viên của trang Liên hệ).
- `classOptions(users)`: các lớp và số tài khoản mỗi lớp, sắp theo tên lớp có xét số (`CNTT22-2` đứng trước `CNTT22-10`). Lớp chỉ khác chữ hoa và chữ thường (`CNTT22-10` và `cntt22-10`) được gộp làm một.
- `filterUsers(users, { ..., cls })`: thêm điều kiện lớp. `cls` là `'all'`, `NO_CLASS` (chưa có lớp) hoặc tên lớp. So sánh **khớp đúng tên lớp**, không phân biệt hoa thường, không khớp chuỗi con.
- `sortByStudentId(users)`: sắp theo MSSV.
- `usersToCSV`: thêm 3 cột **MSSV, Lớp, Khóa** ngay sau "Vai trò". File vẫn không có mật khẩu hay mã nhạy cảm, vẫn dùng `toCSV` để chống công thức Excel và có BOM để Excel đọc đúng tiếng Việt.

Không sửa máy chủ: lớp, MSSV và khóa vốn đã có trong dữ liệu tài khoản mà trang quản trị đang tải.

## Lưu ý khi dùng

- 3 cột mới có trong **mọi** lần xuất CSV tài khoản, kể cả khi không lọc lớp. Tài khoản giáo viên, phòng ban để trống các cột này. Ai đang dùng file CSV cũ theo vị trí cột (ví dụ cột "Email" từng là cột 4, nay là cột 7) cần đổi lại.
- Danh sách lớp trong ô chọn lấy từ tài khoản hiện có. Lớp chưa có tài khoản nào thì không hiện.

## Tệp thay đổi

- `utils/adminFilter.js`: `classOf`, `NO_CLASS`, `classOptions`, `sortByStudentId`; thêm `cls` cho `filterUsers`; thêm cột MSSV, Lớp, Khóa cho `usersToCSV`.
- `components/AccountManager.js`: ô chọn lớp, sắp theo MSSV khi lọc một lớp, tên file CSV theo lớp, "Xóa lọc" gồm cả lớp.
- `tests/logic.test.mjs`: test mới "lọc theo lớp: danh sách lớp, đúng lớp, chưa có lớp, sắp theo MSSV, CSV có cột lớp".

## Kiểm thử

Chạy trên nhánh `feat/quan-tri-loc-theo-lop` (commit `7b4bc0c`, tách từ `master` sau PR #168), ngày 17/12/2026:

| Lệnh | Kết quả |
|---|---|
| `node --test tests/logic.test.mjs` | 265/265 đạt, 0 lỗi |
| `npx eslint .` | sạch |
| `npx vite build` | đạt (chỉ có cảnh báo kích thước gói đã có từ trước) |

Test mới kiểm các trường hợp:

- `classOptions` gộp `CNTT22-10` và `cntt22-10` (một tài khoản chỉ có `classId`) thành `CNTT22-10 (2)`, và xếp `CNTT22-02` trước `CNTT22-10`.
- Lọc lớp `CNTT22-10` ra đúng 2 tài khoản của lớp đó, không lẫn lớp khác.
- Lọc "Chưa có lớp" chỉ ra tài khoản giáo viên không có lớp.
- Sắp theo MSSV: `2206001` đứng trước `2206010`.
- CSV có tiêu đề `"MSSV","Lớp","Khóa"` và dòng dữ liệu có đúng MSSV và lớp.

Các test lọc và xuất CSV có từ trước (từ khóa, vai trò, trạng thái, không có mật khẩu, chống công thức) vẫn đạt, nên thay đổi không làm hỏng các bộ lọc cũ.

## Chưa kiểm được cục bộ

- ~~**Chưa thử trên giao diện thật.**~~ **Cập nhật 22/12:** đã [thử trên web thật](../kiem-thu/kiem-thu-web-that-viec4-tuan-12.md#biên-bản-33) bằng tài khoản Quản trị viên, cả 4 bước dưới đây đều đạt: 48 lớp và mục "Chưa có lớp (79)"; lớp CNTT22-06 có 23 tài khoản, xếp theo MSSV; tệp CSV đúng tên, đủ 23 dòng, có cột MSSV, Lớp, Khóa; "Xóa lọc" về đủ 1.261 tài khoản. Riêng việc mở tệp CSV bằng Excel **chưa thử**, mới kiểm nội dung và mã hóa của tệp.

  **Cập nhật 29/12:** đã [thử lại trên điện thoại thật](../kiem-thu/kiem-thu-web-that-viec4-tuan-12.md#thử-trên-điện-thoại-android-thật-việc-5-tuần-13) (Samsung Galaxy A55, Android 17, Chrome 159), đạt, có ảnh: lọc CNTT22-06 ra 23 tài khoản, "Chưa có lớp" ra 79, tải được tệp CSV trên điện thoại, mở bằng Excel trên máy tính đúng tiếng Việt và đủ số dòng, "Xóa lọc" về đủ 1.261; bảng cuộn ngang trong khung, trang không trượt ngang. Bước kết hợp Sinh viên + Còn hạn không có ảnh.

  Ghi chú lúc làm (17/12): máy làm việc không có Node.js hay Python cài sẵn: test, eslint và build chạy bằng Node đi kèm VS Code. Chế độ demo (không có API) chỉ có 5 tài khoản mẫu, không tài khoản nào có lớp, nên ô chọn lớp chỉ có "Mọi lớp". Cần kiểm trên máy có API và dữ liệu thật (hoặc sau khi triển khai):
  1. Vào Bảng quản trị, chọn tab Quản lý tài khoản, mở ô "Mọi lớp": có danh sách lớp kèm số lượng.
  2. Chọn `CNTT22-06`: chỉ còn tài khoản lớp đó, xếp theo MSSV, bộ đếm hiện `n/1.261 tài khoản`.
  3. Bấm "Xuất CSV (đã lọc)": file tên `tai-khoan-CNTT22-06-<ngày>.csv`, mở bằng Excel đúng tiếng Việt, có cột MSSV, Lớp, Khóa, số dòng bằng số trên bộ đếm.
  4. Bấm "Xóa lọc": về "Mọi lớp" và đủ 1.261 tài khoản.
- ~~Chưa gộp và chưa cài lên máy chủ.~~ **Cập nhật 22/12:** đã gộp ([PR169], 17/12 11:26, `a4ada9c`) và cài lên máy chủ ngày 17/12 lúc 11:47 (có trong bản cài `bc4f71e`, xem [cách xác định](../kiem-thu/bien-ban-thu-nghiem-nhom-sinh-vien-tuan-11.md)).

[PR169]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/169
