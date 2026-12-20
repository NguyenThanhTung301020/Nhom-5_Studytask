# Sửa lỗi: API ghi mã 500 khi trình duyệt ngắt kết nối (việc 5 tuần 9, 01/12/2026)

- Người phụ trách: Trương Thanh Vui; review: Nguyễn Thanh Tùng. Claude Code (AI) điều tra, sửa và thử theo yêu cầu.
- Yêu cầu (kế hoạch tuần 9, việc 5): API không trả mã 500 khi trình duyệt ngắt kết nối (`BrokenPipeError`), PR có ca kiểm thử; theo điều kiện của giảng viên phải xong trước mốc T+30.

## 1. Hiện tượng

Nhật ký `studytask-api` có mã 500 kèm `Traceback`, đều là `BrokenPipeError`: 46 mã 500, 92 dòng `Traceback` trong 15 ngày tính đến 30/11 ([báo cáo 01](../van-hanh/01-bao-cao-suc-khoe-may-chu.md) mục 8.4f), chủ yếu ở các lệnh lưu `PUT sharedData/global`, `PUT userData`. Ngày 01/12 có thêm 9 mã lúc 03:30:17–18 UTC, trong lúc cài `c2d33fb`.

## 2. Nguyên nhân

Trong `server/studytask_api.py`:

1. Trình duyệt đóng trang hoặc tải lại khi chưa nhận xong phản hồi, nginx đóng kết nối tới API.
2. API gửi phản hồi thì gặp `BrokenPipeError`/`ConnectionResetError`; `dispatch` bắt chung bằng `except Exception`, ghi `ERROR` rồi gửi mã **500** trên kết nối đã đóng.
3. Lần gửi thứ hai lỗi tiếp, không ai bắt, nên `socketserver` in `Traceback` (hai dòng cho mỗi mã 500).

Cùng nguyên nhân còn có: phản hồi báo lỗi (ví dụ 401) gửi cho kết nối đã đóng in `Traceback` dù không có mã 500; ngắt khi đang gửi yêu cầu cũng in `Traceback`.

**Dữ liệu đã lưu:** theo mã, API ghi vào cơ sở dữ liệu (và `COMMIT`) xong mới gửi phản hồi, nên lỗi này không làm mất phần đã ghi. Ca kiểm thử xác nhận lệnh lưu bị ngắt trước khi nhận phản hồi vẫn lưu đủ.

## 3. Sửa

| Chỗ sửa | Nội dung |
|---|---|
| `ClientGone`, `client_io()` (mới) | Lỗi kết nối **chỉ khi đọc/ghi socket của phía gọi** được đổi thành `ClientGone` |
| `end_headers`, `write`, `body` | Đi qua `client_io()` |
| `dispatch` | Gặp `ClientGone` thì đóng kết nối, ghi một dòng `CLIENT-GONE <lệnh> <đường dẫn>`; không gửi 500 |
| `handle_one_request` | Ngắt khi đang gửi dòng yêu cầu hoặc tiêu đề: xử lý như trên |

Không bắt mọi `ConnectionError` trong `dispatch`: lỗi kết nối phát sinh ở nơi khác vẫn trả và ghi mã 500. Lỗi thật xảy ra đúng lúc phía gọi đã ngắt vẫn ghi dòng `ERROR`.

Nhật ký truy cập giữ mã của phản hồi API định gửi (ví dụ 200), ngay sau đó là dòng `CLIENT-GONE`. Dòng này không có dạng `HTTP/1.1" <mã>` nên `health-check.sh` không đếm thành yêu cầu hay lỗi.

Giao diện và cấu hình nginx không đổi.

## 4. Kiểm thử

Máy Windows, Python 3.12.10.

`python tests/server/test_client_gone.py` (mới, thêm vào CI). API chạy trong tiến trình kiểm thử, giữ yêu cầu lại đến khi phía gọi đã đóng kết nối nên không phụ thuộc may rủi.

| Tình huống | Trước khi sửa | Sau khi sửa |
|---|---|---|
| `GET` và lệnh lưu, ngắt trước khi nhận phản hồi | mã 500, `Traceback` | không 500, không `Traceback`, có `CLIENT-GONE`, dữ liệu lưu đủ |
| Phản hồi 401, ngắt trước khi nhận | `Traceback` | một dòng `CLIENT-GONE` |
| Ngắt giữa dòng yêu cầu, tiêu đề | `Traceback` | không `Traceback` |
| Ngắt giữa phần thân | mã 500, `Traceback` | không 500, không `Traceback` |
| Lỗi giả lập của máy chủ (gồm một lỗi kết nối không phải của phía gọi) | mã 500 | **vẫn** mã 500 và dòng `ERROR` |
| Tổng | **19 phép kiểm không đạt** | **42/42 đạt**, chạy 5 lần |

Toàn bộ test máy chủ trong `ci.yml`: **26/27 đạt** (24 tệp Python cũ, tệp mới, `test_submit.sh`). `test_backup_library.sh` không chạy được vì máy Windows này thiếu `rsync`; phần sao lưu không đổi trong lần sửa này.

## 5. Chưa kiểm chứng

- Lúc viết tài liệu chưa chạy trên Linux (CI chạy khi mở PR) và chưa thử qua nginx thật.
- ~~Chưa cài lên máy chủ, nên **chưa đạt** kết quả "sau khi cài, nhật ký không còn mã 500 do lỗi này".~~ **Cập nhật 20/12:** đã gộp ([PR106], 01/12) và cài ngày 02/12 03:12 UTC (`09b2518`). Đến 10/12 nhật ký API không có thêm `BrokenPipeError` ([báo cáo 01](../van-hanh/01-bao-cao-suc-khoe-may-chu.md) mục 8.4i).
- Không đổi cách xử lý khi một kết nối đóng bình thường lúc mới gửi một phần tệp tải lên thẳng tới API (API đọc được phần đã tới). Qua nginx không gặp, vì nginx nhận đủ yêu cầu rồi mới chuyển (`proxy_request_buffering on`).

## 6. Cài và xác nhận

Cài từ `master` sau khi gộp (đổi API, dịch vụ `studytask-api` phải khởi động lại). Lấy mốc là lúc API mới khởi động (các lượt ngắt đúng lúc cài còn do bản cũ ghi), rồi đếm:

```bash
S="$(systemctl show studytask-api -p ActiveEnterTimestamp --value)"
journalctl -u studytask-api --since "$S" --no-pager | grep -cE 'HTTP/1.1" 500'
journalctl -u studytask-api --since "$S" --no-pager | grep -c 'Traceback'
journalctl -u studytask-api --since "$S" --no-pager | grep -c 'CLIENT-GONE'
```

Hai số đầu cần bằng 0 (hoặc nếu khác 0 thì là loại lỗi khác, phải điều tra); số thứ ba là số lần phía gọi ngắt. Kết quả ghi vào báo cáo 01 trước mốc T+30.

[PR106]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/106
