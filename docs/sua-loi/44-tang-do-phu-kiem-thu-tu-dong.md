# 44. Tăng độ phủ bằng kiểm thử tự động, đo độ phủ toàn bộ giao diện

Tiếp theo việc 4 tuần 13 ([biên bản 43](43-do-phu-tai-hien-duoc.md)), người thực hiện: Trương Thanh Vui (24TX810021).

Nhánh `feat/tuan13-tang-do-phu`, cắt từ `origin/master` `edfbcce` (sau PR #202).

## Phạm vi

- **Chỉ kiểm thử tự động**, chạy trên trình duyệt máy tính (Chromium) với API và dữ liệu tạm. **Không yêu cầu thử lại trên điện thoại.** Kết quả ở đây không thay cho các lần thử trên điện thoại đã ghi ở biên bản trước và cũng không nói gì về điện thoại.
- Không đổi mã chạy của trang web và API, nên không cần cài lại máy chủ.
- Không phát sinh việc làm tay: mọi kiểm thử và phép đo chạy trong CI ở mỗi PR.

## Vấn đề ban đầu

- Độ phủ giao diện trước đây chỉ tính các tệp được kiểm thử logic nạp. Các tệp không kiểm thử nào nạp không có trong mẫu số, nên con số không nói được phần còn lại của giao diện đã được chạy hay chưa.
- Kiểm thử đầu cuối (Playwright) chỉ có 3 luồng chính và không được tính vào độ phủ.
- API: đổi mật khẩu, gửi email qua SMTP, lệnh quản trị và nhiều nhánh từ chối dữ liệu sai chưa có kiểm thử.

## Kết quả

| Phần đo | Trước | Sau |
|---|---|---|
| API máy chủ (`server/`, dòng lệnh) | 2.781/3.070 = 90,59% | 2.899/3.070 = **94,43%** (39/39 tệp kiểm thử đạt) |
| Toàn bộ giao diện, 93 tệp, gộp logic và Playwright (dòng) | chưa đo; riêng kiểm thử logic là 3.775/15.314 = 24,65% | 14.429/15.314 = **94,22%** (322 kiểm thử logic và 38 ca Playwright đạt) |

Đo trên Windows, Python 3.12, Node 26, Chrome. Trên Windows `test_submit.sh` không chạy, nên phần API ở CI (Linux) có thể nhỉnh hơn.

**Độ phủ là "dòng đã chạy qua", không phải "đã kiểm tra đúng".** Phần giao diện có hai loại ca:

- `luong-nghiep-vu`, `luong-chinh`, `luong-giao-vien`: có kiểm tra kết quả của từng thao tác.
- `mo-moi-trang`: mở mọi trang của 5 vai trò, bấm các nút không ghi dữ liệu và chỉ kiểm tra trang không báo lỗi JavaScript. Loại ca này nâng độ phủ nhiều nhưng không chứng minh số liệu trên trang đúng.

## Cách làm

| Tệp | Nội dung |
|---|---|
| `tests/do_phu_giao_dien.mjs`, `npm run test:coverage:ui` | Chạy kiểm thử logic và Playwright, gộp theo dòng trên mọi tệp giao diện, kể cả tệp chưa kiểm thử nào nạp. In các dòng chưa chạy của từng tệp vào `do-phu/giao-dien.txt` |
| `tests/e2e/do-phu.mjs` | Bật đo độ phủ của Chromium khi `DO_PHU=1`; chạy thường thì không khác bản gốc |
| `tests/e2e/luong-nghiep-vu.spec.mjs` | 18 luồng: tài khoản, mật khẩu, phân công, chương trình đào tạo, xét tốt nghiệp, thi trực tuyến, soạn đề, học phí, liên hệ, tin tức, ôn thi, theo dõi lớp, nhập lớp, dọn dữ liệu cũ, đăng xuất |
| `tests/e2e/mo-moi-trang.spec.mjs` | 14 ca mở mọi trang của Sinh viên, Giáo viên, Phòng Đào tạo, Phòng Tài chính, Admin |
| `tests/e2e/api_e2e.py` | Thêm dữ liệu mẫu cho các luồng trên. Nới hàng đợi kết nối của API tạm vì trên Windows nhiều trang mở cùng lúc bị từ chối (502) |
| `tests/server/test_account_mail_cli.py` | Đổi mật khẩu, email qua máy chủ SMTP giả có STARTTLS, giới hạn số lần thử, ngắt kết nối SSE, lệnh quản trị |
| `tests/server/test_bad_data.py` | Bảng dữ liệu sai: mỗi ca bị từ chối đúng mã, không có mã 500. Tỉ lệ điểm tự động của máy chủ trùng giao diện ở 156 trường hợp |
| `.github/workflows/ci.yml` | Hai bước mới trong `server-tests`; job `do-phu` đo thêm giao diện. Mức sàn: API 85% → 92%, giao diện 90% (mới), logic giữ 75% |

### Lỗi của chính phép đo, đã sửa trước khi lấy số

- Vite biên dịch lại cả tệp `.js` (`app.js` 802 dòng thành 1.257 dòng). Bản đo đầu chỉ đổi số dòng về mã gốc cho `.jsx`, nên tính sai dòng. Nay mọi tệp đều đổi qua source map; tệp nào khác mã nguồn mà không có source map thì dừng, không ra số.
- Chromium bỏ số đo của lần tải trước khi trang tải lại. Nay chốt số đo trước mỗi lần tải lại.
- Đối chứng: trước khi có ca đăng xuất, `handleLogout` (`app.js` 261–275) nằm trong danh sách chưa chạy; thêm ca đó thì ra khỏi danh sách.

## Lỗi có sẵn phát hiện được khi viết kiểm thử

Cập nhật 30/12/2026: lỗi 1–3 đã sửa ở PR #203 ([biên bản 45](45-khong-ghi-de-du-lieu-khi-tai-trang.md)), đã gộp vào nhánh này và cài lên máy chủ cùng ngày. Lỗi 4 chưa sửa, ghi nhận là hạn chế.

1. **Có thể mất dữ liệu cá nhân.** `loadAppData` trong `app.js`: nếu lần đọc `userData/{uid}` lỗi (đã giả lập 502), trang coi như tài khoản chưa có dữ liệu và ghi giá trị mặc định lên máy chủ. Trong phép thử, thư viện và danh bạ của tài khoản về rỗng, hồ sơ và bài nộp bị ghi đè.
2. **Ghi ngược dữ liệu dùng chung khi đăng nhập.** Admin vừa đăng nhập, trang gửi lại cả 9 danh sách vừa đọc. Nếu người khác vừa sửa thì có thể bị ghi đè; mới thấy các yêu cầu ghi, chưa tái hiện được mất dữ liệu.
3. **Giáo viên được phân công đăng tin phải tải lại trang mới thấy nút "Đăng tin".** `components/Login.js` dòng 69 không truyền `postScopes`.
4. **Gửi email không kiểm tra chứng chỉ của máy chủ SMTP.** `starttls()` được gọi không kèm ngữ cảnh kiểm tra: máy chủ giả dùng chứng chỉ tự ký vẫn nhận được mật khẩu hộp thư. Kiểm thử đã đặt sẵn để vẫn đúng khi sửa lỗi này.

## Phần chưa phủ

- Giao diện: chế độ demo khi không có máy chủ, liên kết email khi máy chủ đã cấu hình SMTP, đăng ký thông báo đẩy, lịch ở vài chế độ xem. Danh sách dòng ở `do-phu/giao-dien.txt`.
- API: phần lớn là nhánh xử lý sự cố hiếm gặp. Xem `do-phu/html/index.html`.

## Cách chạy lại

```bash
npm ci && npx playwright install chromium          # một lần
npm run test:coverage:ui                           # toàn bộ giao diện, khoảng 2 phút
python -m pip install -r tests/server/do_phu/requirements.txt
python tests/server/do_phu.py                      # API, khoảng 2 phút
```

Máy đã có Chrome và không muốn tải Chromium: đặt biến môi trường `PW_CHANNEL=chrome`.
