# 43. Độ phủ API không tái hiện được; đưa độ phủ và test_webpush.py vào CI

Việc 4 tuần 13, người thực hiện: Trương Thanh Vui (24TX810021), nhận lại từ Trần Đức Tùng.

Nhánh `feat/tuan13-viec4-do-phu-ci`, cắt từ `origin/master` `fdde978` (sau PR #201).

## Vấn đề ban đầu

- Tuần 12 nhóm báo độ phủ API 90,95% (2.963/3.258 dòng). Người kiểm tra độc lập (27-28/12) chạy lại chỉ được 25% cho `studytask_api.py`, 29% tổng cộng, và đếm được 3.070 dòng lệnh. Kho mã không có `.coveragerc`, không có lệnh đo.
- CI chưa đo độ phủ và chưa chạy `test_webpush.py`.

## Nguyên nhân

Kiểm thử API chạy máy chủ ở **tiến trình con** rồi tắt bằng `terminate()`. Mặc định coverage chỉ ghi số liệu khi tiến trình tự kết thúc. Tiến trình bị tắt giữa chừng thì mất hết số liệu của phần xử lý yêu cầu, chỉ còn phần nạp mô-đun và các lệnh như `create-user`. Đặt `COVERAGE_PROCESS_START` là chưa đủ: cần thêm `sigterm = true`.

Chạy đối chứng trên cùng mã, cùng máy, cùng 37 tệp kiểm thử (đều đạt):

| Cách đo | `studytask_api.py` | Tổng cộng |
|---|---|---|
| Chỉ có `COVERAGE_PROCESS_START`, không ghi số liệu khi API bị tắt | 722/2.872 = 25,14% | 893/3.070 = 29,09% |
| Có ghi số liệu khi API bị tắt (`do_phu.py`) | 2.588/2.872 = 90,11% | 2.779/3.070 = 90,52% |

Dòng đầu trùng với số của người kiểm tra.

**Con số cũ 90,95% (2.963/3.258) không dùng nữa.** Mẫu số 3.258 không khớp với mã: `server/` có 3.070 dòng lệnh, đếm bằng coverage 7.6.12, 7.10.7 và 7.18.1 đều như nhau. Chưa tìm được 3.258 lấy từ đâu.

## Cách sửa

| Tệp | Nội dung |
|---|---|
| `.coveragerc` | Phạm vi đo `server/`, `parallel`, `sigterm` |
| `tests/server/do_phu.py` | Một lệnh: chạy mọi `tests/server/test_*`, gộp số liệu, in bảng, ghi `do-phu/` |
| `tests/server/do_phu/sitecustomize.py` | Bật coverage trong tiến trình con. Windows không có SIGTERM nên báo cho API tự ghi số liệu rồi thoát |
| `tests/server/do_phu/requirements.txt` | Cố định `coverage==7.10.7` |
| `package.json` | `npm run test:coverage` cho logic giao diện |
| `.github/workflows/ci.yml` | Bước `test_webpush.py` trong `server-tests`; job `do-phu` |
| `tests/server/test_submit.sh` | Đợi API tắt hẳn rồi mới kết thúc, để số liệu kịp ghi |
| `tests/server/test_theses.py` | Trên Windows, API từ chối tệp quá 10 MB có thể ngắt kết nối lúc đang đọc phản hồi: coi là 413 như chỗ gửi |

`do_phu.py` dừng với thông báo rõ, không đưa ra con số sai, khi:

- không đo được tiến trình con (ví dụ Python bản nhúng trên Windows);
- cổng của kiểm thử đang bị chương trình khác giữ, thường là API còn sót của lần chạy trước.

## Cách chạy lại

Cần Python 3.12 bản đầy đủ và Node.js 24, tại thư mục gốc của kho mã:

```bash
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -r tests/server/do_phu/requirements.txt
python tests/server/do_phu.py                      # API, khoảng 2 phút; xem từng dòng ở do-phu/html/index.html
npm ci && npm run test:coverage                    # logic giao diện
```

Không cần chạy trên máy: mở lần chạy CI bất kỳ, job `do-phu`, phần tóm tắt có bảng độ phủ và tệp tải về `do-phu`.

## Kết quả

Đo ngày 29/12/2026 trên Windows, Python 3.12.10, Node 26.13:

| Phần | Độ phủ dòng | Ghi chú |
|---|---|---|
| API máy chủ | 90,52% (2.779/3.070) | 37/37 tệp đạt, gồm `test_webpush.py` |
| Logic giao diện | 78,25% (nhánh 87,15%, hàm 80,49%) | 322/322 ca đạt; bằng số đã báo ở tuần 12 |

CI báo lỗi khi API dưới 85% hoặc logic dưới 75%.

## Giới hạn

- Trên Windows bỏ qua `test_submit.sh`, `test_backup_library.sh` (cần Linux), nên số trên CI có thể khác một ít. Số chính thức là số của CI.
- Số dòng đã chạy có thể lệch vài dòng giữa các lần, do các nhánh phụ thuộc thời điểm (luồng nền, kết nối bị ngắt).
- `test_backup_library.sh` không chạy trên macOS (`df --block-size` chỉ có trên Linux).
- 78,25% chỉ tính các tệp được kiểm thử nạp, không phải toàn bộ giao diện.
- Job `do-phu` chưa chạy trên GitHub tại thời điểm viết; bổ sung link lần chạy sau khi mở PR.
