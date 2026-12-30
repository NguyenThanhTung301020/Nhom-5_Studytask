# StudyTask

Website quản lý deadline học tập cho sinh viên. Đề tài tiểu luận nhóm 5, GVHD: TS. Huỳnh Xuân Phụng.

- Bản đang vận hành: https://sutdytask.io.vn (máy chủ riêng của nhóm qua Cloudflare Tunnel). **Từ 03/11/2026 không còn dùng Firebase**: xem [docs/thiet-ke/06-chuyen-firebase-sang-may-chu-rieng.md](docs/thiet-ke/06-chuyen-firebase-sang-may-chu-rieng.md)
- Thành viên: Nguyễn Thanh Tùng (24TX810027), Trần Đức Tùng (24TX810026), Trương Thanh Vui (24TX810021)

## Công nghệ

- Front-end: React 18 (gói npm), dựng bằng Vite; JSX đã bật, đang chuyển dần (tệp `.jsx`; phần còn lại viết bằng `createElement`); ESLint. Bootstrap 5 và Chart.js nạp qua CDN
- Back-end: API Python (`server/studytask_api.py`, chỉ thư viện chuẩn) + SQLite; nginx + Cloudflare Tunnel. Phân quyền trong hàm `can()` (chuyển từ `firestore.rules` cũ; file này đã bỏ ở tuần 10)
- Công cụ dev/kiểm thử: Python 3 (`tests/server/`), Playwright (`tests/e2e/`), `node --test` (`tests/*.test.mjs`)

## Cấu trúc thư mục

```
index.html, app.js, style.css   Trang gốc và component App
main.jsx, vite.config.js        Điểm vào và cấu hình Vite; `npm run build` tạo dist/ (bản đưa lên máy chủ, không commit)
eslint.config.js                Cấu hình ESLint
components/                     Thành phần dùng chung (Navbar, Login, AccountManager, ...)
pages/                          Các trang (Dashboard, Profile, Quiz, Admin, ...)
utils/                          firebase.js (giữ tên cũ, nay gọi API /api của máy chủ), chat.js (chat realtime),
                                store.js (đọc/ghi dữ liệu), grading.js (quy chế điểm), tuition.js (học phí),
                                curriculum.js (CTĐT), constants.js, helpers.js
server/                         API Python thay Firebase (studytask_api.py) và hướng dẫn chạy
deploy/                         Triển khai: deploy.sh, cấu hình nginx, dịch vụ systemd, server-report.sh
tests/                          Kiểm thử logic (Node), đầu cuối (tests/e2e/, Playwright) và máy chủ (tests/server/, Python)
scripts/seed_curriculum.py      Sinh dữ liệu kiểm tải (môn, lịch, tài liệu, trắc nghiệm, GV/SV theo học kỳ) từ khung đào tạo
scripts/loadtest_studytask.py   Kiểm tải API và báo cáo dung lượng/ghi đĩa của máy chủ
                                (hướng dẫn: docs/van-hanh/10-du-lieu-kiem-tai-tu-khung-dao-tao.md)
reset-worker/                   Bản thử Cloudflare Worker (đặt lại mật khẩu)
_headers                        Header bảo mật và cache cho Cloudflare
docs/                           Báo cáo tuần, nhật ký AI, phân tích, thiết kế, sửa lỗi
```

## Chạy ứng dụng trên máy local

Giao diện gọi API của máy chủ (`/api`). Chạy đủ hệ thống trên máy cần API Python ([server/README.md](server/README.md)) và Vite; `npm run dev` tự chuyển `/api` tới cổng 8787.

### Yêu cầu

- Node.js 20.19, 22.13 hoặc 24 trở lên (ESLint 10 yêu cầu; CI dùng Node 24)
- Python 3 (chạy API và `tests/server/`; CI dùng Python 3.12)

### Các bước

```bash
npm install                                   # lần đầu: cài React, Vite, ESLint, Playwright
python server/studytask_api.py serve          # cửa sổ 1: API tại 127.0.0.1:8787 (tạo tài khoản: xem server/README.md)
npm run dev                                   # cửa sổ 2: giao diện tại http://127.0.0.1:5500
```

Chỉ muốn xem giao diện, không cần API: `npm run serve` rồi mở `http://127.0.0.1:5500/?offline=1` (đăng nhập bằng tài khoản demo cục bộ trong `utils/constants.js`, `DEMO_ACCOUNTS`).

### Dựng bản chạy trên máy chủ

```bash
npm run build               # tạo dist/
npm run preview             # xem thử dist/ tại http://127.0.0.1:4173
```

`npm run dev` và `npm run preview` chuyển `/api` tới API Python ở cổng 8787 (nếu đang chạy theo [server/README.md](server/README.md)); `/uploads/` vẫn cần nginx.

### Kiểm thử

```bash
npm run lint                # ESLint (cấu hình: eslint.config.js); lỗi thì CI đỏ, cảnh báo thì không
npm run test:logic          # tính điểm, học phí, chương trình đào tạo
npm run test:e2e            # Playwright: tự bật API tạm + vite preview, chạy các luồng của 5 vai trò và mở mọi trang trên Chromium (cần build trước)
```

Đo độ phủ (cách đo, kết quả: [43-do-phu-tai-hien-duoc.md](docs/sua-loi/43-do-phu-tai-hien-duoc.md), [44-tang-do-phu-kiem-thu-tu-dong.md](docs/sua-loi/44-tang-do-phu-kiem-thu-tu-dong.md)):

```bash
npm run test:coverage                                              # logic giao diện
npm run test:coverage:ui                                           # toàn bộ giao diện: gộp logic và Playwright, kết quả ở do-phu/giao-dien.txt
python -m pip install -r tests/server/do_phu/requirements.txt      # một lần, nên dùng venv
python tests/server/do_phu.py                                      # API máy chủ, kết quả ở do-phu/
```

#### Kiểm thử tự động trên GitHub (CI)

Workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml) chạy trên GitHub Actions mỗi khi mở hoặc cập nhật Pull Request vào `master` và khi gộp vào `master`:

1. Cài Node.js 24.
2. `npm ci`
3. `npm run lint`
4. `npm run test:logic`
5. `npm run build`

Job `server-tests` chạy song song: cài Python 3.12 rồi chạy lần lượt các bộ kiểm thử máy chủ trong `tests/server/` (phân quyền, tài khoản, nộp bài, trắc nghiệm…), mỗi bộ tự tạo cơ sở dữ liệu tạm.

Job `do-phu` chạy song song: đo độ phủ logic giao diện, API máy chủ và toàn bộ giao diện, ghi kết quả vào trang tóm tắt của lần chạy, kèm tệp tải về `do-phu`. Lỗi khi logic dưới 75%, API dưới 92% hoặc toàn bộ giao diện dưới 90%.

Job `e2e` chạy song song: cài Node.js 24, Python 3.12 và Chromium (`npx playwright install --with-deps chromium`), rồi `npm run build` và `npm run test:e2e`. Lần đầu chạy trên máy cần `npx playwright install chromium`.

Xem kết quả: tab **Checks** của PR, hoặc tab **Actions** của repo. Dấu tích xanh là đạt. Nếu có dấu X đỏ, bấm vào bước bị lỗi để xem log, sửa trên máy, chạy lại đúng lệnh đó rồi push. CI sẽ tự chạy lại.

### Lỗi thường gặp

| Hiện tượng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Mở trực tiếp `index.html` (file://) bị trắng trang | Trình duyệt chặn ES module khi mở bằng file:// | Luôn chạy qua `npm run serve` |
| `npm run serve` báo `EADDRINUSE` cổng 5500 | Còn một tiến trình Vite cũ chạy nền | Nhấn Ctrl+C ở cửa sổ đang chạy `npm run serve`; nếu không còn cửa sổ đó, dùng bước 1 ở mục "Lưu ý khi chạy trên Windows" với cổng 5500 rồi `Stop-Process -Id <Id>` |

#### Lưu ý khi chạy trên Windows

**Bước 1: xem tiến trình nào đang giữ cổng** (thay `5500` bằng cổng báo lỗi), chạy trong PowerShell:

```powershell
Get-NetTCPConnection -LocalPort 5500 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object { Get-Process -Id $_ } | Select-Object Id, ProcessName
```

Lệnh không in gì nghĩa là không có tiến trình nào giữ cổng.

**Bước 2: tắt tiến trình.** Chỉ tắt khi chắc đó là tiến trình của mình (ví dụ `node` của Vite, `python` của API): `Stop-Process -Id <Id>`.

## Quy ước làm việc với Git

- Nhánh: `master` là bản ổn định. Mỗi việc làm trên nhánh riêng: `feature/<ten-viec>`, `fix/<ten-loi>`, `docs/<noi-dung>`.
- Gộp vào `master` qua Pull Request, có ít nhất một thành viên khác review.
- Chi tiết quy trình Pull Request, gộp tuần tự và PR xếp chồng: [docs/quy-uoc/01-quy-uoc-pull-request-va-gop-nhanh.md](docs/quy-uoc/01-quy-uoc-pull-request-va-gop-nhanh.md). Mẫu mô tả PR nằm ở `.github/pull_request_template.md`; kiểm tra tự động `PR guard` báo khi base sai hoặc nhánh tụt sau `master`.
- Việc vận hành định kỳ (cập nhật máy chủ, sao lưu, sức khỏe, cập nhật gói…) và khi nào mới đưa vào báo cáo tuần: [docs/quy-uoc/quy-uoc.md](docs/quy-uoc/quy-uoc.md#02-quy-uoc-viec-dinh-ky-khong-bao-cao-tuan).
- Gộp bằng **Create a merge commit**, không Squash hay Rebase. PR xếp sau PR khác: **đổi base về `master` trước khi gộp**; bấm **Update branch** trước khi xin Approve.
- Mỗi thành viên commit bằng tài khoản GitHub của mình (`git config user.name` / `user.email` đúng tên, đúng email).
- Thông điệp commit: `<loai>: <mo ta ngan>`, loại gồm `feat`, `fix`, `docs`, `test`, `chore`, `refactor`. Ví dụ: `fix: luu ho so khong bao loi khi mat mang`.
- Mã hoặc tài liệu do AI sinh: thêm nhãn `[AI]` ở đầu thông điệp, ghi lần dùng AI vào `docs/ai-log/tuan-XX.md` kèm mã commit.
- Thay đổi phân quyền (hàm `can()` trong `server/studytask_api.py`) phải chạy các bộ `tests/server/` liên quan đạt trước khi tạo Pull Request. Mỗi PR phải có CI xanh mới gộp.
- Không commit `node_modules/`, `playwright-report/`, `test-results/`, tệp `.env`.

## Phân quyền

Phân quyền nằm ở hàm `can()` trong `server/studytask_api.py` (chuyển từ `firestore.rules` cũ), kiểm thử bằng các bộ `tests/server/` trong job `server-tests`. Project Firebase `sutdytask` đã gỡ ngày 06/11/2026 ([biên bản](docs/van-hanh/02-bien-ban-go-firebase-sutdytask.md)); `firestore.rules` và rules test trên Emulator đã bỏ ở tuần 10.

## Tài liệu

- Báo cáo tuần: [docs/bao-cao-tuan/](docs/bao-cao-tuan/)
- Nhật ký sử dụng AI: [docs/ai-log/](docs/ai-log/)
- Phân tích (nhận xét GVHD/GVPB, tiêu chí, Giữ/Bỏ/Sửa/Thêm, tách môi trường): [docs/phan-tich/](docs/phan-tich/)
- Thiết kế: [docs/thiet-ke/](docs/thiet-ke/)
- Sửa lỗi: [docs/sua-loi/](docs/sua-loi/)
