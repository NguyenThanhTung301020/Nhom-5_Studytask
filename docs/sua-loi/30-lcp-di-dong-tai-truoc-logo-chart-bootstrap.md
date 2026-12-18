# 30 – LCP di động: tải trước logo, nạp Chart.js khi cần, Bootstrap JS không chặn hiển thị

Việc 4 tuần 11 ([Bảng 2] mục 6; [D3] mục 9). Người thực hiện: Nguyễn Thanh Tùng, có dùng Claude Code. Ngày 15/12/2026.

## Vấn đề

Lần đo tuần 10 ([kiểm thử Lighthouse tuần 10](../kiem-thu/kiem-thu-lighthouse-tuan-10.md), 07/12/2026) cho kết quả LCP di động 3,46 s, chưa tốt hơn số cũ 2,9 s.

## Nguyên nhân (đo lại 15/12/2026 trên `https://sutdytask.io.vn/`, trước khi sửa)

Căn cứ lấy từ các mục "LCP breakdown", "LCP request discovery", "Render-blocking requests" và "Network requests" trong báo cáo Lighthouse:

- **Phần tử LCP là ảnh logo ở trang đăng nhập** (`div.login-card … img.app-logo`, `logo.png`, 96×96), cả trên di động và máy tính.
- **Logo được phát hiện muộn.** Lighthouse báo "Request is discoverable in initial document: không", vì ảnh do React vẽ. Trình duyệt chỉ yêu cầu `logo.png` ở mốc khoảng 589 ms, sau khi đã tải xong CSS, gói JS chính, `bootstrap.bundle.min.js` và `chart.umd.min.js`. Riêng khoảng chờ trước khi tải logo ("resource load delay") chiếm khoảng 350 ms trên di động.
- **`chart.umd.min.js` (60 KB nén) và `bootstrap.bundle.min.js` (21 KB nén) là thẻ `<script>` đồng bộ** trong `index.html`, nằm trong danh sách "chặn hiển thị" ở mọi trang, kể cả trang đăng nhập.
  - Chart.js chỉ có trang Thống kê (`pages/Statistics.js`) dùng. Trang chủ (Dashboard) và các trang khác không vẽ biểu đồ.
  - Mã giao diện **không gọi Bootstrap JS** (không có `window.bootstrap`, không có thuộc tính `data-bs-*`). Hộp thoại và menu đều do React điều khiển (`components/ActionMenu.js` ghi rõ điều này).

## Thay đổi

| Tệp | Thay đổi |
|---|---|
| `index.html` | Thêm `<link rel="preload" as="image" href="logo.png" fetchpriority="high">`. Đường dẫn giống hệt thẻ `<img>` của trang đăng nhập và thanh điều hướng, và giữ nguyên sau khi Vite dựng (`dist/index.html`, `dist/logo.png`). |
| `index.html` | Bootstrap JS: thêm `defer` (vẫn nạp, cùng phiên bản, chạy sau khi dựng xong trang). |
| `index.html` | Bỏ thẻ `<script>` Chart.js. |
| `utils/loadChart.js` (mới) | Nạp cùng tệp Chart.js 4.4.4 từ CDN khi được gọi. Nhiều lần gọi chỉ tải một lần; tải hỏng thì lần sau thử lại. |
| `pages/Statistics.js` | Gọi `loadChart()` khi mở trang, vẽ biểu đồ khi thư viện sẵn sàng. Nếu không tải được thì báo "Không tải được thư viện biểu đồ…" thay vì lỗi trắng trang. |
| `tests/loadchart.test.mjs` (mới), `package.json` | 4 ca kiểm thử cho `loadChart`, thêm vào `npm run test:logic`. |
| `tests/e2e/tai-trang-lcp.spec.mjs` (mới) | 2 ca e2e: trang đăng nhập và trang Thống kê. |

Không đổi giao diện, kiến trúc React/Vite, PWA (`manifest.json`, `sw.js`), và không thay thư viện.

## Số đo

### Điều kiện đo

- Lighthouse 13.7.0 và Chrome 158 chạy ẩn (headless), giống tuần 10. Chỉ đo hạng mục Performance.
- Di động: cấu hình mặc định của Lighthouse (giả lập máy di động, màn hình 412×823, mạng 4G chậm (RTT 150 ms, 1,6 Mbps), CPU chậm 4 lần, kiểu giả lập "simulate").
- Máy tính: `--preset=desktop`.
- Trang đăng nhập, chưa đăng nhập; mỗi lượt là một hồ sơ Chrome mới, không dùng cache.
- **5 lượt mỗi chế độ** (tuần 10 đo 3 lượt), ghi đủ từng lượt, lấy trung vị.
- Máy đo: Windows 11, cùng mạng gia đình.

Đo hai nơi:

1. **Trang thật** `https://sutdytask.io.vn/` (cùng trang với tuần 10), lúc 19:10 ngày 15/12/2026. Đây là số **trước khi sửa**; bản đang chạy chưa có thay đổi này.
2. **Bản dựng trên máy** (`npm run build`, rồi `vite preview`), đo lúc 19:29 ngày 15/12/2026:
   - "trước" là `master` `f39496a`;
   - "sau" là nhánh này;
   - hai bản chạy xen kẽ từng lượt, trên cùng máy và cùng thời điểm.

   Tài nguyên CDN (Bootstrap, Chart.js) vẫn tải từ `cdn.jsdelivr.net` thật. TTFB trên máy gần bằng 0, nên **chỉ so trước/sau với nhau, không so trực tiếp với số tuần 10**.

### Trang thật, trước khi sửa (15/12/2026)

| Chỉ số | Di động (5 lượt) | Trung vị | Máy tính (5 lượt) | Trung vị |
|---|---|---|---|---|
| Performance | 85; 87; 88; 88; 87 | **87** | 99; 99; 99; 99; 98 | **99** |
| LCP (s) | 3,60; 3,66; 3,57; 3,53; 3,53 | **3,57** | 0,83; 0,87; 0,83; 0,86; 0,95 | **0,86** |
| FCP (s) | 2,36; 2,31; 2,26; 2,33; 2,30 | 2,31 | 0,67; 0,73; 0,69; 0,70; 0,74 | 0,70 |
| TBT (ms) | 150; 20; 15; 40; 86 | 40 | 0 | 0 |
| CLS | 0 | 0 | 0 | 0 |
| TTFB (ms, "server response time") | 166; 226; 242; 163; 229 | 226 | 161; 164; 228; 265; 262 | 228 |
| Dung lượng tải (KiB) | 488–490 | 488 | 490 | 490 |

Số này gần với số tuần 10 (di động 89/100, LCP 3,46 s). Như vậy LCP di động trên trang thật vẫn ở khoảng 3,5 s trước khi sửa.

### Bản dựng trên máy, trước và sau khi sửa

| Chỉ số | Di động trước (5 lượt) | Trung vị | Di động sau (5 lượt) | Trung vị |
|---|---|---|---|---|
| Performance | 86; 87; 85; 87; 85 | **86** | 95; 96; 96; 96; 98 | **96** |
| LCP (s) | 3,31; 3,29; 3,58; 3,28; 3,50 | **3,31** | 2,74; 2,68; 2,70; 2,70; 1,67 | **2,70** |
| FCP (s) | 3,00; 2,98; 2,96; 2,96; 2,95 | 2,96 | 1,67; 1,66; 1,67; 1,66; 1,67 | 1,67 |
| TBT (ms) | 79; 43; 51; 29; 67 | 51 | 51; 52; 55; 15; 76 | 52 |
| CLS | 0 | 0 | 0 | 0 |
| Chờ trước khi tải logo (ms) | 316; 346; 316; 321; 320 | 320 | 16; 21; 33; 17; 28 | 21 |
| Chờ vẽ logo sau khi tải (ms) | 325; 419; 574; 352; 432 | 419 | 820; 760; 618; 630; 587 | 630 |
| Logo phát hiện trong HTML | không | | có | |
| Dung lượng tải (KiB) | 478–479 | 478 | 420–421 | 421 |

Lượt 5 của "di động sau" có LCP 1,67 s, bằng FCP. Lighthouse ghi nhận như vậy và mình không loại lượt này; trung vị không bị nó ảnh hưởng.

| Chỉ số | Máy tính trước (5 lượt) | Trung vị | Máy tính sau (5 lượt) | Trung vị |
|---|---|---|---|---|
| Performance | 99 (cả 5 lượt) | **99** | 100 (cả 5 lượt) | **100** |
| LCP (s) | 0,77; 0,78; 0,78; 0,80; 0,80 | **0,78** | 0,68; 0,64; 0,67; 0,66; 0,55 | **0,66** |
| FCP (s) | 0,70; 0,71; 0,68; 0,72; 0,72 | 0,71 | 0,57; 0,54; 0,55; 0,55; 0,55 | 0,55 |
| TBT (ms), CLS | 0; 0 | | 0; 0 | |

Thứ tự tải ở một lượt di động, tính từ lúc bắt đầu tải trang:

- **Trước khi sửa:**
  - `logo.png` bắt đầu tải ở 335 ms, sau `bootstrap.bundle.min.js` (45–247 ms) và `chart.umd.min.js` (45–256 ms).
  - Danh sách chặn hiển thị có `chart.umd.min.js` và `bootstrap.bundle.min.js`.
- **Sau khi sửa:**
  - `logo.png` bắt đầu tải ở 26 ms, trước mọi CSS và JS.
  - `bootstrap.bundle.min.js` chuyển sang ưu tiên thấp (Low).
  - `chart.umd.min.js` không còn được tải ở trang đăng nhập.
  - Danh sách chặn hiển thị chỉ còn 3 tệp CSS.

**Kết luận theo số đo:** trên cùng một máy và cùng điều kiện, LCP di động giảm từ 3,31 s xuống 2,70 s (khoảng −0,6 s), điểm tăng từ 86 lên 96. Máy tính giảm từ 0,78 s xuống 0,66 s.

Số đo trang thật sau khi triển khai ở mục dưới (18/12/2026): LCP di động 3,57 → 2,96 s.

### Trang thật sau khi triển khai (18/12/2026)

Đo lúc 09:33–09:35 ngày 18/12/2026 trên `https://sutdytask.io.vn/`, cùng cấu hình ở mục "Điều kiện đo", 5 lượt mỗi chế độ. Bản đang chạy: giao diện `bc4f71e` (đã gồm PR #164; `index.html` trên máy chủ cập nhật lần cuối 11:47 ngày 17/12/2026). Trang thật đã có thẻ tải trước `logo.png`, Bootstrap JS có `defer`, trang đăng nhập không còn tải `chart.umd.min.js`.

| Chỉ số | Di động (5 lượt) | Trung vị | Máy tính (5 lượt) | Trung vị |
|---|---|---|---|---|
| Performance | 89; 93; 94; 93; 94 | **93** | 99 (cả 5 lượt) | **99** |
| LCP (s) | 3,03; 2,96; 2,87; 2,98; 2,89 | **2,96** | 0,78; 0,81; 0,83; 0,84; 0,83 | **0,83** |
| FCP (s) | 2,00; 1,96; 1,83; 1,97; 1,85 | 1,96 | 0,60; 0,63; 0,63; 0,64; 0,63 | 0,63 |
| TBT (ms) | 171; 61; 36; 20; 16 | 36 | 0 | 0 |
| CLS | 0 | 0 | 0 | 0 |
| TTFB (ms, "server response time") | 238; 171; 241; 255; 175 | 238 | 169; 185; 184; 269; 242 | 185 |
| Chờ trước khi tải logo (ms) | 75; 34; 42; 48; 31 | 42 | 15; 24; 11; 52; 11 | 15 |
| Chờ vẽ logo sau khi tải (ms) | 1526; 744; 619; 766; 638 | 744 | 605; 659; 832; 635; 681 | 659 |
| Logo phát hiện trong HTML | có (cả 5 lượt) | | có (cả 5 lượt) | |
| Dung lượng tải (KiB) | 433–434 | 433 | 433–434 | 434 |

Trang thật trước khi sửa (15/12), di động: chờ trước khi tải logo 348 ms (trung vị), chờ vẽ logo sau khi tải 482 ms, logo không phát hiện trong HTML.

**So sánh trang thật trước → sau (trung vị):**

| | Trước (15/12) | Sau (18/12) |
|---|---|---|
| Di động: Performance | 87 | **93** |
| Di động: LCP | 3,57 s | **2,96 s** (−0,61 s) |
| Di động: FCP | 2,31 s | 1,96 s |
| Máy tính: Performance | 99 | 99 |
| Máy tính: LCP | 0,86 s | 0,83 s |

- Logo được tải ngay khi đọc HTML: chờ trước khi tải giảm từ 348 ms xuống 42 ms. Danh sách chặn hiển thị chỉ còn 3 tệp CSS (Bootstrap, Bootstrap Icons, CSS của ứng dụng).
- LCP di động 2,96 s: tốt hơn tuần 10 (3,46 s) và trước khi sửa (3,57 s), nhưng **chưa thấp hơn số cũ 2,9 s** và còn trên ngưỡng "tốt" 2,5 s. Phần lớn còn lại là chờ vẽ logo sau khi tải (744 ms), do 3 tệp CSS chặn hiển thị và gói JS chính.
- **Điều kiện không hoàn toàn giống lần trước:** Chrome tự cập nhật từ 158 lên 159; bản chạy ngày 18/12 còn gồm các thay đổi khác gộp sau 15/12 (gói JS chính khác). Vì vậy đây không phải phép so sánh chỉ khác đúng phần sửa. Phép so sánh chỉ khác phần sửa là bảng "Bản dựng trên máy" ở trên.

### Ảnh chụp báo cáo (lượt trung vị)

| | Di động | Máy tính |
|---|---|---|
| Trang thật, trước | ![](../kiem-thu/anh/lighthouse-tuan-11/1-trang-that-truoc-di-dong.png) | ![](../kiem-thu/anh/lighthouse-tuan-11/2-trang-that-truoc-may-tinh.png) |
| Trên máy, trước | ![](../kiem-thu/anh/lighthouse-tuan-11/3-may-truoc-di-dong.png) | ![](../kiem-thu/anh/lighthouse-tuan-11/5-may-truoc-may-tinh.png) |
| Trên máy, sau | ![](../kiem-thu/anh/lighthouse-tuan-11/4-may-sau-di-dong.png) | ![](../kiem-thu/anh/lighthouse-tuan-11/6-may-sau-may-tinh.png) |
| Trang thật, sau (18/12) | ![](../kiem-thu/anh/lighthouse-tuan-11/7-trang-that-sau-di-dong.png) | ![](../kiem-thu/anh/lighthouse-tuan-11/8-trang-that-sau-may-tinh.png) |

## Kiểm thử

| Lệnh | Kết quả |
|---|---|
| `npm run lint` | Đạt, 0 lỗi, 0 cảnh báo |
| `npm run test:logic` | 293/293 đạt, gồm 4 ca mới của `loadChart`: đã có thư viện thì không tải; gọi nhiều lần chỉ một thẻ `<script>`, đúng tệp 4.4.4, `async`; tải hỏng thì báo lỗi và lần sau thử lại; tải xong mà không có `window.Chart` thì báo lỗi |
| `npm run build` | Đạt. Cảnh báo "chunk lớn hơn 500 kB" đã có từ trước. `dist/index.html` có thẻ preload trỏ `logo.png`, Bootstrap JS có `defer`, không còn Chart.js |
| `npm run test:e2e` | 6/6 đạt ở 3/3 lượt khi chạy 1 worker (`--workers=1`). Chạy song song mặc định trên máy Windows: có lượt trượt vì trang chính không hiện kịp trong 5 s sau khi đăng nhập. `master` chạy song song cũng trượt 1/5 lượt (bài trắc nghiệm); thêm bài mới thì trượt thường hơn (3/5 lượt). Bài mới chạy riêng đạt 3/3. Máy chạy bằng Chrome đã cài (`channel: 'chrome'`) vì chưa tải trình duyệt của Playwright; CI dùng Chromium của Playwright, có chạy lại 1 lần khi trượt. |

Hai bài e2e mới:

- **Trang đăng nhập:**
  - không có yêu cầu nào tới Chart.js, `window.Chart` chưa có;
  - có đúng 1 thẻ preload, cùng địa chỉ với `<img>`;
  - logo chỉ được tải làm ảnh 1 lần;
  - Bootstrap JS có `defer` và vẫn nạp được (`window.bootstrap`).
- **Trang Thống kê (sinh viên):**
  - trang chính chưa tải Chart.js;
  - mở Thống kê thì tải đúng 1 lần, mọi `<canvas>` đều có biểu đồ;
  - rời trang rồi mở lại thì không tải thêm.

Kiểm tra thêm việc tải logo trùng: đo 15 lượt mỗi bản. Bản `master` và bản này đều tải nội dung `logo.png` 2 lần mỗi lượt: một lần cho ảnh, một lần cho favicon (`<link rel="icon">`, trình duyệt tải riêng). Preload không sinh thêm lượt tải nào.

## Giới hạn còn lại

- **LCP di động trên trang thật 2,96 s (trên máy 2,70 s)**, chưa thấp hơn số cũ 2,9 s và còn trên ngưỡng "tốt" 2,5 s của Lighthouse. Phần lớn còn lại là thời gian chờ vẽ logo sau khi tải (trang thật 744 ms, trên máy 630 ms). Trình duyệt phải chờ các tệp sau, nằm ngoài phạm vi việc này:
  - 3 tệp CSS chặn hiển thị: Bootstrap CSS và Bootstrap Icons CSS từ CDN, CSS của ứng dụng. Lighthouse ước tính tiết kiệm khoảng 1 s;
  - gói JS chính lớn hơn 500 kB (chưa tách theo trang).
- **Bootstrap JS vẫn được tải** (khoảng 21 KB nén) dù giao diện không dùng. Mình chỉ chuyển sang `defer` theo yêu cầu. Muốn bỏ hẳn thì nhóm cần xác nhận không có trang nào sắp dùng.
- **Mở Thống kê lần đầu, biểu đồ hiện chậm hơn một chút** vì lúc đó mới tải Chart.js (khoảng 60 KB nén). Các con số tổng hợp vẫn hiện ngay. Mình chưa đo độ trễ này.
- **Trang đã đăng nhập vẫn tải trước logo** (thanh điều hướng dùng cùng tệp). Nếu dữ liệu tải lâu hơn vài giây, Chrome có thể ghi cảnh báo "preload nhưng chưa dùng" trong console. Mình chưa thấy cảnh báo này khi chạy e2e, nhưng chưa kiểm tra trên mạng chậm.
- **Favicon tải `logo.png` thêm một lần**, có từ trước khi sửa, không thuộc phạm vi việc này.
- **E2e chạy song song trên máy Windows không ổn định**, có từ trước (xem bảng kiểm thử).

[Bảng 2]: ../phan-tich/01-nhan-xet-gvhd-gvpb.md
[D3]: ../phan-tich/03-giu-bo-sua-them.md
