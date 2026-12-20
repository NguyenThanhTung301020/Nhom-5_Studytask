# Quy ước mã nguồn

Ghi lại cách viết đang dùng trong repo (tính đến 20/12/2026). Quy ước nhánh, PR và gộp ở [quy ước 01](01-quy-uoc-pull-request-va-gop-nhanh.md).

## 1. Chung

- Kết thúc dòng LF trong repo (`.gitattributes`).
- Giao diện, thông báo lỗi và chú thích viết tiếng Việt có dấu; tên biến, hàm, tệp bằng tiếng Anh.
- Chú thích giải thích **lý do** (ràng buộc, lỗi đã gặp), không lặp lại mã.
- Không đưa mật khẩu, khóa, dữ liệu cá nhân, bản sao lưu lên repo (repo công khai).

## 2. JavaScript (giao diện)

- Mô-đun ES (`import`/`export`), React dạng hàm với hook.
- Đa số tệp `.js` dùng `React.createElement` gọi tắt là `h`; tệp `.jsx` dùng JSX. Sửa tệp nào theo kiểu của tệp đó.
- Thành phần: `components/TenThanhPhan.js`; trang: `pages/TenTrang.js`; hàm dùng chung không phụ thuộc giao diện: `utils/tenHam.js`, có ca trong `tests/logic.test.mjs`.
- Liên kết do người dùng nhập phải qua kiểm tra `http(s)` (`utils/sanitize.js`) trước khi đưa vào `href`.
- `npm run lint` phải không lỗi. Tắt luật tại dòng (`eslint-disable`) phải kèm lý do.

## 3. Python (máy chủ, script)

- Máy chủ `server/studytask_api.py` chỉ dùng thư viện chuẩn.
- Phân quyền tập trung ở `can()`; collection lạ bị từ chối. Máy chủ kiểm tra lại mọi ràng buộc, không tin giao diện.
- Lỗi trả về bằng `ApiError(status, mã, thông báo tiếng Việt)`.
- Truy vấn SQL dùng tham số `?`, không ghép chuỗi dữ liệu người dùng.

## 4. Kiểm thử

- Sửa quyền hoặc quy tắc ở máy chủ: thêm ca trong `tests/server/test_*.py` và thêm bước vào `.github/workflows/ci.yml`.
- Luồng chính trên trình duyệt: `tests/e2e/` (Playwright).

## 5. Commit

- Dạng `loại: nội dung` (`feat`, `fix`, `docs`, `chore`, `test`, `ci`); commit có AI tham gia thêm nhãn `[AI]` ở đầu.
- Mỗi lỗi sửa có biên bản trong `docs/sua-loi/`.
