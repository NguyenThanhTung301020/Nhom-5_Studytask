# Sửa lỗi: Hồ sơ SV-GV hiện 0/0, Bảng điểm thiếu sinh viên (01/12/2026)

**Phân loại: phát sinh ngoài kế hoạch** (không thuộc việc nào của kế hoạch tuần 9, không tính vào khối lượng theo kế hoạch).

- Người phát hiện, kiểm tra trên web thật: Trương Thanh Vui. Claude Code (AI) điều tra, sửa và thử theo yêu cầu.
- Phát hiện: ngày 01/12, sau khi cài `c2d33fb` ([D3] mục 9, Vite) lên máy chủ.

## 1. Hiện tượng

Đăng nhập Quản trị viên: trang **Hồ sơ Sinh viên & Giáo viên** hiện "Sinh viên (0), Giáo viên (0)"; trang quản lý bảng điểm hiển thị lỗi hoặc không đầy đủ. Các trang khác có dữ liệu. Sau đó trang hiển thị lại đủ.

## 2. Điều tra

| Kiểm tra | Kết quả |
|---|---|
| Cơ sở dữ liệu trên máy chủ (chỉ đọc) | còn đủ 983 sinh viên, 45 giáo viên |
| Nhật ký nginx, các lượt `GET /api/doc/user` trong khoảng 03:26–03:43 UTC | đều 200, cùng kích thước 530.669 byte (trả đủ); nhiều lượt đăng nhập, tải lại **không** gọi lại đường dẫn này |
| Bản cũ và bản Vite, cùng dữ liệu thử 1.599 sinh viên: Hồ sơ, Quản lý lớp học, Quản trị → Bảng điểm | HTML ba trang **trùng nhau**: không phải lỗi hiển thị do chuyển Vite |

## 3. Nguyên nhân

Các lỗi trong cách tải danh sách tài khoản ở `app.js`, **có từ trước khi chuyển Vite**:

1. Danh sách được lưu trong `localStorage` 5 phút (`st_allUsers_cache`); trong 5 phút, đăng nhập hay tải lại đều dùng bản lưu, không hỏi máy chủ.
2. `getAllUsers` trả danh sách **rỗng** khi lỗi mạng hoặc máy chủ lỗi; bản rỗng đó được lưu và dùng tiếp, nên tải lại trang không hết.
3. Khi bộ nhớ trình duyệt đầy, ghi bản mới thất bại không báo gì, còn mốc thời gian vẫn ghi được, nên bản cũ được coi là mới (suy ra từ mã, chưa tái hiện).
4. Khi đăng xuất ở chế độ máy chủ, danh sách bị thay bằng 5 tài khoản mẫu.

Tái hiện trên máy với bản đang chạy (`c2d33fb`): lỗi 1 và 2 cho đúng hiện tượng "0, 0" hoặc thiếu (bảng ở mục 5).

**Chưa xác định:** trên trình duyệt của người báo lỗi, tình huống nào trong số trên đã xảy ra. Trang hiển thị lại đủ trước khi lấy được trạng thái bộ nhớ của trình duyệt đó.

## 4. Sửa

| Tệp | Thay đổi |
|---|---|
| `utils/userDirectory.js` (mới) | Tải danh sách: luôn hỏi máy chủ; lỗi hoặc rỗng thì thử lại sau 1 giây và 3 giây, vẫn không được thì báo lỗi và giữ danh sách đang có; bỏ kết quả về muộn của phiên đã đăng xuất hay của tài khoản trước |
| `app.js` | Bỏ bộ nhớ tạm, xóa khóa cũ trong trình duyệt khi mở trang; tải danh sách song song với dữ liệu khác; đăng xuất thì danh sách rỗng, không dùng tài khoản mẫu |
| `app.js` (giao diện) | Trên trang Hồ sơ, Quản lý lớp học, Quản trị, Học phí, Chương trình ĐT (không áp dụng cho sinh viên): dòng "Đang tải danh sách tài khoản…"; tải lỗi thì báo lỗi kèm nút **Tải lại** |
| `utils/firebase.js` | Thêm `fetchAllUsers` (ném lỗi); `getAllUsers` giữ cách cũ cho các tab trong Quản trị đang dùng |
| `components/ClassImportModal.js` | Bỏ dòng làm cũ bộ nhớ tạm (không còn) |
| `tests/userdirectory.test.mjs` (mới) | 10 ca; thêm vào `npm run test:logic` |

Thêm dòng báo trên giao diện là để người dùng không nhầm "chưa tải được" với "không có dữ liệu".

Đổi lại: mỗi lần đăng nhập hoặc tải lại trang tải danh sách một lần (khoảng 530 kB chưa nén với 1.031 tài khoản).

## 5. Kiểm thử

| Lệnh | Kết quả |
|---|---|
| `npm run lint` | 0 lỗi, 42 cảnh báo (không thêm cảnh báo) |
| `npm run test:logic` | 212/212 (202 cũ, 10 mới) |
| `npm run build` | đạt |
| `?offline=1`, Admin, 20 trang | HTML trùng bản trước khi sửa, không lỗi console |

Trên trình duyệt, API chạy trên máy với 6 sinh viên, 2 giáo viên; máy chủ trung gian cho phép ép trả lỗi 502. Số đọc ở trang Hồ sơ (sinh viên / giáo viên):

| Tình huống | Bản đang chạy | Bản sửa |
|---|---|---|
| Bình thường | 6 / 2 | 6 / 2 |
| Bộ nhớ tạm rỗng, tải lại | **0 / 0** | 6 / 2, khóa cũ đã bị xóa |
| Bộ nhớ tạm thiếu, tải lại | **1 / 0** | 6 / 2 |
| Máy chủ lỗi 1 lượt khi đăng nhập | **0 / 0** | 6 / 2 (tự thử lại) |
| Tải lại trang ngay sau lỗi đó | **0 / 0** | 6 / 2 |
| Máy chủ lỗi 3 lượt liên tiếp | **0 / 0**, không báo | báo lỗi; bấm Tải lại: 6 / 2 |
| Đổi tài khoản (giáo viên rồi Admin) | – | đúng theo vai trò; sinh viên không thấy dòng báo |

## 6. Chưa kiểm chứng

- ~~Chưa cài lên máy chủ; chưa chạy CI (chưa đẩy nhánh).~~ **Cập nhật 20/12:** đã gộp ([PR105]) và cài lên máy chủ ngày 01/12 (`2f22752`). Phần thử trình duyệt ở dòng dưới giữ nguyên.
- Chưa thử trên Edge, Firefox, điện thoại; chưa tái hiện trường hợp bộ nhớ trình duyệt đầy.
- Hai tab trong Quản trị (Quản lý tài khoản, Phân công môn học) tự tải danh sách khi mở; khi lỗi mạng vẫn hiện rỗng, mở lại tab thì tải lại. Không đổi trong lần sửa này.

## 7. Khi cài

Chỉ đổi giao diện, API không đổi. Cài từ `master` sau khi gộp; sau khi cài, người đang mở web tải lại trang một lần.

[PR105]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/105
