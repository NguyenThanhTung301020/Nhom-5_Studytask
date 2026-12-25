# Kiểm thử tự động, công cụ và phân tích mã

Gộp từ 3 tài liệu; nội dung giữ nguyên, bản riêng lẻ xem trong lịch sử git.

## Mục lục

- [Bỏ kiểm thử rules Firestore, thay bằng kiểm thử máy chủ (D3 mục 5, 13, 21; việc 2 tuần 10)](#kiem-thu-bo-rules-firestore-tuan-10)
- [Kiểm thử bước 1: đưa ESLint vào CI (D3 mục 9, tuần 9)](#kiem-thu-eslint-tuan-9)
- [Kiểm thử bước 2: bật Vite và JSX (D3 mục 9, tuần 9)](#kiem-thu-vite-jsx-tuan-9)

---

<a id="kiem-thu-bo-rules-firestore-tuan-10"></a>

## Bỏ kiểm thử rules Firestore, thay bằng kiểm thử máy chủ ([D3] mục 5, 13, 21; việc 2 tuần 10)

Người thực hiện: Trần Đức Tùng. PR: [PR137].

### 1. Căn cứ

- Kế hoạch tuần 10, việc 2: dọn phần kiểm thử Firestore còn sót sau khi chuyển sang máy chủ riêng ([Bảng 2] mục 7, 8; [D3] mục 5, 21).
- GVHD đồng ý khi duyệt báo cáo tuần 9: bỏ kiểm thử rules Firestore, thay bằng bộ test máy chủ trong CI cùng vài ca Playwright luồng chính.
- Lý do: máy chủ riêng không dùng `firestore.rules`; phân quyền nằm ở hàm `can()` trong `server/studytask_api.py`. Project Firebase đã gỡ ngày 06/11/2026 ([biên bản](../van-hanh/02-bien-ban-go-firebase-sutdytask.md)). Rules test chỉ chạy trên Firestore Emulator với `firestore.rules`, không kiểm tra hệ thống đang chạy.

### 2. Thay đổi

| Tệp | Nội dung |
|---|---|
| `firestore.rules`, `firebase.json` | Xóa |
| `tests/firestore.rules.test.mjs` (53 ca), `tests/firestore.rules.deep.test.mjs` (78 ca) | Xóa |
| `scripts/mutate.mjs`, `scripts/seed-emulator.mjs` | Xóa (chỉ dùng với Emulator) |
| `package.json`, `package-lock.json` | Bỏ lệnh `test:rules`, `test:rules:deep`, `emulators`, `seed`; gỡ `@firebase/rules-unit-testing`, `firebase`, `firebase-tools` |
| `.github/workflows/ci.yml` | Job `test`: bỏ bước cài Java, cache Emulator, `npm run test:rules`. Job `server-tests`: thêm `test_notices.py`, `test_library_books.py` (đã có nhưng chưa chạy trong CI) và `test_module_roles.py` (mới) |
| `tests/server/test_module_roles.py` (mới) | 37 ca kiểm tra quyền quy chế điểm, học phí, chương trình đào tạo, khóa luận trên API máy chủ (mục 3) |
| `.gitignore` | Bỏ các dòng của Firebase CLI và `mutate.mjs` |
| `README.md` | Bỏ hướng dẫn Emulator, Java; thêm cách chạy API + `npm run dev`; mục "Phân quyền" thay mục "Security Rules" |
| [D3] mục 5, 13, 21; [Bảng 2] mục 7 | Ghi đã bỏ rules test, thay bằng `tests/server/` trong CI và Playwright luồng chính |

Không đổi `utils/firebase.js`.

### 3. Đối chiếu: rules test cũ → kiểm thử trên máy chủ

| Nhóm ca trong rules test cũ | Kiểm thử thay thế |
|---|---|
| Chặn tự nâng quyền (role, subjectIds, hạn tài khoản); chỉ sửa tên, số điện thoại | `test_profile_lock.py`, `test_users.py` |
| Mật khẩu (`userSecrets`) | `test_account.py`, `test_admin_reset.py`. Máy chủ lưu mật khẩu đã băm trong bảng `accounts`, không còn `userSecrets` |
| `userData`: chỉ chủ tài khoản đọc, ghi | `test_profile_lock.py` |
| `sharedData`: sinh viên chỉ đọc, giáo viên chỉ sửa môn của mình | `test_shared_scope.py`, `test_teacher_shared.py`, `test_class_scope.py`, `test_subject_removal.py` |
| Tin tức, biểu mẫu | `test_notices.py` |
| `activities`: giới hạn đọc, kiểm tra khi ghi | `test_activities.py` |
| Phiếu xét tốt nghiệp | `test_graduation.py` |
| Quy chế điểm, học phí, chương trình đào tạo, khóa luận | `test_module_roles.py` (mới, 37 ca) |
| Ca chỉ có ở Firestore: token tự khai vai trò, collection không khai báo | Không còn áp dụng: máy chủ lấy vai trò từ hồ sơ trong SQLite, không dùng token Firebase |

#### Các ca của `test_module_roles.py`

| Nhóm | Số ca | Nội dung |
|---|---|---|
| Tỉ lệ điểm (`gradingPolicies`) | 7 | Đào tạo, Admin được sửa; giáo viên, sinh viên, Tài chính bị chặn; sinh viên đọc được; chưa đăng nhập bị chặn |
| Cột bài tập tính điểm (`gradingColumns`) | 5 | Giáo viên chỉ chọn cột môn mình dạy; Đào tạo, sinh viên bị chặn; Admin được |
| Chương trình đào tạo, khóa luận (`curriculum`, `theses`) | 13 | Chỉ Đào tạo, Admin ghi; giáo viên, sinh viên, Tài chính bị chặn; sinh viên đọc được, không xóa được |
| Đơn giá (`financeConfig`) | 4 | Chỉ Tài chính, Admin sửa; sinh viên đọc được |
| Công nợ (`tuition`) | 7 | Tài chính ghi nhận thanh toán; sinh viên không tự ghi đã nộp, không xem công nợ người khác; giáo viên, Đào tạo không xem được; lần ghi bị chặn không đổi số tiền |
| Tạo tài khoản thử | 1 | |

Thử làm hỏng quyền để chắc test bắt được lỗi: tạm sửa `can()` cho sinh viên ghi được tỉ lệ điểm, chương trình đào tạo, khóa luận thì test báo 5 ca FAIL đúng chỗ; khôi phục lại thì đạt.

### 4. Kết quả chạy trên máy (Windows, Node 24.22.1, Python 3.13.1)

| Lệnh | Kết quả |
|---|---|
| `npm run lint` | 0 lỗi, 0 cảnh báo |
| `npm run test:logic` | 270/270 đạt |
| `npm run build` | Đạt |
| `python tests/server/test_module_roles.py` | 37/37 đạt |
| `python tests/server/test_notices.py`, `test_library_books.py` | Đạt |
| `test_shared_scope.py`, `test_profile_lock.py`, `test_activities.py` | Đạt |
| `npm run test:e2e` | 3/3 đạt |

Minh chứng: [test_module_roles.py 37/37 đạt](anh/bo-rules-firestore/1-test-module-roles-dat.png).

### 5. Kết quả trên CI

| Job | Kết quả |
|---|---|
| `test` (lint, test:logic, build; không còn Java, Emulator) | **Đạt** trên [PR137] |
| `server-tests` (đủ 31 tệp `tests/server/test_*`) | **Đạt** trên [PR137] |
| `e2e` (3 ca Playwright luồng chính, [PR135]) | **Đạt** trên [PR137] |

Minh chứng: [4 check của PR137 đạt](anh/bo-rules-firestore/2-ci-pr137-dat.png); [3 bước mới của job `server-tests` đạt](anh/bo-rules-firestore/3-server-tests-buoc-moi.png).

### 6. Cách chạy

```bash
npm run test:logic
python tests/server/test_module_roles.py      # Linux/CI: python3
npm run build && npm run test:e2e
```

### 7. Chưa kiểm chứng

| Mục | Ghi chú |
|---|---|
| Ca riêng của Firestore (token tự khai vai trò, collection không khai báo, `userSecrets`) | Không chuyển sang máy chủ vì máy chủ không có các cơ chế này |

[PR135]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/135
[PR137]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/137

---

<a id="kiem-thu-eslint-tuan-9"></a>

## Kiểm thử bước 1: đưa ESLint vào CI ([D3] mục 9, tuần 9)

Người thực hiện: Trương Thanh Vui (có dùng Claude Code). Ngày: 01/12/2026. Nền so sánh: `master` tại `f2cd5ce` (sau PR 101).

Thứ tự theo kế hoạch tuần 9: ESLint vào CI trước; Vite và JSX chỉ bật khi bước này đạt (PR riêng, để lùi được riêng).

### 1. Thay đổi

| Tệp | Nội dung |
|---|---|
| `eslint.config.js` (mới) | Bộ luật `eslint:recommended`, `react-hooks/rules-of-hooks` (lỗi), `react-hooks/exhaustive-deps` (cảnh báo). Biến không dùng chỉ cảnh báo; `catch {}` rỗng được phép; bỏ qua ký tự BOM trong biểu thức chính quy |
| `package.json`, `package-lock.json` | Thêm `npm run lint`; thêm `eslint`, `@eslint/js`, `eslint-plugin-react-hooks`, `globals`; ghi phiên bản Node yêu cầu (20.19+, 22.13+ hoặc 24+) |
| `.github/workflows/ci.yml` | Job `test` chạy `npm run lint` ngay sau `npm ci`, nên kiểm tra bắt buộc `test` bao gồm cả lint |
| `app.js` | 2 chỗ ném lại lỗi nay kèm `{ cause: e }`; câu báo lỗi giữ nguyên |
| `components/GradeBook.js` | Đổi tên hàm `useBadge` thành `countBadge`: không phải hook nhưng tên `use…` làm luật hook báo lỗi |
| `README.md` | Thêm lệnh lint, phiên bản Node |

Bước này không đổi cách chạy hay cách triển khai giao diện.

### 2. Kết quả chạy trên máy (Windows, Node 26.13.0, Python 3.12.10)

| Lệnh | Trước khi sửa | Sau khi sửa |
|---|---|---|
| `npm ci` | – | cài được từ lockfile |
| `npm run lint` | lần chạy đầu: 8 lỗi, 42 cảnh báo | **0 lỗi**, 42 cảnh báo, mã thoát 0 |
| `npm run test:logic` | 202/202 | **202/202** |
| Các bộ test máy chủ liệt kê trong `ci.yml` | 25/26 đạt | thư mục `server/`, `tests/server/` không đổi ở bước này |
| `npm run test:rules` | không chạy được | **không chạy được**: máy không có Java |

Bộ không đạt là `tests/server/test_backup_library.sh`: báo `cần rsync để chạy kiểm thử này` (máy Windows không có `rsync`), đạt hay không phải xem trên CI.

Kiểm tra cổng lint có chặn lỗi thật: đưa một đoạn mã dùng biến chưa khai báo và gọi hook trong `if` vào `npx eslint --stdin` → 2 lỗi (`no-undef`, `react-hooks/rules-of-hooks`), mã thoát 1.

### 3. Cảnh báo còn lại (chưa sửa)

42 cảnh báo là biến không dùng và thiếu phụ thuộc của hook (`exhaustive-deps`). Không sửa hàng loạt vì sửa phụ thuộc của hook có thể đổi hành vi; xử lý dần khi sửa tới tệp đó. Cảnh báo không làm CI đỏ.

### 4. Chưa kiểm chứng

Cập nhật 03/12/2026, sau khi [PR103] đã gộp (01/12):

| Mục chưa kiểm chứng khi viết (01/12) | Hiện nay |
|---|---|
| CI trên GitHub (`test`, `server-tests`, `PR guard`) chưa chạy vì nhánh chưa đẩy | **Đã chạy, cả ba xanh** trên [PR103] (kết quả check của GitHub) |
| Chạy trên Node 24 như CI | **Đã chạy trên CI** (job dùng Node 24) |
| `npm run test:rules` (cần Java) | **Đã chạy trên CI** (`npm run test:rules` nằm trong job `test`, xanh). Vẫn không chạy được trên máy Windows của người làm |
| `test_backup_library.sh` (cần `rsync`) | **Đã chạy trên CI** (nằm trong job `server-tests`, xanh) |

Còn lại: 42 cảnh báo chưa sửa (mục 3).

[PR103]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/103

---

<a id="kiem-thu-vite-jsx-tuan-9"></a>

## Kiểm thử bước 2: bật Vite và JSX ([D3] mục 9, tuần 9)

Người thực hiện: Trương Thanh Vui (có dùng Claude Code). Ngày: 01/12/2026. Bản cũ để so sánh: `master` tại `f2cd5ce` (chép tệp nguồn, React bản development từ unpkg). Bước này làm sau [bước 1, ESLint](#kiem-thu-eslint-tuan-9) và gồm cả thay đổi của bước 1.

**Trạng thái (cập nhật 03/12/2026):** [PR104] đã gộp và **đã cài lên máy chủ từ 01/12/2026** (xem mục 9). Các mục 1–8 giữ nguyên như lúc viết (01/12), phần "chưa kiểm chứng" ở mục 7 đã được cập nhật.

### 1. Thay đổi

| Phần | Nội dung |
|---|---|
| Vite | `vite.config.js`, điểm vào `main.jsx`; `npm run build` tạo `dist/`. `npm run dev`, `npm run serve` chạy Vite (bỏ `http-server`) |
| React | Lấy từ gói npm (18.3.1, bản production), bỏ 2 thẻ `<script>` UMD. `utils/reactGlobal.js` gắn `window.React` cho các tệp còn viết bằng `createElement` |
| JSX | Đã chuyển **5 tệp**: `components/ConfirmModal.jsx`, `ChatNotifier.jsx`, `Sidebar.jsx`, `ToolCard.jsx`, `pages/Library.jsx`. Các tệp còn lại giữ `createElement`, chuyển dần khi sửa tới |
| Bootstrap, Chart.js | Không đổi, vẫn qua CDN |
| ESLint, CI | ESLint đọc cả `.jsx`; job `test` thêm `npm run build` |
| Triển khai | `deploy/deploy.sh` dựng giao diện trước khi đụng tới hệ thống, chép `dist/`, giữ bản trước ở `/var/www/studytask.prev`; thêm `--prebuilt` |
| nginx | `index.html` trả `Cache-Control: no-cache` để trình duyệt không giữ bản trỏ tới tệp đã thay |
| Công cụ kèm theo | `kiem-chung-master.sh`, `evidence-check.sh`, `thu-bang-chung.ps1`, `trien-khai-tu-may-ca-nhan.ps1`, `smoke_live.py` trước đây dựa vào tệp nguồn trên máy chủ, nay chạy được với bản dựng |

### 2. Lỗi phát hiện khi chuyển và cách xử lý

| Lỗi | Phát hiện bằng | Xử lý | Sau xử lý |
|---|---|---|---|
| Cấu hình mặc định của Vite viết lại `@media (max-width: …)` thành `(width<=…)`: trình duyệt cũ (Safari/iOS dưới 16.4) sẽ mất bố cục di động | So từng luật CSS của bản dựng với `style.css` | Đặt `build.target`: Chrome 87, Edge 88, Firefox 78, Safari 14 | Giữ nguyên `@media (max-width: …)` |
| Đăng nhập qua `npm run preview` báo `Origin không hợp lệ` (proxy của Vite đổi header `Host`) | Đăng nhập với API chạy trên máy | `changeOrigin: false`. Chỉ ảnh hưởng chạy trên máy, máy chủ dùng nginx | Đăng nhập được |

Không còn lỗi nào khiến phải giữ nền cũ trong các kiểm thử ở mục 3–5.

### 3. Lệnh kiểm thử

| Lệnh | Kết quả |
|---|---|
| `npm ci` | cài được từ lockfile |
| `npm run lint` | **0 lỗi**, 42 cảnh báo (bằng bước 1) |
| `npm run test:logic` | **202/202** (bản cũ 202/202) |
| `npm run build` | đạt: `index.html` 1,31 kB, CSS 40,37 kB (gzip 7,73), JS 628,21 kB (gzip 181,91) |
| Các bộ test máy chủ liệt kê trong `ci.yml` | **25/26 đạt**; `test_backup_library.sh` không chạy được vì máy không có `rsync` |
| `npm run test:rules` | **không chạy được**: máy không có Java |

### 4. So sánh trên trình duyệt (Chromium trong ứng dụng Claude, khổ 1024×768)

Bản cũ và bản `vite preview` chạy song song, chế độ `?offline=1` (tài khoản demo trong `utils/constants.js`). Một đoạn mã đăng nhập, bấm lần lượt mọi mục trên thanh bên và lấy mã băm HTML của từng trang (bỏ giờ phút và thẻ `canvas`, nên **chưa so hình biểu đồ**).

| Vai trò | Số trang | HTML trang so với bản cũ | Lỗi trên console |
|---|---|---|---|
| Admin | 20 | trùng 20/20 | không |
| Giáo viên | 16 | trùng 16/16 | không |
| Sinh viên | 16 | trùng 16/16 | không |
| Phòng Đào tạo | 12 | trùng 12/12 | không |
| Phòng Tài chính | 7 | trùng 7/7 | không |

- Thanh bên (mở, sau khi chuyển trang, thu một nhóm) trùng ở cả 5 vai trò.
- Thành phần đã chuyển sang JSX, thử tương tác ở cả hai bản cho kết quả giống nhau: hộp xác nhận xóa deadline (mở, Hủy, Xóa), 7 lượt bấm tab trang Tiện ích, ô tìm kiếm Thư viện, thu/mở nhóm thanh bên.
- CSS: 4481 cặp (bộ chọn, thuộc tính) ở cả hai bản. Sau khi quy cách viết màu, số về một dạng còn 12 khác biệt: 11 chỗ `transparent` thành `initial` (cùng giá trị) và danh sách phông dự phòng sau `system-ui` của `body` dài hơn.
- Chế độ `npm run dev` (Admin, Giáo viên, Sinh viên): HTML trùng bản cũ, không có cảnh báo hay lỗi React.

Với API Python chạy trên máy (cơ sở dữ liệu tạm) qua `vite preview`:
- Admin đăng nhập, mở đủ 20 trang, không lỗi console. Không so với bản cũ ở phần này.
- Sinh viên gửi tin hỗ trợ: Admin thấy thông báo nổi (`ChatNotifier.jsx`), tự đóng sau khoảng 9 giây; bấm vào thì mở trang Liên hệ.
- Khổ 375×812: thanh bên mở bằng nút ☰, đóng khi bấm nền. Phải tắt hiệu ứng chuyển cảnh khi đo vì trình duyệt tự động không chạy tiếp hiệu ứng; bản cũ cũng vậy.

### 5. Triển khai (giả lập trên Windows)

Chạy bản sao của `deploy.sh` với đường dẫn đổi sang thư mục tạm; `sudo`, `systemctl`, `nginx`, `chown`, `chmod`, `install`, `curl` là bản giả.

| Ca | Kết quả |
|---|---|
| Mã lỗi, dựng thất bại | mã thoát 1, web không đổi, chưa gọi lệnh hệ thống nào |
| `--prebuilt` nhưng không có `dist/` | mã thoát 1, web không đổi |
| Node 18 | mã thoát 1 kèm thông báo, web không đổi |
| Dựng và triển khai (web đang ở kiểu cũ) | web đúng bằng `dist/`, bản cũ nằm ở `.prev` |
| Chạy lại với `--prebuilt` | đạt |
| Dựng cùng mã ở thư mục khác | hai bản `dist/` trùng nhau |
| `kiem-chung-master.sh`, mục 4–5 (kho git tạm) | khớp 3/3 tệp; sửa 1 tệp và thêm 1 tệp lạ thì báo đúng cả hai |

Kiểm thêm: hai script PowerShell không lỗi cú pháp; đoạn dựng và đóng gói của `trien-khai-tu-may-ca-nhan.ps1` tạo được gói có `dist/`, `server/`, `deploy/`; ca mới của `smoke_live.py` đạt với cả bản cũ và bản dựng, báo lỗi với trang không có thẻ script.

### 6. Dung lượng tải

| | Bản cũ | Bản dựng |
|---|---|---|
| JavaScript của dự án | 65 tệp, 826 kB (nén gzip từng tệp: 252 kB) | gộp chung 1 tệp 628 kB (gzip khoảng 180 kB), gồm cả React |
| React, ReactDOM | 2 tệp development, 1190 kB (gzip 263 kB) từ unpkg | |
| CSS của dự án | 59 kB (gzip 11 kB) | 40 kB (gzip 8 kB) |

Tính từ kích thước tệp trên máy. **Chưa đo lại LCP và Lighthouse** (số cũ ở [D3] mục 9: LCP 2,9 s, 72/100), vì cần bản đã cài lên máy chủ.

### 7. Chưa kiểm chứng

Cập nhật 03/12/2026:

| Mục chưa kiểm chứng khi viết (01/12) | Hiện nay |
|---|---|
| CI trên GitHub chưa chạy; chưa chạy trên Linux, Node 24 | **Đã chạy, cả ba (`test`, `server-tests`, `PR guard`) xanh** trên [PR104]; CI chạy trên Linux, Node 24 |
| `npm run test:rules` (cần Java), `test_backup_library.sh` (cần `rsync`) | **Đã chạy trên CI**, xanh (xem [kiểm thử ESLint](#kiem-thu-eslint-tuan-9) mục 4) |
| Máy chủ có Node 20.19+ hay 22.12+ chưa | **Không có Node** (`node: command not found`, kiểm 03/12). Giải pháp dùng: dựng ở máy cá nhân, cài bằng `deploy.sh --prebuilt` |
| `deploy.sh` thật, `nginx -t` với cấu hình mới, đoạn `scp`/`ssh` của script triển khai | **Đã chạy thật** từ 01/12 (xem mục 9). Script `trien-khai-tu-may-ca-nhan.ps1` hỏng trên PowerShell 5.1 (rơi dấu ngoặc kép khi gửi qua `ssh`), nên các lần cài dùng `scp` và `ssh` tay theo cùng các bước; **chưa sửa script** |
| `kiem-chung-master.sh` mục 6 | **Không dùng được trên máy chủ** vì cần Node để dựng lại giao diện. Thay bằng so SHA256 từng tệp của `dist/` (dựng trên máy cá nhân từ đúng commit) với tệp đang chạy; không độc lập bằng script nên chưa chứng minh được bản dựng khớp byte với bản dựng ở máy khác |
| `evidence-check.sh` | Chưa chạy |
| Điện thoại thật, Safari/iOS, Firefox | Chưa thử |
| Các thao tác ghi dữ liệu trên bản dựng (nộp bài, làm trắc nghiệm, nhập danh sách lớp) | **Nộp bài đã thử trên web thật** (03/12: nộp tệp, hủy nộp, nộp sai định dạng, xem bài nộp, lịch tháng; xem [biên bản T1–T7](ra-soat-d3-muc-15-16-tuan-8.md) mục 4); làm trắc nghiệm chưa có biên bản thử sau khi chuyển Vite; nhập danh sách lớp đã thử trên web thật ngày 01/12 ([PR108], sau khi cài bản Vite) |
| Vite cảnh báo tệp JavaScript lớn hơn 500 kB; chưa tách theo trang | Chưa tách; xem mục 9 |

### 8. Khi cài lên máy chủ

1. Chỉ cài mã đã gộp vào `master`, sau khi CI xanh.
2. Trước đó kiểm tra `node -v` trên máy chủ. Không đủ phiên bản: cài Node, hoặc dùng `trien-khai-tu-may-ca-nhan.ps1`.
3. Nếu làm gần mốc kiểm tra T+30, chạy thử `evidence-check.sh` ngay sau khi cài.
4. Sau khi cài: `bash deploy/kiem-chung-master.sh`, `python3 tests/server/smoke_live.py`, đăng nhập thử từng vai trò. Người đang mở web từ trước, nếu gặp trang trắng thì tải lại trang.
5. Lùi giao diện: `sudo mv /var/www/studytask /var/www/studytask.loi && sudo mv /var/www/studytask.prev /var/www/studytask`. Lùi trọn bản: revert PR bước 2 (PR bước 1 giữ được) rồi chạy lại `deploy.sh`.

### 9. Sau khi cài lên máy chủ (cập nhật 03/12/2026)

**Các lần cài** (từ `~/deploy-log.txt` trên máy chủ): `c2d33fb` 01/12 03:29 UTC (lần đầu có Vite), `2f22752` 01/12 06:36, `09b2518` 02/12 03:12, `984701a` 02/12 06:39, `5064c73` 03/12 02:20, `cbb35db` 03/12 02:21 (nhánh logo), `5d1208c` 03/12 04:17. Tất cả bằng `deploy.sh --prebuilt`, bản dựng từ máy cá nhân; giao diện trước giữ ở `/var/www/studytask.prev`.

**Kiểm tra bản `5d1208c`** (xem [biên bản triển khai 18](../van-hanh/trien-khai-may-chu.md#18-bien-ban-trien-khai-5d1208c-03-12)): hash 5 tệp giao diện và API khớp bản dựng, `smoke_live.py` 18/18, 0 mã 500 sau khi cài.

**Lỗi sau khi cài:** ngày 01/12 trang Hồ sơ SV-GV hiện 0/0 và Bảng điểm thiếu sinh viên. Bản cũ và bản Vite cho HTML trùng nhau trên cùng dữ liệu; nguyên nhân là bộ nhớ đệm 5 phút của danh sách tài khoản trong `app.js`, **có từ trước khi chuyển Vite**; sửa ở [PR105] (xem [sửa lỗi 06](../sua-loi/06-danh-sach-tai-khoan-trong-sau-cap-nhat.md)). Không có lỗi nào khác buộc phải lùi về bản cũ.

**Dung lượng bản dựng hiện tại** (`5d1208c`): JS 709,77 kB (gzip 202,9 kB) trong 1 tệp, CSS 40,80 kB (gzip 7,84 kB), `index.html` 1,26 kB. JS lớn hơn lúc viết (628 kB) vì từ đó có thêm nhiều trang và chức năng; so với bản cũ (JS dự án 826 kB, gzip từng tệp 252 kB, cộng React development 1190 kB, gzip 263 kB) vẫn nhỏ hơn rõ rệt.

**LCP và Lighthouse: vẫn chưa đo lại** (số cũ 2,9 s và 72/100). Dung lượng tải giảm nhưng chưa có số đo trong cùng điều kiện nên chưa kết luận mục tiêu "cải thiện LCP, Lighthouse" của [D3] mục 9 đã đạt.

**JSX:** 5 tệp (`ConfirmModal.jsx`, `ChatNotifier.jsx`, `Sidebar.jsx`, `ToolCard.jsx`, `Library.jsx`); còn 41 tệp `components/` và `pages/` dùng `createElement`. Quyết định: chuyển dần khi sửa tới, không chuyển hàng loạt trong đợt này.

[PR104]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/104
[PR105]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/105
[PR108]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/108
