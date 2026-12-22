# Phân tích tĩnh mã nguồn và quét secret (việc 12 tuần 12)

Người thực hiện: Trương Thanh Vui. Ngày: 20/12/2026. Công cụ AI: Claude Code (`claude-sonnet-5-5`). Mã được kiểm tra: `origin/master` (`b55d9c7`, sau khi gộp PR 184, 185, 186); chạy lại cùng ngày, thay cho số liệu trước đó ở `ad06e2c`.

## 1. ESLint

Cấu hình `eslint.config.js` (luật khuyến nghị của ESLint và `react-hooks`), chạy trong CI ở job `test`.

| Phiên bản | Tệp kiểm tra | Lỗi | Cảnh báo | Chỗ tắt luật có chủ ý |
|---|---|---|---|---|
| 10.16.0 | 106 | **0** | **0** | 21 |

Lệnh: `npm run lint`. Phạm vi không gồm `reset-worker/`, `docs/`, `dist/`.

## 2. Python

54 tệp trong `server/`, `scripts/`, `tests/` phân tích cú pháp được. **Chưa chạy công cụ phân tích tĩnh cho Python** (không có `ruff`, `pyflakes` trên máy và CI); đây là hạn chế.

## 3. Thư viện phụ thuộc (`npm audit`)

- Gói chạy thật (`npm audit --omit=dev`): **0** lỗ hổng.
- Tính cả gói phát triển: 2 (`cross-spawn` mức critical, `zod` mức high), đều là phụ thuộc gián tiếp của công cụ phát triển, không nằm trong bản dựng gửi lên máy chủ. Chưa nâng cấp.

## 4. Quét secret

Công cụ: [`scripts/quet_secret.py`](../../scripts/quet_secret.py) (biểu thức chính quy trên mọi dòng được thêm trong toàn bộ lịch sử, 567 commit ở mọi nhánh trên máy, bỏ `package-lock.json`). Chưa dùng công cụ chuyên dụng như gitleaks, nên có thể sót loại khóa không nằm trong mẫu.

| Loại | Kết quả | Đánh giá |
|---|---|---|
| Khóa riêng PEM, token GitHub, AWS, Slack, khóa OpenAI/Anthropic, JWT/token tunnel, URL chứa mật khẩu | 0 | |
| Google/Firebase API key | 1 (`utils/firebase.js`, commit `3ae6c68`, chỉ còn trong lịch sử) | Khóa web của Firebase được thiết kế để nằm ở trình duyệt; project đã xóa hẳn ([biên bản gỡ Firebase](../van-hanh/02-bien-ban-go-firebase-sutdytask.md)) |
| Gán mật khẩu/khóa dạng chữ | 47 | Qua tên tệp: dữ liệu của ca kiểm thử (`tests/`, `reset-worker/test/`), tài khoản demo ngoại tuyến (`utils/constants.js`), khóa giả cho Emulator (`utils/firebase.js`, `demo-…`), 1 dòng giao diện hiển thị dấu che `••••••` ở `components/AccountManager.js` (không phải mật khẩu). Chưa rà từng dòng |

Theo tên tệp, không có tệp `.env`, `mail.json`, khóa, cơ sở dữ liệu hay danh sách tài khoản nào từng được commit (các tệp `.csv` trong lịch sử là mẫu nhập lớp, dữ liệu xuất thử và số đo).

Phạm vi quét là mã nguồn; không gồm cấu hình và tài khoản trên máy chủ.
