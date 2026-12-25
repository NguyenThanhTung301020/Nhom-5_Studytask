# Thiết kế 08. Kiến trúc tổng quan và phân công module

- **Ngày:** 10/12/2026 (việc 11, nhóm B, tuần 10)
- **Người thực hiện:** Nguyễn Thanh Tùng (24TX810027)
- **Công cụ AI:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`) đọc mã nguồn, vẽ sơ đồ và soạn bản đầu; nhóm kiểm tra và xác nhận.
- **Căn cứ:** mã nguồn `master` tại `0fb529a`, lịch sử commit và pull request, [nhật ký AI](../ai-log/), [báo cáo tuần](../bao-cao-tuan/), trang https://sutdytask.io.vn (chỉ đọc).
- **Trạng thái:** phần kiến trúc (mục 1–11, 14) mô tả hệ thống đang có. Phần phân công (mục 12–13) **đã chốt ngày 18/12/2026** (việc 12 tuần 11): cả ba thành viên đồng ý giữ nguyên bản đề xuất ngày 10/12 (mục 12.3). Trao đổi chéo theo module: [ghi chép](../phan-tich/06-trao-doi-cheo-theo-module.md).

Trong nhóm có hai người tên Tùng, nên tài liệu luôn ghi đủ họ tên:

| Thành viên | Mã sinh viên | Tên trên Git |
|---|---|---|
| Nguyễn Thanh Tùng | 24TX810027 | `NguyenThanhTung301020` |
| Trần Đức Tùng | 24TX810026 | `TranDucTung-24tx810026` |
| Trương Thanh Vui | 24TX810021 | `Truong Thanh Vui`, `Thanh-Vui-Minx` |

---

## 1. Giới thiệu hệ thống

StudyTask là website quản lý học tập cho sinh viên: môn học, bài tập, deadline, lịch học, trắc nghiệm, điểm, học phí, xét tốt nghiệp. Hệ thống có năm vai trò:

| Mã vai trò | Tên | Việc chính trên hệ thống |
|---|---|---|
| `student` | Sinh viên | Xem môn, lịch, điểm của mình; nộp bài; làm trắc nghiệm; nộp phiếu xét tốt nghiệp |
| `teacher` | Giáo viên | Quản lý bài tập, tài liệu, đề trắc nghiệm, điểm của môn mình dạy |
| `training` | Phòng Đào tạo | Quy chế điểm, chương trình đào tạo, nhập danh sách lớp, duyệt tốt nghiệp, khóa luận |
| `finance` | Phòng Tài chính | Đơn giá tín chỉ, học phí |
| `admin` | Quản trị viên | Tài khoản, cấu hình, dọn dữ liệu cũ; làm được việc của các vai trò khác |

Hệ thống chạy trên **một máy chủ Ubuntu của nhóm** từ 03/11/2026. Trước đó dự án dùng Firebase; phần này đã gỡ hẳn (xem [Thiết kế 06](06-chuyen-firebase-sang-may-chu-rieng.md) và [biên bản gỡ Firebase](../van-hanh/02-bien-ban-go-firebase-sutdytask.md)).

**Mã trên `master` và bản đang chạy có thể khác nhau**, vì nhóm triển khai bằng tay. Tại ngày 10/12/2026:

| | Bản đang chạy | `master` (`0fb529a`) |
|---|---|---|
| Phiên bản | `c678eb2`, cài ngày 09/12/2026 | có thêm PR #144, #145, #148 |
| Số liệu Dashboard, Deadline, Trắc nghiệm | cách tính cũ | đã sửa (PR #144) |
| Ô chọn môn ở trang Quy chế điểm | bản cũ | đã sửa (PR #145) |
| Sinh viên đọc danh sách tài khoản | **còn đọc được toàn bộ** (không có mật khẩu) | chỉ hồ sơ của mình và tên giáo viên dạy mình (PR #148) |

## 2. Mục tiêu kiến trúc

| Mục tiêu | Kiến trúc đáp ứng thế nào |
|---|---|
| Nhóm tự chủ dữ liệu, không phụ thuộc gói miễn phí của bên thứ ba | API và cơ sở dữ liệu chạy trên máy chủ của nhóm |
| Quyền truy cập do máy chủ quyết định | Dữ liệu đi qua API; hàm `can()` và các hàm kiểm tra đi kèm xét từng thao tác. Giao diện chỉ ẩn/hiện cho tiện dùng |
| Ít thành phần, ba sinh viên vận hành được | Một tệp API Python chỉ dùng thư viện chuẩn, một tệp SQLite, một máy chủ |
| Không mở cổng ra Internet | Cloudflare Tunnel: máy chủ chủ động kết nối ra, không cần mở cổng trên router |
| Sửa không làm hỏng chỗ khác | Mỗi pull request phải qua kiểm tra tự động trước khi gộp |
| Khôi phục được khi có sự cố | Sao lưu hằng ngày, giữ lại bản giao diện trước để quay về |

## 3. Công nghệ sử dụng

| Phần | Công nghệ | Dùng để |
|---|---|---|
| Giao diện | React 18, Vite 8 | Trang một màn hình (SPA); Vite dựng mã ra thư mục `dist/` |
| | Bootstrap 5.3, Bootstrap Icons, Chart.js 4 (tải từ CDN) | Kiểu dáng, biểu tượng, biểu đồ trang Thống kê |
| Máy chủ | Python 3, chỉ thư viện chuẩn | API trong [`server/studytask_api.py`](../../server/studytask_api.py) |
| Dữ liệu | SQLite (chế độ WAL) và thư mục trên đĩa | Dữ liệu dạng bảng, JSON; tệp tải lên |
| Hạ tầng | nginx, Cloudflare Tunnel, systemd, Ubuntu | Phục vụ web, đưa ra Internet, giữ dịch vụ chạy |
| Kiểm thử | `node --test`, script Python, Playwright, ESLint | Xem mục 11 |
| Quy trình | GitHub, GitHub Actions | Lưu mã, kiểm tra tự động |

Về **JSX**: dự án đang chuyển dần. Ngoài tệp khởi động `main.jsx`, hiện có 5 tệp `.jsx` (`components/ChatNotifier.jsx`, `components/ConfirmModal.jsx`, `components/Sidebar.jsx`, `components/ToolCard.jsx`, `pages/Library.jsx`); các tệp còn lại gọi `createElement`. Hai cách viết chạy như nhau sau khi dựng.

## 4. Sơ đồ kiến trúc tổng quan

Mũi tên liền là dữ liệu khi người dùng sử dụng web. Mũi tên đứt là quy trình phát triển, triển khai và vận hành.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 32, "nodeSpacing": 28, "wrappingWidth": 340}}}%%
flowchart TB
  USERS["Người dùng: Sinh viên, Giáo viên, Phòng Đào tạo,<br/>Phòng Tài chính, Quản trị viên"]

  subgraph BROWSER["Trình duyệt: giao diện React"]
    APP["app.js<br/>giữ trạng thái, chọn trang theo vai trò"]
    PAGES["Module giao diện: pages/, components/, utils/<br/>học tập, trắc nghiệm, học vụ, tài chính, liên hệ, quản trị"]
    CLIENT["utils/store.js, utils/firebase.js<br/>lớp gọi API bằng fetch"]
    APP --> CLIENT
    PAGES --> CLIENT
  end

  CF["Cloudflare: HTTPS, Cloudflare Tunnel"]

  subgraph SERVER["Máy chủ Ubuntu của nhóm"]
    NGINX["cloudflared chuyển vào nginx, cổng 80"]
    DIST[("/var/www/studytask<br/>giao diện đã dựng")]
    subgraph API["API Python, chỉ nghe 127.0.0.1:8787"]
      AUTH["Xác thực (cookie phiên)<br/>và phân quyền: can()"]
      BIZ["Nghiệp vụ: tài liệu, nộp bài,<br/>trắc nghiệm, thi, chat"]
      AUTH --> BIZ
    end
    DB[("SQLite<br/>studytask.db")]
    FILES[("Tệp trên đĩa<br/>uploads, chat-files, library")]
    BACKUP[("Bản sao lưu<br/>03:00 mỗi ngày")]
    NGINX -->|"trang web"| DIST
    NGINX -->|"/api/"| AUTH
    NGINX -->|"tệp công khai"| FILES
    BIZ <-->|"đọc, ghi"| DB
    BIZ <-->|"tệp cần quyền"| FILES
    DB -.-> BACKUP
    FILES -.-> BACKUP
  end

  MAIL["Máy chủ thư SMTP"]

  subgraph DEV["Phát triển và triển khai"]
    PC["Máy cá nhân<br/>sửa mã, dựng bằng Vite"]
    GH["GitHub<br/>nhánh, pull request, master"]
    CI["GitHub Actions: test,<br/>server-tests, e2e, PR guard"]
    PC <-.->|"push, mở PR; lấy master"| GH
    GH <-.->|"chạy kiểm tra, trả kết quả"| CI
  end

  USERS -->|"thao tác"| APP
  USERS -->|"thao tác"| PAGES
  CLIENT <-->|"HTTPS, JSON, SSE"| CF
  CF <-->|"tunnel do máy chủ mở ra"| NGINX
  BIZ -->|"mã xác minh"| MAIL
  CI ~~~ NGINX
  PC -.->|"SSH nội bộ, chạy<br/>deploy.sh bằng tay"| NGINX
```

Ba điểm dễ bị hỏi khi nhìn sơ đồ:

1. **GitHub Actions không nối tới máy chủ.** Nó chỉ kiểm tra mã. Đưa bản mới lên web là việc làm tay từ máy cá nhân (mục 10).
2. **API chỉ nghe ở `127.0.0.1`.** Bên ngoài không gọi thẳng được; mọi yêu cầu phải qua nginx.
3. **Trình duyệt không nối thẳng tới cơ sở dữ liệu.** Khác với thời Firebase, dữ liệu chỉ ra vào qua API.

Các sơ đồ chi tiết hơn đã có trong thư mục [`docs/so do`](<../so do/>): [lớp](<../so do/Sơ đồ lớp tổng quát – StudyTask.png>), [Use Case](<../so do/Sơ đồ Use Case tổng quát – StudyTask.png>), [DFD mức ngữ cảnh](<../so do/0. DFD mức ngữ cảnh.png>), [DFD mức 0](<../so do/Sơ đồ DFD mức 0 phân rã chức năng và dữ liệu.png>).

## 5. Mô tả từng tầng

### 5.1. Tầng giao diện (chạy trong trình duyệt)

Khởi động theo thứ tự `index.html` → `main.jsx` → `app.js`.

| Phần | Vị trí | Vai trò |
|---|---|---|
| Thành phần gốc | [`app.js`](../../app.js) | Giữ người dùng, dữ liệu và trang hiện tại; không dùng thư viện định tuyến |
| Trang | [`pages/`](../../pages/) | 25 tệp, mỗi tệp ứng với một trang hoặc một phần của trang |
| Thành phần dùng chung | [`components/`](../../components/) | 23 tệp: thanh menu, hộp thoại, bảng điểm, đăng nhập |
| Logic | [`utils/`](../../utils/) | 32 tệp, phần lớn là hàm thuần không đụng giao diện nên kiểm thử tự động được |
| Menu theo vai trò | `NAV_ITEMS` trong [`utils/constants.js`](../../utils/constants.js) | 21 mục, mỗi mục ghi các vai trò được thấy |

**Cơ chế gọi API:** trang gọi hàm trong [`utils/store.js`](../../utils/store.js) (đọc/ghi một tài liệu) hoặc [`utils/firebase.js`](../../utils/firebase.js) (các thao tác riêng). Cả hai gọi `fetch('/api/…')` kèm cookie phiên. Tệp `utils/firebase.js` **chỉ giữ tên cũ** để các trang không phải sửa dòng `import`; bên trong không còn Firebase.

### 5.2. Tầng máy chủ web

nginx ([`deploy/nginx-studytask.conf`](../../deploy/nginx-studytask.conf)) nhận yêu cầu từ `cloudflared` rồi chia:

| Đường dẫn | nginx làm gì |
|---|---|
| `/api/…` | Chuyển cho API Python |
| `/uploads/submissions/`, `/uploads/graduation/`, `/uploads/notices/` | Chuyển sang `/api/files/…` để API kiểm tra quyền trước khi trả tệp |
| `/uploads/…` còn lại (tài liệu môn, ảnh đại diện, bìa sách) | Trả thẳng từ đĩa, không kiểm tra đăng nhập |
| Còn lại | Trả giao diện trong `/var/www/studytask` |

### 5.3. Tầng API

Một tệp [`server/studytask_api.py`](../../server/studytask_api.py). Mỗi yêu cầu đi qua hai hàm:

- `dispatch()`: kiểm tra nguồn gửi (`Origin`), giữ khóa chung, đổi lỗi thành JSON.
- `route()`: chọn phần xử lý theo đường dẫn.

| Nhóm API | Chức năng |
|---|---|
| `/api/auth/*` | Đăng nhập, đăng xuất, quên và đổi mật khẩu |
| `/api/account` | Email cá nhân, ảnh đại diện |
| `/api/doc/*` | Đọc và ghi tài liệu dữ liệu, có `can()` kiểm tra |
| `/api/upload`, `/api/files/*` | Tải tệp lên, tải tệp cần quyền |
| `/api/homework/*` | Hủy nộp, dọn tệp bài nộp cũ |
| `/api/quiz/*`, `/api/quizbank`, `/api/exam/*` | Trắc nghiệm, kho đề, phòng thi |
| `/api/chat/*`, `/api/events` | Liên hệ; `events` đẩy tin tức thời bằng SSE |
| `/api/admin/*`, `/api/directory` | Tài khoản, nhập lớp, dọn dữ liệu cũ, danh bạ sinh viên |

### 5.4. Tầng dữ liệu

SQLite và thư mục tệp, đều nằm ở `/var/lib/studytask`, ngoài thư mục web. Chi tiết ở mục 9.

## 6. Luồng đăng nhập

Sơ đồ đã có: [tuần tự](<../so do/2a. Sơ đồ tuần tự – Đăng nhập.png>), [hoạt động](<../so do/3a. Sơ đồ hoạt động – Đăng nhập.png>). Tóm tắt theo mã nguồn:

1. Người dùng nhập tên đăng nhập và mật khẩu ở [`components/Login.js`](../../components/Login.js).
2. `fbLogin()` gửi `POST /api/auth/login`.
3. Máy chủ kiểm tra số lần sai (10 lần trong 5 phút mỗi địa chỉ IP, quá thì trả 429), rồi `check_login()` so mật khẩu đã băm.
4. Đúng thì tạo phiên 30 ngày trong bảng `sessions` và trả cookie `st_session`. Sai thì báo lỗi.
5. Giao diện đọc hồ sơ (`GET /api/doc/user/{uid}`) để biết vai trò.
6. `app.js` tải dữ liệu chung và dữ liệu cá nhân, rồi mở Dashboard theo vai trò.

Khi tải lại trang, giao diện gọi `GET /api/auth/me`; cookie còn hạn thì không phải đăng nhập lại.

## 7. Luồng trao đổi dữ liệu frontend – backend

**Đọc:** sau đăng nhập, giao diện tải `sharedData/global` (dữ liệu chung) và `userData/{uid}` (dữ liệu cá nhân). Máy chủ lọc trước khi gửi: sinh viên chỉ nhận môn và lớp của mình (`project_shared()`).

**Ghi:** ví dụ giáo viên thêm một bài tập.

```mermaid
sequenceDiagram
  actor U as Giáo viên
  participant P as Trang Môn học
  participant A as app.js
  participant C as utils/firebase.js
  participant N as nginx
  participant S as API Python
  participant D as SQLite
  U->>P: Thêm bài tập
  P->>A: Cập nhật danh sách bài tập
  A-->>U: Hiện ngay trên màn hình
  A->>C: saveSharedKey("homeworks", danh sách)
  C->>N: PUT /api/doc/sharedData/global (kèm cookie)
  N->>S: Chuyển tiếp
  S->>S: Kiểm tra Origin, cookie phiên
  S->>D: Đọc bản đang lưu
  D-->>S: Dữ liệu cũ
  S->>S: Gộp dữ liệu (deep_merge), kiểm tra quyền (can)
  alt Được phép
    S->>D: Ghi bản mới
    S-->>C: 200
  else Bị từ chối
    S-->>C: 403 hoặc 409, kèm lý do
    C-->>A: Báo lỗi
    A->>C: Tải lại bản của máy chủ (recoverFromSaveError)
    A-->>U: Hiện thông báo lỗi
  end
```

Điểm cần nhớ: giao diện **hiện trước, lưu sau**. Khi máy chủ từ chối, [`utils/sharedSync.js`](../../utils/sharedSync.js) tải lại bản đúng để màn hình không hiện dữ liệu chưa được lưu.

**Tin tức thời:** trang Liên hệ giữ một kết nối `GET /api/events` (SSE). Có tin mới, máy chủ đẩy xuống ngay qua `publish()`.

## 8. Xác thực và phân quyền

**Xác thực: "bạn là ai".**

| Biện pháp | Chi tiết |
|---|---|
| Lưu mật khẩu | PBKDF2-HMAC-SHA256, 200.000 vòng, muối riêng từng tài khoản; không lưu mật khẩu gốc |
| Cookie phiên | `HttpOnly` (JavaScript không đọc được), `SameSite=Lax`, `Secure` khi đi qua HTTPS |
| Chống gửi giả từ trang khác | Yêu cầu ghi có `Origin` khác tên miền của trang thì bị từ chối |
| Chống dò mật khẩu | Giới hạn số lần sai theo địa chỉ IP |
| Quên mật khẩu | Mã 6 số gửi về email đã xác minh, hết hạn sau 15 phút, tối đa 5 lần nhập |
| Đặt lại mật khẩu | Xóa mọi phiên đang mở của tài khoản |

**Phân quyền: "bạn được làm gì".** Hàm `can(op, col, id_, user, old, new)` xét: thao tác gì, trên loại dữ liệu nào, của ai, trước và sau khi sửa khác nhau thế nào.

- Vai trò đọc từ cơ sở dữ liệu, không tin vai trò do trình duyệt gửi lên.
- Loại dữ liệu không có trong danh sách thì **từ chối**.
- Giáo viên chỉ sửa được dữ liệu của môn, lớp mình dạy (`teacher_shared_ok()`).
- Sinh viên không nhận được đáp án trắc nghiệm (`quizzes_for()`); điểm do máy chủ chấm (`grade_quiz()`).

**Khác nhau giữa mã và bản đang chạy:** quy tắc "sinh viên chỉ đọc được hồ sơ của mình và tên giáo viên dạy mình" (hàm `user_list()`, PR #148) **đã có trên `master` nhưng chưa triển khai**. Trên web hiện nay, sinh viên đăng nhập vẫn lấy được toàn bộ danh sách tài khoản.

Tệp `firestore.rules` là đặc tả phân quyền cũ thời Firebase, đã xóa ở PR #137 sau khi đối chiếu đủ sang kiểm thử máy chủ ([biên bản](../kiem-thu/kiem-thu-tu-dong-cong-cu.md#kiem-thu-bo-rules-firestore-tuan-10)). Một số chú thích trong mã còn nhắc tên tệp này.

Ma trận quyền theo trang: [Thiết kế 03](03-phan-quyen-chuc-nang-moi.md).

## 9. Mô hình lưu trữ dữ liệu

Tệp `studytask.db` có hai kiểu lưu.

**Bảng quan hệ**, cho dữ liệu cần tra cứu chặt:

| Bảng | Nội dung |
|---|---|
| `accounts`, `sessions` | Tài khoản, phiên đăng nhập |
| `contact_email`, `codes` | Email đã liên kết, mã xác minh |
| `chat`, `chat_files` | Tin nhắn và tệp đính kèm |
| `submission_files` | Ai nộp tệp nào, cho bài nào |

**Bảng `docs(col, id, data)`**, mỗi dòng là một tài liệu JSON:

| `col` / `id` | Nội dung |
|---|---|
| `user/{uid}` | Hồ sơ, vai trò, môn học |
| `userData/{uid}` | Dữ liệu cá nhân, trạng thái nộp bài (`homeworkSubs`) |
| `activities/{uid}` | Nhật ký học tập |
| `sharedData/global` | Dữ liệu chung: môn, deadline, bài tập, đề (không đáp án), tài liệu, lịch, tin, điểm |
| `quizKeys`, `quizResults`, `quizArchive`, `quizBank` | Đáp án, kết quả, bản lưu, kho đề |
| `examKeys`, `examSessions` | Mã phòng thi, phiên thi |
| `gradingPolicies`, `gradingColumns` | Quy chế điểm, cột điểm được tính |
| `curriculum`, `theses`, `graduationApps` | Chương trình đào tạo, khóa luận, phiếu xét tốt nghiệp |
| `tuition`, `financeConfig`, `settings`, `libraryBooks` | Học phí, đơn giá, cấu hình, danh mục sách |

Các loại bắt đầu bằng `quiz` và `exam` không đọc, ghi được qua `/api/doc`, chỉ qua API riêng.

**Tệp trên đĩa** (`/var/lib/studytask`):

| Thư mục | Nội dung | Ai tải được |
|---|---|---|
| `uploads/` | Tài liệu môn, ảnh đại diện, bìa sách | Ai có đường dẫn |
| `uploads/submissions`, `graduation`, `notices` | Bài nộp, minh chứng, công văn | Đã đăng nhập và đúng quyền, qua API |
| `chat-files/` | Tệp gửi trong Liên hệ | Người trong cuộc trò chuyện |
| `library/books/` | Sách PDF | Đã đăng nhập |

Dữ liệu phần lớn ở dạng JSON vì khi chuyển từ Firebase, nhóm giữ nguyên cấu trúc để không phải viết lại các trang.

## 10. Quy trình triển khai

**Đưa mã vào `master`:** tạo nhánh → mở pull request → CI đạt → thành viên khác duyệt → gộp bằng merge commit. Quy ước: [quy-uoc/01](../quy-uoc/01-quy-uoc-pull-request-va-gop-nhanh.md).

**Đưa `master` lên máy chủ:** làm bằng tay, vì máy chủ không có Node nên phải dựng giao diện ở máy cá nhân.

| Bước | Nơi làm | Nội dung |
|---|---|---|
| 1 | Máy cá nhân | Chạy [`scripts/van-hanh/trien-khai-tu-may-ca-nhan.ps1`](../../scripts/van-hanh/trien-khai-tu-may-ca-nhan.ps1): dựng giao diện (`npm ci`, `npm run build`), đóng gói, chép qua SSH |
| 2 | Máy chủ | Chạy `sudo bash deploy/deploy.sh --prebuilt` ([tệp](../../deploy/deploy.sh)): cài API, khởi động lại dịch vụ, thay giao diện, nạp lại nginx |
| 3 | Máy cá nhân | So mã băm SHA256 giữa máy chủ và bản vừa dựng |
| 4 | Repo | Ghi biên bản vào [`docs/van-hanh/`](../van-hanh/), ví dụ [biên bản 18](../van-hanh/trien-khai-may-chu.md#18-bien-ban-trien-khai-5d1208c-03-12) |

**Quay về bản trước:** giao diện cũ giữ ở `/var/www/studytask.prev`.

**Sao lưu:** [`deploy/backup/`](../../deploy/backup/) chạy 03:00 mỗi ngày (giờ Việt Nam), giữ 14 bản ngày và 8 bản tuần, có thử khôi phục. Bản mã hóa để ngoài máy chủ: [vận hành 15](../van-hanh/15-ban-sao-luu-ngoai-google-drive.md).

## 11. Quy trình kiểm thử

Mỗi pull request chạy tự động ([`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)):

| Job | Kiểm tra gì | Nguồn |
|---|---|---|
| `test` | ESLint, kiểm thử logic, dựng thử giao diện | `tests/logic.test.mjs` (244 ca), `tests/quizfile.test.mjs` (16), `tests/reports.test.mjs` (7), `tests/userdirectory.test.mjs` (10) |
| `server-tests` | API: quyền, đăng nhập, trắc nghiệm, nộp bài, sao lưu | 33 tệp `test_*` trong [`tests/server/`](../../tests/server/), mỗi tệp tự mở API với dữ liệu tạm |
| `e2e` | Ba luồng trên trình duyệt thật: đăng nhập, nộp bài, làm trắc nghiệm | [`tests/e2e/luong-chinh.spec.mjs`](../../tests/e2e/luong-chinh.spec.mjs) |
| `pr-guard` | Nhắc khi nhánh đích hoặc thứ tự gộp sai | [`.github/workflows/pr-guard.yml`](../../.github/workflows/pr-guard.yml) |

**Kiểm thử logic nằm ở thư mục `tests/`**, không nằm trong `tests/server/`.

Ngoài CI: `tests/server/smoke_live.py` chạy trên web thật sau khi triển khai; kiểm thử tay có biên bản trong [`docs/kiem-thu/`](../kiem-thu/).

## 12. Bảng phân công module

> **Bản chốt, có hiệu lực từ 18/12/2026** (việc 12 tuần 11). Bảng giữ nguyên bản đề xuất ngày 10/12; mục 12.3 ghi kết quả xác nhận, mục 12.4 bổ sung các tệp mới từ PR tuần 11. Đề xuất ban đầu dựa trên ai viết và sửa nhiều, ai thiết kế, ai kiểm thử, và chia để mỗi người có phần trình bày rõ. "Phụ trách" ở đây là **người giải thích module khi được hỏi**, không có nghĩa tự viết toàn bộ.

### 12.1. Bảng phân công

Tên tệp không ghi đuôi đều là `.js`.

| Module | Thư mục/tệp chính | Chức năng | Người phụ trách | Nội dung cần giải thích |
|---|---|---|---|---|
| **M1.** Khung giao diện và lớp gọi API | `index.html`, `main.jsx`, `app`, `style.css`, `vite.config.js`; `utils/`: `firebase`, `store`, `sharedSync`, `userDirectory`, `helpers`, `constants`, `roleText`, `reactGlobal`, `scope`, `sanitize`; `components/`: `Navbar`, `Sidebar.jsx`, `SettingsDrawer`, `ConfirmModal.jsx`, `ActionMenu`, `Portal`, `UserAvatar`, `TermFilter`, `SortControl`; `utils/sortList` | Khởi động, chọn trang theo vai trò, tải và lưu dữ liệu | Trương Thanh Vui | Ứng dụng khởi động thế nào; vì sao `firebase.js` không còn Firebase; hiện trước lưu sau |
| **M2.** API máy chủ và lưu trữ | `server/studytask_api.py` (trừ phần thuộc M3) | Nhận yêu cầu, đọc ghi SQLite, quản lý tệp | Trương Thanh Vui | Đường đi của một yêu cầu; vì sao SQLite và Python thuần |
| **M3.** Phân quyền và bảo vệ dữ liệu | `can()`, `teacher_shared_ok()`, `check_subject_removal()`, `activity_write_ok()`, `user_list()` trong `server/studytask_api.py` | Quyết định ai được đọc, ghi gì | Nguyễn Thanh Tùng | Cách `can()` xét quyền; vì sao không chỉ ẩn nút ở giao diện |
| **M4.** Tài khoản, hồ sơ, email | `components/Login`, `components/AccountCards`, `pages/Profile`; `scripts/`: `assign_avatars.py`, `generate_avatars.py`, `prepare_avatars.ps1` | Đăng nhập, hồ sơ, email cá nhân, quên mật khẩu | Nguyễn Thanh Tùng | Luồng đăng nhập; xác minh email; hồ sơ nào bị khóa |
| **M5.** Môn học, bài tập, nộp bài | `pages/Subjects`; `cancel_submission()` và `/api/upload` ở máy chủ | Môn, tài liệu, giao bài, nộp và hủy nộp | Nguyễn Thanh Tùng | Luồng nộp bài; kiểm tra tệp; hủy nộp xóa những gì |
| **M6.** Dashboard, Deadline, Thống kê, PWA | `pages/`: `Dashboard`, `Deadlines`, `Statistics`; `utils/dashboard`, `utils/pwa`, `utils/loadChart`, `utils/notifications`; `public/sw.js`, `public/manifest.json`; `components/ChatNotifier.jsx` | Tổng quan, nhắc hạn, biểu đồ, cài như ứng dụng | Nguyễn Thanh Tùng | Nguồn của từng con số; giới hạn của nhắc hạn |
| **M7.** Trắc nghiệm | `pages/Quiz`, `pages/QuizTools`; `utils/quizFile`, `utils/quizScores` | Soạn đề, làm bài, chấm điểm | Trần Đức Tùng | Vì sao tách đáp án; vòng đời đề; máy chủ chấm điểm |
| **M8.** Lịch học, lịch thi, thi trực tuyến | `pages/`: `Schedule`, `MonthCalendar`, `ExamRoom`; `utils/periods`, `utils/exams`, `utils/scheduleSearch` | Thời khóa biểu, lịch thi, phòng thi | Trương Thanh Vui | Lọc lịch theo lớp; mã phòng thi; khung giờ thi |
| **M9.** Quy chế điểm, sổ điểm, danh sách lớp | `pages/`: `GradingPolicy`, `Reports`, `Directory`; `components/`: `GradeBook`, `GradeGrid`, `AllStudents`, `ClassImportModal`, `SubjectPicker`; `utils/`: `grading`, `gradeGrid`, `classImport` | Tỉ lệ điểm, nhập điểm, quản lý lớp, nhập danh sách | Trần Đức Tùng | Công thức điểm; kiểm tra tỉ lệ; nhập lớp từ CSV |
| **M10.** Học phí, chương trình đào tạo | `pages/Tuition`, `pages/Curriculum`; `utils/tuition`, `utils/curriculum`; `scripts/seed_curriculum.py`, `scripts/seed_semester.py` | Tính học phí, khung chương trình | Trần Đức Tùng | Cách tính học phí; kiểm tra khung chương trình |
| **M11.** Xét tốt nghiệp, bảng điểm, khóa luận | `pages/`: `Graduation`, `Transcript`, `Theses`, `LibraryTheses`; `components/GraduationDetail`; `utils/graduationAudit`, `utils/transcript`, `utils/theses` | Kiểm tra điều kiện, duyệt phiếu, bảng điểm | Trương Thanh Vui | Điều kiện tốt nghiệp; trạng thái phiếu; cách gộp bảng điểm |
| **M12.** Liên hệ, tin tức, biểu mẫu, thư viện | `pages/`: `Contact`, `News`, `Forms`, `Library.jsx`, `LibraryBooks`; `components/ContactButton`, `components/PushToggle`; `utils/`: `chat`, `contact`, `notices`, `library`, `webpush`; `server/webpush.py`; các script thư viện trong `scripts/` | Nhắn tin, đăng tin, đọc sách | Trương Thanh Vui | SSE; ai đọc được hộp thư nào; PDF được bảo vệ thế nào |
| **M13.** Tiện ích học tập | `pages/Tools`; `components/`: `ToolCard.jsx`, `QuickNote`, `StudyPlanner`; `utils/`: `fileTools`, `studyTools`, `quickNote` | Ghi chú, lập kế hoạch, công cụ tệp | Trần Đức Tùng | Công cụ nào chạy hẳn trong trình duyệt |
| **M14.** Quản trị, dữ liệu cũ | `pages/Admin`; `components/AccountManager`, `components/OldDataPanel`; `utils/adminFilter`, `utils/systemStats` | Quản lý tài khoản, dọn dữ liệu cũ | Trương Thanh Vui | Đặt lại mật khẩu; xem trước rồi mới dọn |
| **M15.** Hạ tầng, triển khai, sao lưu | `deploy/`, `scripts/van-hanh/`, `docs/van-hanh/` | Máy chủ, nginx, tunnel, triển khai, sao lưu | Trương Thanh Vui | Đường đi từ Internet vào máy chủ; triển khai; khôi phục |
| **M16.** Kiểm thử tự động và CI | `.github/workflows/`, `tests/`, `playwright.config.mjs`, `eslint.config.js`, `scripts/loadtest_studytask.py` | Kiểm tra tự động mỗi pull request | Trần Đức Tùng | Ba job kiểm tra gì; vì sao cần cả ba |

**Tổng hợp:** Nguyễn Thanh Tùng: M3, M4, M5, M6. Trần Đức Tùng: M7, M9, M10, M13, M16. Trương Thanh Vui: M1, M2, M8, M11, M12, M14, M15.

### 12.2. Căn cứ và mức chắc chắn

| Module | Căn cứ | Mức (khi đề xuất 10/12) | Người hỗ trợ trả lời |
|---|---|---|---|
| M1 | Trương Thanh Vui làm PR #26, #103–#105; Nguyễn Thanh Tùng làm `sharedSync.js` (PR #72) | Rõ | Nguyễn Thanh Tùng |
| M2 | Trương Thanh Vui chuyển máy chủ ở PR #26 | Rõ | Nguyễn Thanh Tùng |
| M3 | Nguyễn Thanh Tùng làm PR #31, #50, #52, #56, #67, #72, #148; Trương Thanh Vui làm phần lọc theo môn (PR #42, #45) | Rõ | Trương Thanh Vui |
| M4 | Nguyễn Thanh Tùng làm hồ sơ và email (PR #6, #51, #73); Trương Thanh Vui viết phần đăng nhập gốc (PR #26–#29) | Một phần | Trương Thanh Vui |
| M5 | Nguyễn Thanh Tùng làm nộp và hủy nộp (PR #89, #90, #109, #119) | Một phần | Trương Thanh Vui |
| M6 | Nguyễn Thanh Tùng làm PWA, Deadline, sửa số liệu (PR #127, #138, #140, #142, #144); Trương Thanh Vui làm Dashboard, Thống kê (PR #112, #131) | Một phần | Trương Thanh Vui |
| M7 | Trần Đức Tùng thiết kế, sửa lỗi, kiểm thử (PR #24, #64, #69, #83); **mã do Trương Thanh Vui viết phần lớn** (PR #40, #43) | Cần xác nhận | Trương Thanh Vui |
| M8 | Trương Thanh Vui làm PR #9, #61, #63 | Rõ | – |
| M9 | Trần Đức Tùng làm logic điểm, nhập lớp, ô chọn môn (PR #2, #87, #108, #145); Trương Thanh Vui làm sổ điểm, quản lý lớp (PR #9, #84, #110, #114, #115), Nguyễn Thanh Tùng góp PR #68 | Một phần | Trương Thanh Vui |
| M10 | Trần Đức Tùng viết logic (PR #2) và kiểm thử quyền (PR #137); Trương Thanh Vui viết trang (PR #9) | Cần xác nhận | Trương Thanh Vui |
| M11 | Trương Thanh Vui làm PR #9, #114–#116 | Rõ | Trần Đức Tùng (logic điểm) |
| M12 | Trương Thanh Vui làm PR #26, #70, #78, #136, #139 | Rõ | – |
| M13 | Trần Đức Tùng làm PR #71, #94; Trương Thanh Vui làm ghi chú, kế hoạch (PR #95) | Một phần | Trương Thanh Vui |
| M14 | Trương Thanh Vui làm PR #92, #114 | Rõ | Nguyễn Thanh Tùng |
| M15 | Trương Thanh Vui làm gần hết `deploy/` và các biên bản | Rõ | – |
| M16 | Trần Đức Tùng làm CI và e2e (PR #22, #135, #137); nhiều ca kiểm thử do người làm chức năng viết | Rõ | Trương Thanh Vui |

### 12.3. Kết quả xác nhận (18/12/2026)

**Nhóm đã xác nhận bảng phân công**: cả ba thành viên đồng ý giữ nguyên bảng 12.1 (Nguyễn Thanh Tùng ghi nhận ngày 18/12/2026). Với quy mô sản phẩm (đồ án tốt nghiệp hệ không chính quy, 3 sinh viên), nhóm ghi nhận xác nhận chung này, không lập phiếu xác nhận riêng từng người. Các câu hỏi dưới đây được nêu khi đề xuất (10/12).

| Người | Câu hỏi khi đề xuất | Kết quả |
|---|---|---|
| Nguyễn Thanh Tùng | Nhận giải thích M5 (cả trang Môn học) và M6 (cả Dashboard, Thống kê)? | Đồng ý |
| Trần Đức Tùng | Nhận M7, M10 và phần sổ điểm của M9, dù phần lớn mã giao diện do Trương Thanh Vui viết? | Đồng ý. Trương Thanh Vui vẫn là người hỗ trợ trả lời (mục 12.2) |
| Trương Thanh Vui | Đồng ý giao M7, M10, sổ điểm (M9), phần đăng nhập (M4) cho hai bạn giải thích? Bảy module có quá nhiều không? | Đồng ý giao; giữ bảy module |
| Cả nhóm | Chấp nhận bảng này làm phân công chính thức? | Đồng ý, có hiệu lực từ 18/12/2026 |

### 12.4. Mã thay đổi từ khi đề xuất đến khi chốt

Đối chiếu các pull request có sửa mã, gộp từ 14/12 đến 18/12/2026 (#152–#175). Các tệp mới đã được thêm vào đúng module ở bảng 12.1; người phụ trách không đổi.

| Module | Pull request (người làm) | Tệp mới đưa vào bảng 12.1 |
|---|---|---|
| M1 | #174 sắp xếp danh sách lớn (Trương Thanh Vui) | `components/SortControl`, `utils/sortList` |
| M2, M3 | #152 máy chủ kiểm tra tỉ lệ quy chế điểm (Trần Đức Tùng); #153 máy chủ kiểm tra cấu trúc dữ liệu chung (Nguyễn Thanh Tùng); #155 giảm bộ nhớ API (Trương Thanh Vui) | – |
| M6 | #164 giảm LCP, nạp Chart.js khi cần (Nguyễn Thanh Tùng); #167 chuông thông báo (Trương Thanh Vui) | `utils/loadChart`, `utils/notifications` |
| M8 | #171 tìm theo từ khóa ở Xếp lịch (Nguyễn Thanh Tùng); #172 lịch tháng (Trần Đức Tùng) | `utils/scheduleSearch` |
| M9, M11 | #156, #157, #160, #162 điểm thành phần, bảng điểm (Trương Thanh Vui); #158, #159, #161 khóa luận (Trương Thanh Vui) | `pages/LibraryTheses`, `utils/theses` |
| M12 | #168 Web Push cho tin nhắn Liên hệ (Trương Thanh Vui); #173 tìm kiếm Tin tức (Trần Đức Tùng) | `server/webpush.py`, `components/PushToggle`, `utils/webpush` |
| M14 | #169 lọc theo lớp ở Quản lý tài khoản (Nguyễn Thanh Tùng) | – |
| M16 | #154 Playwright luồng giáo viên (Trần Đức Tùng) | – |

Nhiều thay đổi tuần 11 do người không phụ trách module đó làm (ví dụ #157 điểm thành phần thuộc M9 do Trương Thanh Vui làm). "Phụ trách" vẫn là người giải thích module khi được hỏi (mục 12); người làm thay đổi là người hỗ trợ trả lời phần đó.

## 13. Hướng dẫn giải thích module cho từng thành viên

Mỗi người chuẩn bị kỹ **hai module** dưới đây. Khi trình bày, mở sẵn tệp và tìm theo tên hàm.

### 13.1. Nguyễn Thanh Tùng: phân quyền (M3) và nộp bài (M5)

**Module chính: M3. Phân quyền và bảo vệ dữ liệu**

| Mục | Nội dung |
|---|---|
| Mục đích | Mỗi người chỉ đọc, ghi đúng dữ liệu của mình, kể cả khi bỏ qua giao diện và gọi thẳng API |
| Luồng hoạt động | Yêu cầu tới → `need_user()` hoặc `current_user()` xác định ai từ cookie → đọc bản cũ → gộp bản mới → `can()` so bản cũ với bản mới → cho ghi hoặc trả 403 |
| Tệp chính | [`server/studytask_api.py`](../../server/studytask_api.py): `can()`, `shared_write_ok()`, `teacher_shared_ok()`, `check_subject_removal()`, `activity_write_ok()`, `user_list()` |
| Dữ liệu vào | Thao tác, loại dữ liệu, mã tài liệu, người dùng, bản cũ, bản mới |
| Dữ liệu ra | Cho phép hoặc lỗi: 401 chưa đăng nhập, 403 không có quyền, 409 môn còn dữ liệu nên không xóa được |
| API liên quan | `/api/doc/*` |
| Cách kiểm thử | `test_activities.py`, `test_teacher_shared.py`, `test_subject_removal.py`, `test_shared_scope.py`, `test_class_scope.py`, `test_user_list_scope.py` trong `tests/server/` |
| Quyết định thiết kế | (1) Kiểm tra ở máy chủ, vì ẩn nút không ngăn được người gọi thẳng API. (2) Mặc định từ chối loại dữ liệu lạ. (3) So bản cũ và mới, vì dữ liệu chung nằm trong một tài liệu: phải biết giáo viên đã đổi phần nào |

Câu hỏi dễ gặp:

- *Sinh viên sửa vai trò của mình thành admin được không?* Không. Nhánh `user` trong `can()` chỉ cho chủ tài khoản sửa số điện thoại (với sinh viên, giáo viên); vai trò chỉ Admin sửa.
- *Giáo viên A xóa bài tập của môn giáo viên B được không?* Không. `teacher_shared_ok()` từ chối khi có thay đổi ở môn không thuộc `subjectIds` của người đó.
- *Hiện còn lỗ hổng nào?* Bản đang chạy còn cho sinh viên đọc toàn bộ danh sách tài khoản; `master` đã sửa (PR #148), chờ triển khai.

**Module thứ hai: M5. Nộp và hủy nộp bài**

| Mục | Nội dung |
|---|---|
| Mục đích | Sinh viên nộp tệp, đổi tệp hoặc hủy nộp; giáo viên tải bài về chấm |
| Luồng hoạt động | Chọn tệp → trình duyệt kiểm tra đuôi và dung lượng → tải lên → máy chủ kiểm tra lại → lưu tệp → ghi trạng thái ([sơ đồ tuần tự](<../so do/2b. Sơ đồ tuần tự – Nộp bài tập.png>)) |
| Tệp chính | [`pages/Subjects.js`](../../pages/Subjects.js), [`utils/firebase.js`](../../utils/firebase.js) (`uploadFile`, `cancelHomeworkSubmission`), `cancel_submission()` ở máy chủ |
| Dữ liệu vào | Tệp (tối đa 15 MB, đúng loại giáo viên chọn), mã bài tập |
| Dữ liệu ra | Đường dẫn tệp, dòng trong `submission_files`, trạng thái trong `userData.homeworkSubs`, sự kiện trong `activities` |
| API liên quan | `POST /api/upload?hw=…`, `DELETE /api/homework/{id}/submission`, `POST /api/homework/{id}/submission/prune` |
| Cách kiểm thử | `tests/server/test_submit.sh`; ca "sinh viên nộp bài PDF" trong `tests/e2e/luong-chinh.spec.mjs` |
| Quyết định thiết kế | (1) Kiểm tra cả ở máy chủ, gồm những byte đầu tệp, vì đuôi tệp đổi được. (2) Hủy nộp có API riêng chạy trong một giao dịch, vì cách ghi gộp không xóa được dữ liệu |

### 13.2. Trần Đức Tùng: quy chế điểm, nhập lớp (M9) và kiểm thử, CI (M16)

**Module chính: M9. Quy chế điểm và nhập danh sách lớp**

| Mục | Nội dung |
|---|---|
| Mục đích | Tính điểm môn theo tỉ lệ do Phòng Đào tạo quy định; tạo tài khoản cả lớp từ một danh sách |
| Luồng: điểm | Đào tạo đặt tỉ lệ → `validatePolicy()` kiểm tra → lưu `gradingPolicies` → giáo viên chọn cột, nhập điểm → `evaluateStudentSubject()` tính điểm môn |
| Luồng: nhập lớp | Dán danh sách hoặc chọn CSV → `parseClassList()` đọc, `validateRow()` kiểm tra từng dòng → gửi máy chủ → máy chủ kiểm tra lại, tạo tài khoản, trả kết quả từng dòng |
| Tệp chính | [`utils/grading.js`](../../utils/grading.js), [`utils/classImport.js`](../../utils/classImport.js), [`pages/GradingPolicy.js`](../../pages/GradingPolicy.js), [`components/GradeBook.js`](../../components/GradeBook.js), [`components/ClassImportModal.js`](../../components/ClassImportModal.js) |
| Dữ liệu vào | Tỉ lệ bốn thành phần (chuyên cần, bài tập, giữa kỳ, cuối kỳ), điểm từng cột; danh sách mã SV, họ tên, lớp, khóa |
| Dữ liệu ra | Điểm môn, điểm tạm tính khi còn thiếu; danh sách đã tạo, đã có, không hợp lệ |
| API liên quan | `/api/doc/gradingPolicies/{id}`, `/api/doc/gradingColumns/{id}`, `/api/doc/sharedData/global` (khóa `grades`), `GET /api/quiz/results`, `POST /api/admin/import-students` |
| Cách kiểm thử | `tests/logic.test.mjs` (các nhóm "Quy chế điểm"), `test_import_students.py`, `test_module_roles.py`, `test_quiz_results_nguon_diem.py` trong `tests/server/` |
| Quyết định thiết kế | (1) Công thức tách khỏi giao diện để kiểm thử tự động. (2) Trọng số lưu số nguyên phần trăm để tổng đúng 100. (3) Thiếu điểm thì không ra điểm môn, chỉ hiện điểm tạm tính. (4) Nhập CSV, chưa đọc `.xlsx` ([lý do](../phan-tich/05-danh-gia-kha-thi-doc-xlsx.md)) |

Câu hỏi dễ gặp:

- *Công thức điểm môn?* Tổng của (trọng số × điểm thành phần), tổng trọng số 100%. Điểm bài tập là trung bình có hệ số, có thể bỏ bài thấp nhất (`homeworkScore()`).
- *Đặt cuối kỳ 90% được không?* Không. `validatePolicy()` so với giới hạn từng nhóm môn trong `LIMITS`; môn lý thuyết cuối kỳ chỉ 50–70%. Việc kiểm tra này nằm ở **giao diện**; máy chủ chỉ kiểm tra vai trò người ghi.
- *Nhập trùng mã sinh viên thì sao?* Trùng trong danh sách thì báo lỗi dòng đó; đã có tài khoản thì bỏ qua, không ghi đè.

**Module thứ hai: M16. Kiểm thử tự động và CI**

| Mục | Nội dung |
|---|---|
| Mục đích | Phát hiện lỗi trước khi mã vào `master` |
| Luồng hoạt động | Mở hoặc cập nhật pull request → GitHub Actions chạy song song `test`, `server-tests`, `e2e` → kết quả hiện trên pull request |
| Tệp chính | [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml), [`tests/`](../../tests/), [`playwright.config.mjs`](../../playwright.config.mjs) |
| Dữ liệu vào | Mã của nhánh; dữ liệu tạm do kiểm thử tự tạo |
| Dữ liệu ra | Đạt hoặc lỗi từng job |
| API liên quan | Gọi API thật trên dữ liệu tạm, không đụng web thật |
| Cách kiểm thử | `npm run test:logic`, `python3 tests/server/test_activities.py`, `npm run test:e2e` trên máy; xem tab Checks của pull request ([tài liệu e2e](../kiem-thu/kiem-thu-e2e-playwright.md)) |
| Quyết định thiết kế | (1) Ba lớp: logic nhanh, API kiểm tra quyền, e2e kiểm tra cả hệ thống ghép lại. (2) CI chỉ có quyền đọc, không triển khai |

### 13.3. Trương Thanh Vui: API máy chủ (M2) và hạ tầng (M15)

**Module chính: M2. API máy chủ và lưu trữ**

| Mục | Nội dung |
|---|---|
| Mục đích | Một cửa duy nhất để đọc, ghi dữ liệu và tệp |
| Luồng hoạt động | nginx chuyển `/api/…` → `dispatch()` kiểm tra nguồn gửi và giữ khóa → `route()` chọn xử lý → `doc_get()`, `doc_put()` đọc ghi SQLite → trả JSON |
| Tệp chính | [`server/studytask_api.py`](../../server/studytask_api.py): `Handler`, `dispatch()`, `route()`, `db()`, `doc_get()`, `doc_put()`, `deep_merge()` |
| Dữ liệu vào | Yêu cầu HTTP kèm cookie, JSON hoặc tệp |
| Dữ liệu ra | JSON hoặc tệp; lỗi có dạng `{error: {code, message}}` |
| API liên quan | Toàn bộ `/api/*` (mục 5.3) |
| Cách kiểm thử | Job `server-tests`; trên web thật: `tests/server/smoke_live.py` |
| Quyết định thiết kế | (1) Python thuần, SQLite: không phải cài thêm gói, sao lưu một tệp. (2) Giữ kiểu tài liệu JSON để không viết lại giao diện khi bỏ Firebase. (3) Khóa chung để hai yêu cầu ghi không chồng nhau, đổi lại xử lý lần lượt |

Câu hỏi dễ gặp:

- *Vì sao bỏ Firebase?* Để không còn lưu mật khẩu dạng đọc được, xử lý được ở máy chủ (gửi email, kiểm tra quyền, chấm điểm) và tự chủ dữ liệu. Lý do đầy đủ: [Thiết kế 06](06-chuyen-firebase-sang-may-chu-rieng.md).
- *Hai người cùng sửa một mục thì sao?* Máy chủ không so phiên bản: người lưu sau thắng trong cùng một nhóm dữ liệu. Đây là giới hạn đã biết (mục 14).
- *Vì sao không dùng MySQL?* Quy mô hiện tại một máy chủ, một tiến trình; SQLite đủ dùng và sao lưu đơn giản.

**Module thứ hai: M15. Hạ tầng, triển khai, sao lưu**

| Mục | Nội dung |
|---|---|
| Mục đích | Giữ web chạy, cập nhật an toàn, khôi phục được |
| Luồng hoạt động | Người dùng → Cloudflare → `cloudflared` → nginx → API hoặc giao diện; triển khai theo mục 10 |
| Tệp chính | [`deploy/deploy.sh`](../../deploy/deploy.sh), [`deploy/nginx-studytask.conf`](../../deploy/nginx-studytask.conf), [`deploy/studytask-api.service`](../../deploy/studytask-api.service), [`deploy/backup/`](../../deploy/backup/) |
| Dữ liệu vào | `master` đã gộp, bản giao diện đã dựng |
| Dữ liệu ra | Dịch vụ đang chạy, biên bản triển khai, bản sao lưu |
| API liên quan | Không có API riêng; nginx chuyển tiếp `/api/` |
| Cách kiểm thử | `deploy/health-check.sh`, so mã băm sau khi cài, `tests/server/test_backup_library.sh`, `deploy/backup/studytask-restore-test.sh` |
| Quyết định thiết kế | (1) Cloudflare Tunnel để không mở cổng router và có sẵn HTTPS. (2) Triển khai bằng tay, vì máy chủ chỉ nhận SSH trong mạng nội bộ và không có Node. (3) Giữ bản trước để quay về nhanh |

## 14. Giới hạn và quyết định kỹ thuật hiện tại

### 14.1. Giới hạn

| Giới hạn | Ảnh hưởng | Hướng xử lý |
|---|---|---|
| Một máy chủ, không dự phòng | Máy hỏng hoặc mất điện thì web ngừng | Có sao lưu và bản ngoài máy chủ; theo dõi bằng UptimeRobot |
| API xử lý lần lượt (khóa chung) | Chậm khi rất nhiều người dùng cùng lúc | Đủ cho quy mô hiện tại; lớn hơn phải đổi cách lưu |
| `sharedData/global` là một tài liệu, không so phiên bản | Hai người sửa cùng nhóm dữ liệu thì lần lưu sau đè lần trước | Tách thành tài liệu nhỏ hoặc thêm số phiên bản |
| Bản đang chạy chậm hơn `master` | Sinh viên còn đọc được danh sách tài khoản | Triển khai PR #148 |
| Nhân viên nhận toàn bộ dữ liệu chung | Giáo viên nhận cả điểm môn khác; việc lọc nằm ở giao diện | Lọc thêm ở máy chủ |
| Tài liệu môn, ảnh đại diện công khai theo đường dẫn | Có đường dẫn là tải được | Chuyển qua API nếu cần bảo mật |
| Quy chế điểm chỉ kiểm tra giới hạn ở giao diện | Đào tạo, Admin gọi thẳng API có thể lưu tỉ lệ sai | Kiểm tra thêm ở máy chủ |
| Bộ đếm đăng nhập sai nằm trong bộ nhớ | Khởi động lại API thì về 0 | Chấp nhận |
| Tin nhắn lưu dạng thường | Người có quyền trên máy chủ đọc được | Chấp nhận, hạn chế quyền máy chủ |
| Nhắc hạn chỉ chạy khi trang đang mở | Đóng trang thì không nhắc | Cần thông báo đẩy từ máy chủ |
| Bộ nhớ API tăng dần | 46 MB lên 146 MB, đo 10/12 ([báo cáo](../van-hanh/01-bao-cao-suc-khoe-may-chu.md)) | Đang theo dõi |
| e2e mới có ba luồng | Các trang khác dựa vào kiểm thử logic và kiểm thử tay | Thêm dần |

### 14.2. Quyết định kỹ thuật

| Quyết định | Vì sao | Đổi lại |
|---|---|---|
| Bỏ Firebase, dùng máy chủ riêng | Tự chủ dữ liệu, xử lý được ở máy chủ | Nhóm tự vận hành, tự sao lưu |
| API một tệp, Python thuần | Không phụ thuộc gói ngoài, dễ cài | Tệp dài (khoảng 3.000 dòng) |
| SQLite lưu JSON | Giữ cấu trúc cũ, chuyển nhanh | Không có ràng buộc và truy vấn như bảng quan hệ |
| Máy chủ chấm trắc nghiệm | Đáp án không gửi xuống trình duyệt của sinh viên | Phải có mạng mới nộp được |
| Chuyển sang JSX dần dần | Không phải sửa tất cả cùng lúc | Tạm thời có hai kiểu viết |
| Giữ tên `utils/firebase.js` | Không phải sửa hàng loạt `import` | Tên dễ gây hiểu nhầm |
| Triển khai bằng tay | An toàn, không mở máy chủ cho GitHub | Dễ quên, nên web có thể chậm hơn `master` |

Thư mục `reset-worker/` là bản thử Cloudflare Worker cũ ([Thiết kế 04](04-thu-cloudflare-worker-dat-lai-mat-khau.md)), **không chạy** trong hệ thống hiện tại.
