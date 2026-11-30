# Biên bản việc 1 tuần 9: cập nhật máy chủ và xóa sách đã gỡ (30/11/2026)

- Người phụ trách: **Trương Thanh Vui** (24TX810021). Claude Code (AI, model Claude Sonnet 5.5) chạy lệnh qua SSH theo yêu cầu của Trương Thanh Vui.
- Việc: việc 1, [báo cáo tuần 8](../bao-cao-tuan/tuan-08.md) Phần 5: "Cập nhật GitHub vào server và xóa 28 GB sách đã gỡ trong `library/removed`".
- Vì sao có biên bản: kế hoạch ghi việc 1 không cần PR hay biên bản, nhưng [quy ước 02](../quy-uoc/02-quy-uoc-viec-dinh-ky-khong-bao-cao-tuan.md) (việc D2) coi lần có **xóa dữ liệu thật** là điều kiện phải báo; Trương Thanh Vui yêu cầu ghi nhận.

## 1. Cập nhật GitHub vào máy chủ

Chạy `deploy/kiem-chung-master.sh` lúc **30/11 02:16:01 UTC** (09:16 giờ Việt Nam), so với `master` `f53949b`: **ĐẠT** ([kết quả](bang-chung/2026-11-30/kiem-chung-master-20261130-021601.txt)).

| Mục | Kết quả |
|---|---|
| API `studytask_api.py` | Khớp repo (`605e51f6…`), tiến trình đang chạy đúng tệp |
| Cấu hình `studytask-api.service`, nginx | Khớp repo |
| Giao diện | 67/67 tệp khớp, không có tệp thừa |
| Dịch vụ và web | 3 dịch vụ `active`; site và `app.js` qua Internet trả 200, trùng repo |

Máy chủ đã chạy đúng `master` nên **không cài lại, không khởi động lại dịch vụ**. Hai script sao lưu và thử khôi phục trên máy chủ cũng khớp repo (`667a6edf…`, `15fa7f07…`).

## 2. Xóa sách đã gỡ trong `library/removed`

- Thời điểm xóa: **30/11 02:17 UTC** (09:17 giờ Việt Nam).
- Người đồng ý: Trương Thanh Vui, trả lời "Đồng ý xóa" trong phiên làm việc sau khi xem số liệu kiểm tra.

### 2.1. Đã xóa

| Thư mục (đặt tên theo giờ UTC lúc gỡ) | Dung lượng (`du -h`) | Số PDF |
|---|---|---|
| `library/removed/20261121-032114` | 904 MB | 33 |
| `library/removed/20261121-121443` | 3,8 GB | 134 |
| `library/removed/20261121-144042` | 24 GB | 231 |
| **Tổng** | **29.705.863.175 byte** (khoảng 28 GB) | **398** |

Mỗi thư mục gồm PDF, ảnh bìa và tệp `danh-muc-da-go.json`.

### 2.2. Kiểm tra trước khi xóa (chỉ đọc)

- Web đang có 262 sách, đủ 262 PDF trong `library/books`.
- 398 mã sách đã gỡ: không mã nào trùng sách đang hiện; không bản ghi nào trỏ tới `library/removed`.
- Không tiến trình nào đang mở tệp trong `removed`; không có liên kết tượng trưng hay liên kết cứng.
- nginx chỉ phục vụ `library/books`; bản sao lưu trên `/mnt/backup` không chứa `removed`.

### 2.3. Các bước

1. Đối chiếu lại tên 3 thư mục, tổng số byte và số PDF; khác lúc kiểm tra thì dừng.
2. Chép 3 tệp danh mục sang `~/library-da-go-danh-muc/`, so từng byte và ghi `SHA256SUMS`.
3. `rm -rf --one-file-system` đúng 3 thư mục trên.
4. Ghi một dòng vào `~/deploy-log.txt`.

Số liệu ở 2.1 và 2.2 lấy từ kết quả lệnh trong phiên làm việc trước và lúc xóa (không lưu thành tệp riêng). Trạng thái **sau** khi xóa được lưu ở [viec1-xoa-library-removed.txt](bang-chung/2026-11-30/viec1-xoa-library-removed.txt).

### 2.4. Kết quả sau khi xóa

| Mục | Trước | Sau |
|---|---|---|
| Ổ gốc đã dùng | 38 GB (14%) | **9,9 GB (4%)** |
| Ổ gốc còn trống | 245 GB | **272 GB** |
| `library/removed` | 3 thư mục, 398 PDF | trống |
| Sách đang hiện (bản ghi / PDF) | 262 / 262 | 262 / 262 |

262 PDF đang hiện khớp checksum của bản sao lưu `2026-11-29_200130`; 3 dịch vụ `active`; site trả 200. Chưa đăng nhập web để mở thử một cuốn.

### 2.5. Khả năng khôi phục

**Không khôi phục được từ máy chủ hay từ bản sao lưu trên `/mnt/backup`.** Chưa kiểm tra bản gốc còn ở máy cá nhân hay ổ ngoài không. Danh sách sách đã gỡ (33 + 134 + 231 = 398) được giữ trên máy chủ:

| Tệp trong `~/library-da-go-danh-muc/` | SHA256 |
|---|---|
| `20261121-032114-danh-muc-da-go.json` | `f3ab276e16855ac1d289e68c76a39fc02aca7d6ea589aa08b8379e6e147abe1e` |
| `20261121-121443-danh-muc-da-go.json` | `b74e5a7c1f72b08d3418e09681ae71bf3d2a9204351945049a8cd10f11e01607` |
| `20261121-144042-danh-muc-da-go.json` | `d2a174f90f9fc679051d1679fdb047e6f7594951ed40b96ab3b35ffdca262042` |

## 3. Kiểm tra sức khỏe cùng ngày

Kết quả ghi ở [báo cáo 01 mục 8.4f](01-bao-cao-suc-khoe-may-chu.md). Có một phát hiện phải xử lý: **ổ cứng xấu thêm** so với lần đo 20/11: 2 sector chờ và lỗi đọc mới từ 26/11, sector đã thay thế (chỉ số 5) từ 2 lên 3, chỉ số 187 từ 1.651 lên 1.657.

## 4. Minh chứng

Thư mục [bang-chung/2026-11-30](bang-chung/2026-11-30/), checksum trong `SHA256SUMS`.
