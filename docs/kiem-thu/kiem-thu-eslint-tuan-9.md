# Kiểm thử bước 1: đưa ESLint vào CI ([D3] mục 9, tuần 9)

Người thực hiện: Trương Thanh Vui (có dùng Claude Code). Ngày: 01/12/2026. Nền so sánh: `master` tại `f2cd5ce` (sau PR 101).

Thứ tự theo kế hoạch tuần 9: ESLint vào CI trước; Vite và JSX chỉ bật khi bước này đạt (PR riêng, để lùi được riêng).

## 1. Thay đổi

| Tệp | Nội dung |
|---|---|
| `eslint.config.js` (mới) | Bộ luật `eslint:recommended`, `react-hooks/rules-of-hooks` (lỗi), `react-hooks/exhaustive-deps` (cảnh báo). Biến không dùng chỉ cảnh báo; `catch {}` rỗng được phép; bỏ qua ký tự BOM trong biểu thức chính quy |
| `package.json`, `package-lock.json` | Thêm `npm run lint`; thêm `eslint`, `@eslint/js`, `eslint-plugin-react-hooks`, `globals`; ghi phiên bản Node yêu cầu (20.19+, 22.13+ hoặc 24+) |
| `.github/workflows/ci.yml` | Job `test` chạy `npm run lint` ngay sau `npm ci`, nên kiểm tra bắt buộc `test` bao gồm cả lint |
| `app.js` | 2 chỗ ném lại lỗi nay kèm `{ cause: e }`; câu báo lỗi giữ nguyên |
| `components/GradeBook.js` | Đổi tên hàm `useBadge` thành `countBadge`: không phải hook nhưng tên `use…` làm luật hook báo lỗi |
| `README.md` | Thêm lệnh lint, phiên bản Node |

Bước này không đổi cách chạy hay cách triển khai giao diện.

## 2. Kết quả chạy trên máy (Windows, Node 26.13.0, Python 3.12.10)

| Lệnh | Trước khi sửa | Sau khi sửa |
|---|---|---|
| `npm ci` | – | cài được từ lockfile |
| `npm run lint` | lần chạy đầu: 8 lỗi, 42 cảnh báo | **0 lỗi**, 42 cảnh báo, mã thoát 0 |
| `npm run test:logic` | 202/202 | **202/202** |
| Các bộ test máy chủ liệt kê trong `ci.yml` | 25/26 đạt | thư mục `server/`, `tests/server/` không đổi ở bước này |
| `npm run test:rules` | không chạy được | **không chạy được**: máy không có Java |

Bộ không đạt là `tests/server/test_backup_library.sh`: báo `cần rsync để chạy kiểm thử này` (máy Windows không có `rsync`), đạt hay không phải xem trên CI.

Kiểm tra cổng lint có chặn lỗi thật: đưa một đoạn mã dùng biến chưa khai báo và gọi hook trong `if` vào `npx eslint --stdin` → 2 lỗi (`no-undef`, `react-hooks/rules-of-hooks`), mã thoát 1.

## 3. Cảnh báo còn lại (chưa sửa)

42 cảnh báo là biến không dùng và thiếu phụ thuộc của hook (`exhaustive-deps`). Không sửa hàng loạt vì sửa phụ thuộc của hook có thể đổi hành vi; xử lý dần khi sửa tới tệp đó. Cảnh báo không làm CI đỏ.

## 4. Chưa kiểm chứng

Cập nhật 03/12/2026, sau khi [PR103] đã gộp (01/12):

| Mục chưa kiểm chứng khi viết (01/12) | Hiện nay |
|---|---|
| CI trên GitHub (`test`, `server-tests`, `PR guard`) chưa chạy vì nhánh chưa đẩy | **Đã chạy, cả ba xanh** trên [PR103] (kết quả check của GitHub) |
| Chạy trên Node 24 như CI | **Đã chạy trên CI** (job dùng Node 24) |
| `npm run test:rules` (cần Java) | **Đã chạy trên CI** (`npm run test:rules` nằm trong job `test`, xanh). Vẫn không chạy được trên máy Windows của người làm |
| `test_backup_library.sh` (cần `rsync`) | **Đã chạy trên CI** (nằm trong job `server-tests`, xanh) |

Còn lại: 42 cảnh báo chưa sửa (mục 3).

[PR103]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/103
