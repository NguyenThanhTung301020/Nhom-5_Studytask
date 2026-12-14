# Kiểm thử đầu-cuối bằng Playwright ([D3] mục 13, việc 1 tuần 10, việc 3 tuần 11)

Người thực hiện: Trần Đức Tùng (có dùng Claude Code). Ngày: 07/12/2026; bổ sung luồng giáo viên 14/12/2026. Nền so sánh: `master` sau PR 134; bổ sung trên `master` sau PR 151.

Mục tiêu: chạy thử 4 luồng chính (3 luồng sinh viên từ tuần 10, luồng giáo viên thêm ở tuần 11) trên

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
| `tests/e2e/luong-giao-vien.spec.mjs` (mới, tuần 11) | 1 ca luồng giáo viên: giao bài tập, nhập điểm theo lớp, sinh viên xem được điểm (mục 3, ca 4) |
| `tests/e2e/api_e2e.py` (sửa, tuần 11) | Thêm môn 2 "Lý E2E" và tài khoản `sv02` riêng cho ca 4; `gv01` dạy cả môn 1 và 2 |

Không sửa mã giao diện hay máy chủ.

## 2. Dữ liệu mẫu (do `api_e2e.py` tạo mỗi lần chạy)

| Loại | Nội dung |
|---|---|
| Tài khoản | `ad01` (quản trị), `gv01` (giáo viên, dạy môn 1 và 2), `sv01` (sinh viên môn 1), `sv02` (sinh viên môn 2, chỉ dùng cho ca 4); mật khẩu thử nghiệm chỉ dùng trong thư mục tạm |
| Môn học | `E2E01` – Toán E2E (ca 1–3); `E2E02` – Lý E2E, 3 tín chỉ (ca 4). Ca 4 dùng môn và sinh viên riêng vì các tệp kiểm thử có thể chạy song song trên cùng máy chủ tạm: bài tập giáo viên giao ở môn 1 sẽ làm ca nộp bài mở nhầm bài |
| Bài tập | "Bài tập E2E" (id 7), hạn 31/12/2099, cho nộp, chỉ nhận `.pdf` |
| Trắc nghiệm | "Đề E2E", 1 câu một đáp án, đáp án đúng là B. Giáo viên tạo bản nháp rồi mở đề; đáp án lưu riêng phía máy chủ |

## 3. Các ca kiểm thử

| # | Ca | Các bước | Mong đợi | Kết quả |
|---|---|---|---|---|
| 1 | Đăng nhập | Nhập sai mật khẩu → nhập đúng mật khẩu | Sai: máy chủ trả 401, vẫn ở trang đăng nhập. Đúng: vào trang chính, thấy menu "Môn học" | **Đạt** |
| 2 | Nộp bài PDF | Môn học → Bài tập → Xem chi tiết → chọn tệp `.pdf` → Nộp bài | Tệp tải lên (`POST /api/upload` 200), danh sách ghi "Đã nộp bài" | **Đạt** |
| 3 | Trắc nghiệm | Trắc nghiệm → Làm bài → chọn B → Nộp bài | Máy chủ chấm (`POST /api/quiz/1/submit` 200), hiện "Đúng 1/1 câu", 10/10 | **Đạt** |
| 4 | Luồng giáo viên | Giáo viên: Môn học → thẻ Lý E2E → Bài tập → Giao bài tập mới (tiêu đề, hạn nộp) → Giao bài; Quản lý lớp học → Bảng điểm & Chấm điểm → chọn học phần Lý E2E → nhập 8 vào mọi cột của `sv02` → Lưu điểm. Sinh viên `sv02`: Bảng điểm | Bài tập mới hiện trong thẻ môn; lưu điểm xong (`PUT /api/doc/sharedData/global` 200); sinh viên thấy Lý E2E điểm 8,0 (B+), tích lũy 3 tín chỉ | **Đạt** |

## 4. Kết quả chạy trên máy (Windows, Node 24.22.1, Python 3.13.1, Playwright 1.65.2)

| Lệnh | Kết quả |
|---|---|
| `npm run test:e2e` (tuần 10) | **3 passed** |
| `npm run test:e2e` (tuần 11, thêm ca 4) | **4 passed** |
| `npm run lint` | 0 lỗi, 0 cảnh báo (cảnh báo cũ ở `tests/firestore.rules.deep.test.mjs` đã hết khi bỏ kiểm thử rules ở việc 2 tuần 10) |

## 5. Lỗi gặp khi làm và cách sửa

| Lỗi | Nguyên nhân | Cách sửa |
|---|---|---|
| API tạm thoát ngay, báo `UnicodeEncodeError` | Trên Windows, Python in tiếng Việt ra terminal bằng bảng mã cp1252 | Chạy API với `PYTHONIOENCODING=utf-8` trong `api_e2e.py` |
| Cả 3 ca hỏng, báo thiếu `chrome-headless-shell.exe` | Chưa tải trình duyệt của Playwright | `npx playwright install chromium` |
| Ca nộp bài hết thời gian chờ | Viết test theo giả định tên bài hiện ngay; thực tế phải bấm "Bài tập" rồi "Xem chi tiết" | Viết lại các bước theo giao diện thật; chờ nút "Nộp bài" bật (chỉ bật khi tải tệp xong) |
| Ca trắc nghiệm báo khớp 3 phần tử | Điều kiện `10` hoặc `1/1` khớp cả ngày "31/12" và "Đã trả lời: 1/1" | Kiểm tra dòng "Đúng 1/1 câu" |
| Lint báo `'process' is not defined` ở `playwright.config.mjs` | Cấu hình ESLint chỉ cho `*.config.js` dùng biến Node | Thêm `*.config.mjs` |
| Tuần 11: API tạm thoát ngay, báo `ValueError: too many values to unpack` | Thêm danh sách môn vào bộ dữ liệu tài khoản nhưng vòng lặp vẫn nhận 2 biến | Sửa vòng lặp thành `for u, role, subs in ...` |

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
| Job `e2e` trên GitHub với ca 4 (tuần 11) | **Đã chạy, xanh** trên [PR154] (kết quả check của GitHub) |

Minh chứng: [báo cáo Playwright 3 ca đạt (tuần 10)](anh/e2e-playwright/3-ca-dat.png); [báo cáo Playwright 4 ca đạt (tuần 11)](anh/e2e-playwright/4-ca-dat.jpg).

[PR135]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/135

[PR154]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/154