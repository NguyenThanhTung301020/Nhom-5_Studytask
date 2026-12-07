# Kiểm thử đầu-cuối bằng Playwright ([D3] mục 13, việc 1 tuần 10)

Người thực hiện: Trần Đức Tùng (có dùng Claude Code). Ngày: 07/12/2026. Nền so sánh: `master` sau PR 134.

Mục tiêu: chạy thử 3 luồng chính trên **bản dựng thật** (`npm run build` + `vite preview`), nói chuyện với **API Python thật** (`server/studytask_api.py`), bằng trình duyệt Chromium. Trước đây chỉ có kiểm thử logic (`test:logic`) và kiểm thử máy chủ (`server-tests`), chưa có kiểm thử đi qua giao diện.

## 1. Thay đổi

| Tệp | Nội dung |
|---|---|
| `package.json`, `package-lock.json` | Thêm `@playwright/test`; thêm lệnh `npm run test:e2e` |
| `playwright.config.mjs` (mới) | Tự bật 2 máy chủ trước khi chạy: API tạm (cổng 8787) và `npm run preview` (cổng 4173); chạy trên Chromium; báo cáo `list` trên CI, `html` khi chạy trên máy |
| `tests/e2e/api_e2e.py` (mới) | Tạo thư mục dữ liệu tạm, tạo tài khoản và dữ liệu mẫu qua API, dừng thì xóa thư mục tạm. Không đụng dữ liệu thật |
| `tests/e2e/global-setup.mjs` (mới) | Chờ dữ liệu mẫu sẵn sàng (đã có đề trắc nghiệm) rồi mới chạy test |
| `tests/e2e/luong-chinh.spec.mjs` (mới) | 3 ca kiểm thử (mục 3) |
| `.github/workflows/ci.yml` | Thêm job `e2e`: cài Chromium, build, chạy `npm run test:e2e` |
| `eslint.config.js` | Cho tệp `*.config.mjs` dùng biến của Node (`process`) |
| `.gitignore` | Bỏ qua `test-results/`, `playwright-report/` |

Không sửa mã giao diện hay máy chủ.

## 2. Dữ liệu mẫu (do `api_e2e.py` tạo mỗi lần chạy)

| Loại | Nội dung |
|---|---|
| Tài khoản | `ad01` (quản trị), `gv01` (giáo viên), `sv01` (sinh viên), mật khẩu thử nghiệm chỉ dùng trong thư mục tạm |
| Môn học | `E2E01` – Toán E2E, giáo viên và sinh viên được phân vào môn |
| Bài tập | "Bài tập E2E" (id 7), hạn 31/12/2099, cho nộp, chỉ nhận `.pdf` |
| Trắc nghiệm | "Đề E2E", 1 câu một đáp án, đáp án đúng là B. Giáo viên tạo bản nháp rồi mở đề; đáp án lưu riêng phía máy chủ |

## 3. Các ca kiểm thử

| # | Ca | Các bước | Mong đợi | Kết quả |
|---|---|---|---|---|
| 1 | Đăng nhập | Nhập sai mật khẩu → nhập đúng mật khẩu | Sai: máy chủ trả 401, vẫn ở trang đăng nhập. Đúng: vào trang chính, thấy menu "Môn học" | **Đạt** |
| 2 | Nộp bài PDF | Môn học → Bài tập → Xem chi tiết → chọn tệp `.pdf` → Nộp bài | Tệp tải lên (`POST /api/upload` 200), danh sách ghi "Đã nộp bài" | **Đạt** |
| 3 | Trắc nghiệm | Trắc nghiệm → Làm bài → chọn B → Nộp bài | Máy chủ chấm (`POST /api/quiz/1/submit` 200), hiện "Đúng 1/1 câu", 10/10 | **Đạt** |

## 4. Kết quả chạy trên máy (Windows, Node 24.22.1, Python 3.13.1, Playwright 1.65.2)

| Lệnh | Kết quả |
|---|---|
| `npm run test:e2e` | **3 passed** |
| `npm run lint` | 0 lỗi, 1 cảnh báo có từ trước (`tests/firestore.rules.deep.test.mjs`) |

## 5. Lỗi gặp khi làm và cách sửa

| Lỗi | Nguyên nhân | Cách sửa |
|---|---|---|
| API tạm thoát ngay, báo `UnicodeEncodeError` | Trên Windows, Python in tiếng Việt ra terminal bằng bảng mã cp1252 | Chạy API với `PYTHONIOENCODING=utf-8` trong `api_e2e.py` |
| Cả 3 ca hỏng, báo thiếu `chrome-headless-shell.exe` | Chưa tải trình duyệt của Playwright | `npx playwright install chromium` |
| Ca nộp bài hết thời gian chờ | Viết test theo giả định tên bài hiện ngay; thực tế phải bấm "Bài tập" rồi "Xem chi tiết" | Viết lại các bước theo giao diện thật; chờ nút "Nộp bài" bật (chỉ bật khi tải tệp xong) |
| Ca trắc nghiệm báo khớp 3 phần tử | Điều kiện `10` hoặc `1/1` khớp cả ngày "31/12" và "Đã trả lời: 1/1" | Kiểm tra dòng "Đúng 1/1 câu" |
| Lint báo `'process' is not defined` ở `playwright.config.mjs` | Cấu hình ESLint chỉ cho `*.config.js` dùng biến Node | Thêm `*.config.mjs` |

Ghi chú: chức năng nộp bài và chấm trắc nghiệm không có lỗi; các lỗi trên đều nằm ở phần viết test hoặc môi trường chạy.

## 6. Cách chạy

```
npm run build
npm run test:e2e
```

Lần đầu trên máy mới cần `npx playwright install chromium`. Báo cáo HTML mở bằng `npx playwright show-report`.

## 7. Chưa kiểm chứng

| Mục chưa kiểm chứng khi viết | Hiện nay |
|---|---|
| Job `e2e` trên GitHub (Ubuntu, Node 24, Python 3.12) | **Đã chạy, xanh** trên [PR135] (kết quả check của GitHub) |
| Chạy trên trình duyệt khác (Firefox, Safari) | Chưa làm, hiện chỉ Chromium |

[PR135]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/135

Minh chứng: [báo cáo Playwright 3 ca đạt](anh/e2e-playwright/3-ca-dat.png).