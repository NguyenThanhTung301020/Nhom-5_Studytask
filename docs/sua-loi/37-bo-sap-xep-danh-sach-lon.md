# 37. Bộ sắp xếp cho các danh sách lớn, xuất CSV theo thứ tự đang sắp

Việc ngoài kế hoạch tuần 11 (17/12/2026). Nhánh `feat/bo-sap-xep-danh-sach`, PR #174, cắt từ `origin/master` 5215006 (sau PR #173). Tiếp nối [33](33-loc-tai-khoan-theo-lop-xuat-danh-sach-lop.md) (lọc tài khoản theo lớp, xuất danh sách lớp).

## Vấn đề

Các trang liệt kê số lượng lớn đã có ô tìm và bộ lọc, nhưng thứ tự hiển thị cố định: phần lớn theo họ tên A→Z, một số trang theo lớp rồi họ tên, hoặc theo thứ tự máy chủ trả về. Thực tế nhiều lúc cần thứ tự khác. Ví dụ quản lý lớp học cần xuất danh sách theo lớp hoặc theo MSSV, phòng đào tạo cần xem phiếu tốt nghiệp theo GPA hoặc theo lớp. Trước đây phải xuất ra rồi sắp lại bằng Excel.

Ngoài ra:

- Danh sách "Tất cả sinh viên" ở Quản lý lớp học và trang Hồ sơ sinh viên không xuất được file.
- Nút xuất của Xét tốt nghiệp xuất mọi phiếu theo thứ tự gốc, bỏ qua bộ lọc đang chọn.

## Cách sửa

### Logic (`utils/sortList.js`, thuần, có test)

- `sortRows(rows, by, dir)`: sắp theo nhiều khóa, giữ nguyên thứ tự gốc khi các khóa bằng nhau.
  - So chuỗi theo tiếng Việt, không phân biệt hoa thường.
  - Số trong chuỗi so theo giá trị: `K9` đứng trước `K10`, `2601002` đứng trước `2601010`.
  - **Ô trống luôn nằm cuối** dù sắp tăng hay giảm, nên sinh viên chưa có MSSV hay lớp không chen lên đầu.
  - **Đảo chiều chỉ đổi khóa chính**, khóa phụ vẫn tăng dần: sắp "Lớp" giảm dần thì trong mỗi lớp MSSV vẫn tăng dần như danh sách lớp in ra.
- `personSorts(get, only)`: các cách sắp cho danh sách người. `get` cho biết lấy MSSV, lớp ở đâu, vì mỗi trang lưu khác nhau: MSSV có trang lấy từ tài khoản, có trang lấy từ hồ sơ liên hệ.
  - **Tên (như danh sách lớp):** theo tên (chữ cuối của họ tên), rồi tới họ đệm.
  - Các cách còn lại: Họ tên, MSSV, Lớp → MSSV, Khóa → lớp → MSSV, Tên đăng nhập, Vai trò, Số học phần, Ngày hết hạn.
- `SUBJECT_SORTS` (học phần) và `GRAD_SORTS` (phiếu tốt nghiệp).

### Giao diện

- `components/SortControl.js`: ô **Sắp xếp** và nút **Tăng dần / Giảm dần**.
  - Mỗi danh sách nhớ cách sắp đã chọn trên trình duyệt (khóa `st_sort_<danh sách>`).
  - Chỉ lưu tên cách sắp và chiều sắp, không lưu dữ liệu người dùng.
- Áp dụng cho 7 danh sách. Danh sách hiện ra và file CSV xuất ra đi theo cùng một thứ tự:

| Danh sách | Tệp | Các cách sắp | Mặc định |
|---|---|---|---|
| Bảng quản trị → Quản lý tài khoản | `components/AccountManager.js` | Tên, Họ tên, MSSV, Lớp → MSSV, Khóa → lớp → MSSV, Tên đăng nhập, Vai trò, Số học phần, Ngày hết hạn | Họ tên; lọc một lớp thì theo MSSV (giữ cách của [33](33-loc-tai-khoan-theo-lop-xuat-danh-sach-lop.md)) |
| Bảng quản trị → Phân công | `pages/Admin.js` | Họ tên, Tên, Tên đăng nhập, Lớp, Số học phần, Vai trò | Họ tên |
| Bảng quản trị → Danh sách học phần | `pages/Admin.js` | Mã, Tên, Học kỳ, Khoa → mã, Số tín chỉ | Mã học phần |
| Quản lý lớp học → Tất cả sinh viên | `components/AllStudents.js` | Lớp → MSSV, MSSV, Tên, Họ tên, Khóa, Số học phần | Lớp → MSSV |
| Quản lý lớp học → Theo sinh viên (một môn) | `pages/Reports.js` | Điểm TB, MSSV, Lớp, Tên, Họ tên | Điểm TB cao → thấp (như cũ) |
| Hồ sơ sinh viên | `pages/Directory.js` | Họ tên, Tên, MSSV, Lớp, Khóa | Họ tên (như cũ) |
| Xét tốt nghiệp (Phòng Đào tạo) | `pages/Graduation.js` | Ngày nộp, MSSV, Tên, Lớp → MSSV, GPA, Số tín chỉ | Ngày nộp mới nhất (như cũ) |

- **Quản lý lớp học → Tất cả sinh viên:** thêm nút **Xuất CSV (đã lọc)**.
  - File gồm STT, MSSV, họ tên, tên đăng nhập, lớp, khóa, khoa, ngành, email, SĐT, số học phần.
  - Tên file kèm lớp, khóa đang lọc, ví dụ `sinh-vien-lop-CNTT22-06-<ngày>.csv`.
- **Hồ sơ sinh viên:** thêm nút **Xuất CSV**, **chỉ Admin và phòng ban thấy**. Giáo viên vẫn chỉ xem, vì file có email và SĐT của sinh viên.
- **Xét tốt nghiệp:** nút xuất nay xuất các phiếu đang lọc (theo trạng thái và ô tìm), theo thứ tự đang sắp, và đổi tên thành **Xuất CSV (đã lọc)** cho giống các trang khác.
- Mọi file xuất mới vẫn dùng `toCSV` (chống công thức Excel) và có BOM để Excel đọc đúng tiếng Việt.

Không sửa máy chủ, phân quyền hay dữ liệu: MSSV, lớp, khóa, email, SĐT vốn đã có trong dữ liệu mà các trang này đang tải theo đúng phạm vi của từng vai trò.

## Lưu ý khi dùng

- Cách sắp được nhớ riêng trên từng trình duyệt. Đổi máy hoặc xóa dữ liệu trình duyệt thì về mặc định.
- Thứ tự cột của file CSV tài khoản và file xét tốt nghiệp không đổi. Riêng file xét tốt nghiệp nay chỉ gồm các phiếu đang lọc: muốn lấy đủ thì chọn "Tất cả" và xóa ô tìm trước khi xuất.
- "Tên (như danh sách lớp)" lấy chữ cuối của họ tên làm tên. Họ tên có học hàm đứng trước, ví dụ "TS. Nguyễn Văn An", vẫn đúng vì học hàm nằm ở đầu.

## Tệp thay đổi

- Mới: `utils/sortList.js`, `components/SortControl.js`.
- Sửa:
  - `components/AccountManager.js`, `components/AllStudents.js`;
  - `pages/Admin.js`, `pages/Directory.js`, `pages/Graduation.js`, `pages/Reports.js`;
  - `tests/logic.test.mjs`.
- `sortByStudentId` trong `utils/adminFilter.js` giữ nguyên để không phá test cũ; trang tài khoản nay dùng cách sắp "MSSV" của `sortList.js`.

## Kiểm thử

Chạy trên nhánh `feat/bo-sap-xep-danh-sach` (commit `ad572f8`), ngày 17/12/2026:

| Lệnh | Kết quả |
|---|---|
| `npm run lint` | sạch, không cảnh báo |
| `npm run test:logic` | 315/315 đạt, 0 lỗi |
| `npm run build` | đạt (chỉ có cảnh báo kích thước gói đã có từ trước) |

Nhóm test mới "bộ sắp xếp danh sách lớn (sortList)" có 7 ca:

- Tên kiểu danh sách lớp: "Lê Văn An", "Nguyễn Thị An" đứng trước "Trần Văn Bình"; `givenName` bỏ khoảng trắng thừa.
- MSSV so theo số; sinh viên không có MSSV nằm cuối cả khi đảo sang giảm dần.
- Lớp → MSSV: `K9B` trước `K10A`. Giảm dần thì lớp đảo, MSSV trong lớp vẫn tăng; tài khoản không có lớp nằm cuối.
- Số học phần so theo số. Tên cách sắp không tồn tại thì giữ nguyên thứ tự. Mảng gốc không bị đổi.
- `only` chọn và giữ thứ tự các cách sắp; `get` lấy MSSV từ hồ sơ liên hệ.
- Ổn định khi các khóa bằng nhau.
- Học phần sắp theo mã và theo học kỳ mới → cũ; phiếu tốt nghiệp theo GPA cao → thấp (GPA trống nằm cuối) và theo ngày nộp mới → cũ.

Các test lọc và xuất CSV có từ trước (kể cả `sortByStudentId` của [33](33-loc-tai-khoan-theo-lop-xuat-danh-sach-lop.md)) vẫn đạt.

Chạy thử trên máy (`vite`, chế độ `?offline=1`, tài khoản Admin demo):

| Thao tác | Kết quả |
|---|---|
| Mở Quản lý tài khoản | Ô "Sắp xếp: Họ tên", nút "Tăng dần"; 5 tài khoản xếp theo họ tên |
| Chọn "Tên (như danh sách lớp)" | Xếp theo tên: An, chính, Khoa, tạo, viên |
| Bấm nút chiều | Nút thành "Giảm dần", thứ tự đảo ngược; trình duyệt lưu `{"key":"given","dir":"desc"}` |
| Mở Quản lý lớp học → Tất cả sinh viên | Ô sắp xếp mặc định "Lớp → MSSV", có nút "Xuất CSV (đã lọc)" |
| Bảng điều khiển trình duyệt | Không có lỗi mới |

Đối chiếu trước khi mở PR: `master` không tiến thêm sau 5215006; trên GitHub không có PR nào khác đang mở; không nhánh hay worktree nào chưa gộp sửa cùng các tệp trên.

## Chưa kiểm được cục bộ

Dữ liệu demo chỉ có 5 tài khoản (1 sinh viên, không ai có MSSV hay lớp). Tài khoản Admin demo không mở được trang Hồ sơ sinh viên và Xét tốt nghiệp. Cần kiểm trên web thật sau khi gộp và cài:

1. **Quản lý tài khoản:** chọn lớp `CNTT22-06`, ô sắp tự hiện "MSSV". Đổi sang "Tên (như danh sách lớp)", bấm "Xuất CSV (đã lọc)": file xếp đúng như trên màn hình.
2. **Quản lý lớp học → Tất cả sinh viên:**
   - Lọc một lớp, sắp "MSSV", xuất CSV: file tên `sinh-vien-lop-<lớp>-<ngày>.csv`, có STT và MSSV tăng dần.
   - Đổi sang "Khóa → lớp → MSSV" giảm dần: khóa mới nhất lên đầu, trong mỗi lớp MSSV vẫn tăng.
3. **Hồ sơ sinh viên:** tài khoản Phòng Đào tạo thấy nút "Xuất CSV"; tài khoản giáo viên không thấy nút, nhưng vẫn sắp được.
4. **Xét tốt nghiệp:** sắp "GPA", lọc "Chờ duyệt", xuất: file chỉ có phiếu chờ duyệt, GPA giảm dần.
5. **Theo sinh viên (một môn):** mặc định vẫn theo điểm TB cao → thấp; đổi sang "MSSV" thì xếp theo MSSV.
6. Tải lại trang: mỗi danh sách giữ cách sắp đã chọn.

~~Chưa gộp và chưa cài lên máy chủ.~~ **Cập nhật 20/12:** đã gộp ([PR174], 17/12) và cài ngày 18/12 (`ff74a49`).

[PR174]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/174
