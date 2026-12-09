# PWA tối thiểu: cài lên màn hình điện thoại, nhắc deadline khi trang đang mở ([D3] mục 17)

Việc 12 kế hoạch tuần 9. Người làm: Nguyễn Thanh Tùng (Trần Đức Tùng review). Ngày: 03/12/2026.

[D3] mục 17 ghi: "PWA và thông báo đẩy nhắc deadline", lý do: "3/5 người dùng thử nghiệm đề nghị; nhắc việc khi không mở ứng dụng". Kế hoạch tuần 9 thu hẹp thành **PWA tối thiểu**:

- có tệp manifest;
- cài được lên màn hình điện thoại;
- nhắc deadline **khi trang đang mở**.

Kết quả cần đạt là có PR và thử trên điện thoại thật, hoặc ghi lý do dời.

**Kết quả: Đạt một phần.**
- **Đạt:** có PR (manifest, cài lên màn hình, nhắc deadline khi trang đang mở); kiểm thử trên máy đạt (mục 4); lý do dời thông báo đẩy khi đóng ứng dụng đã ghi (mục 5).
- **Còn lại:** ảnh thử trên điện thoại thật, làm sau khi máy chủ được đồng bộ (mục 6).

**Cập nhật 09/12/2026 (tuần 10): đã thử trên điện thoại Android thật, đạt** (mục 6.3, có ảnh). Phạm vi PWA tối thiểu của việc 12 tuần 9 nay đủ: có PR và thử trên điện thoại thật. Chưa thử iPhone (nhóm không có máy). Thông báo đẩy khi đóng ứng dụng vẫn dời (mục 5), nên [D3] mục 17 **chưa hoàn thành toàn bộ**.

## 1. Phạm vi

| Phần | Làm trong PR này | Ghi chú |
|---|---|---|
| Manifest, biểu tượng | Có | `public/manifest.json`, biểu tượng 192, 512 và 512 "maskable" (nền xanh chủ đạo, logo ở giữa vùng an toàn), `apple-touch-icon.png` 180 cho iPhone |
| Cài lên màn hình | Có | Chrome/Edge Android: nút "Cài StudyTask lên màn hình" trong bảng Tùy chỉnh. iPhone: hướng dẫn "Chia sẻ › Thêm vào MH chính" (Safari không có lệnh cài từ trang) |
| Service worker | Có, tối thiểu | `public/sw.js` chỉ để hiện thông báo và mở lại trang khi bấm. **Không** lưu đệm, không có sự kiện `fetch` (mục 2) |
| Nhắc deadline khi trang đang mở | Có, cho sinh viên | Mục 3 |
| Thông báo đẩy khi **đóng** ứng dụng | **Dời** | Mục 5 |
| Chạy ngoại tuyến | Không | Cần lưu đệm, trái với mục 2 |

## 2. Thiết kế: vì sao service worker không lưu đệm

Mẫu PWA thường lưu đệm `index.html` và tệp JS để chạy ngoại tuyến. Với StudyTask, cách đó gây đúng lỗi mà G4 vừa gặp: điện thoại giữ bản cũ sau khi triển khai ([biên bản G4](kiem-thu-g4-cuon-ngang-kho-hep.md) mục 7.6). Nếu service worker lưu đệm, bản cũ sẽ ở lại cho tới khi chính service worker được cập nhật, và người dùng không thể tự xóa bằng một lần tải lại trang.

Vì vậy `sw.js` chỉ có `install`, `activate` và `notificationclick`. Mọi yêu cầu vẫn đi thẳng tới máy chủ như trước khi có PWA. Có kiểm thử chặn việc thêm `fetch` hoặc `caches` vào sau này mà không bàn lại.

Chrome bản hiện tại không còn bắt service worker phải có sự kiện `fetch` mới cho cài. Edge chạy ẩn báo trang không có lỗi cài đặt (mục 4).

Máy chủ **không cần đổi cấu hình nginx**:
- `manifest.json` và các tệp `.png` đi qua `location /` và luật ảnh có sẵn.
- `sw.js` khớp luật `\.(js|css)$` có sẵn, nên được gửi kèm `Cache-Control: no-cache`. Nhờ vậy trình duyệt luôn hỏi lại bản mới của service worker.

## 3. Nhắc deadline khi trang đang mở

- **Ai được nhắc:** chỉ **sinh viên**. Danh sách deadline lấy giống chuông thông báo, tức deadline của các môn đang học.
- **Nhắc khi nào:** deadline chưa hoàn thành, **đến hạn hôm nay** hoặc **hạn ngày mai**. Mỗi mốc nhắc một lần. Đổi hạn, hoặc chuyển từ "ngày mai" sang "hôm nay", thì nhắc lại.
- **Không nhắc lại deadline đã quá hạn:** chúng đã có ở chuông. Nếu nhắc, lần đầu mở trang có thể bị dồn hàng loạt thông báo.
- **Lúc kiểm tra:**
  - khoảng 2 giây sau khi dữ liệu tải xong;
  - mỗi 5 phút;
  - mỗi khi quay lại tab hoặc ứng dụng.
- **Nhiều deadline cùng lúc:** gộp thành **một** thông báo, ví dụ "2 deadline sắp đến hạn", liệt kê tối đa 3 tên.
- **Hiện ở đâu:**
  - Đã cho phép thông báo: hiện thông báo của hệ điều hành, qua service worker (Chrome Android bắt buộc cách này).
  - Chưa cho phép, hoặc trình duyệt không hỗ trợ (tab Safari trên iPhone): hiện ô nổi trong trang. Trang đang ẩn thì đợi tới lúc mở lại.
- **Bấm vào thông báo hoặc ô nổi:** mở trang Deadline.
- **Bật/tắt:**
  - Bảng Tùy chỉnh › "Ứng dụng trên điện thoại" có công tắc "Nhắc deadline…", mặc định bật, lưu trong `st_settings`.
  - Cùng chỗ đó có nút "Cho phép thông báo". Trình duyệt chỉ cho hỏi quyền khi người dùng bấm, nên không tự hỏi lúc mở trang.
- **Đã nhắc gì:** lưu trong `localStorage` (`st_dl_remind_<uid>`), riêng từng tài khoản. Khóa của deadline đã xóa được dọn.

Mã nguồn:
- `utils/pwa.js`: hàm thuần `dueReminders`, `reminderMessage`, `pruneSent`, cùng phần đăng ký service worker, cài đặt, hiện thông báo.
- `app.js`: khối "Nhắc deadline khi trang đang mở".
- `components/SettingsDrawer.js`: mục "Ứng dụng trên điện thoại".
- `components/ChatNotifier.jsx`: ô nổi có biểu tượng chuông.

## 4. Kiểm thử trên máy

- `npm run test:logic`: **266/266** đạt, thêm 6 test.
  - Nhắc đúng mốc hôm nay/ngày mai; bỏ quá hạn, còn xa, đã hoàn thành.
  - Không nhắc lại; nhắc lại khi đổi hạn; gộp thông báo; dọn khóa.
  - Manifest đủ trường, kích thước biểu tượng khớp đầu tệp PNG.
  - `sw.js` không có `fetch`, không có `caches`.
- `npm run lint`: 0 lỗi. Thêm cấu hình ESLint cho `public/sw.js` (biến toàn cục của service worker). Số cảnh báo ở các tệp đã sửa không đổi.
- `vite build`: `dist/` có `manifest.json`, `sw.js` và 4 biểu tượng.
- Trình duyệt: Edge chạy ẩn, giả lập điện thoại 390 px, bản dựng production (`vite preview`), API Python với dữ liệu tạm. Thêm 5 deadline thử cho `sv2303024`: hôm nay, ngày mai, còn 3 ngày, quá hạn, và một deadline ngày mai đã hoàn thành.

| # | Kiểm tra | Kết quả |
|---|---|---|
| 1 | `Page.getAppManifest`: manifest đọc được | Không lỗi; `display: standalone`, `start_url` và `scope` là gốc trang, đủ 3 biểu tượng |
| 2 | `Page.getInstallabilityErrors` | **Rỗng: trình duyệt coi trang cài được**; nút "Cài StudyTask lên màn hình" hiện ra (có sự kiện `beforeinstallprompt`) |
| 3 | Service worker | Đăng ký ở `/sw.js`, phạm vi `/`, đang chạy |
| 4 | Sinh viên, chưa cho phép thông báo | Một ô nổi "2 deadline sắp đến hạn", gồm "Nộp báo cáo thí nghiệm (đến hạn hôm nay)" và "Bài tập chương 3 (hạn ngày mai)"; không nhắc deadline còn 3 ngày, quá hạn, đã hoàn thành ([ảnh 01](anh/pwa/01-nhac-trong-trang-390px.jpg)) |
| 5 | Bấm ô nổi | Mở trang "Quản lý Deadline" |
| 6 | Tải lại trang | Không nhắc lại (đã lưu 2 khóa) |
| 7 | Cho phép thông báo, xóa khóa, tải lại | Gọi `showNotification` của service worker một lần, cùng nội dung, `data.page = deadlines`; `getNotifications()` thấy thông báo; không hiện ô nổi trùng |
| 8 | Bảng Tùy chỉnh | Có mục "Ứng dụng trên điện thoại", nút cài, công tắc nhắc, dòng "Đã cho phép thông báo." ([ảnh 02](anh/pwa/02-bang-tuy-chinh-390px.jpg)). Tắt/bật công tắc lưu đúng vào `st_settings` |
| 9 | Giáo viên `gvllct01` | Không có công tắc nhắc, không có ô nổi; trang không cuộn ngang (390 / 390) |

Các phần sau kiểm trên điện thoại thật (mục 6):
- giao diện thông báo của hệ điều hành;
- bấm thông báo khi ứng dụng ở nền;
- cài thật lên màn hình;
- iPhone.

## 5. Dời: thông báo đẩy khi đóng ứng dụng

Nhắc lúc **đã đóng** trang hoặc ứng dụng là phần "thông báo đẩy" trong [D3] mục 17 gốc. Phần này **dời sang sau nghiệm thu** (đề xuất tuần 11 trở đi, nếu nhóm chốt làm). Lý do:

1. **Cần thêm phía máy chủ.** Phải có:
   - cặp khóa VAPID;
   - API lưu đăng ký nhận thông báo của từng máy (bảng mới, xóa khi hết hạn);
   - tác vụ chạy định kỳ để quét deadline và gửi;
   - thư viện mã hóa Web Push. `server/studytask_api.py` hiện chỉ dùng thư viện chuẩn của Python.

   Đây là một chức năng mới, không còn là "tối thiểu".
2. **Cần quyền máy chủ để triển khai và thử.** Người làm việc này không có quyền vào máy chủ (biên bản G4 mục 7). Mỗi lần sửa phía máy chủ đều phải chờ người khác đồng bộ.
3. **iPhone chỉ nhận thông báo đẩy khi đã cài lên màn hình (iOS 16.4 trở lên).** Phần cài đặt trong PR này là bước bắt buộc phải có trước, nên làm trước là đúng thứ tự.
4. **Rủi ro trước nghiệm thu.** Gửi nhầm hoặc gửi lặp tới tài khoản trên web thật khó thu hồi. Phần nhắc khi trang đang mở không gửi gì ra ngoài trình duyệt.

Khi làm phần này, service worker vẫn **không** cần lưu đệm: chỉ thêm sự kiện `push`.

## 6. Thử trên điện thoại thật

**Tình trạng (tối 03/12/2026): Đạt một phần.** Đã có PR và kiểm thử trên máy đạt (mục 4). Phần thử trên điện thoại thật chờ đồng bộ máy chủ.
- Kiểm tra lúc này: web thật vẫn chạy `/assets/index-k62D2FeE.js` (bản PR #124), trang chưa có `<link rel="manifest">`, `sw.js` trả 404.
- Đã thử mở trên Android: bảng Tùy chỉnh chưa có mục "Ứng dụng trên điện thoại", đúng với bản cũ.
- Người thực hiện không có quyền vào máy chủ, nên các hạng mục kiểm tra trực tiếp trên web thật và điện thoại sẽ làm **sau khi PR được gộp và máy chủ được đồng bộ** với `master`.
- Thử trước lúc đó không có ý nghĩa: mục "Ứng dụng trên điện thoại" chưa có. Lệnh "Thêm vào màn hình chính" trong menu Chrome lúc này chỉ tạo lối tắt mở trang web, không phải ứng dụng.

**Tình trạng (09/12/2026): đã thử trên Android, đạt.** Kết quả ở mục 6.3.
- Kiểm tra web thật trước khi thử: trang có `<link rel="manifest">`, `manifest.json` đọc được, `sw.js` trả 200 và không có sự kiện `fetch`; bản giao diện `/assets/index-DyD2i_Mx.js`.
- Máy thử: Samsung Galaxy A55 5G, Chrome 158.0.8127.107; tài khoản sinh viên lớp CNTT26-02. Deadline thử do giáo viên dạy Triết học Mác - Lênin của lớp tạo trên máy tính.
- **Sự cố khi tạo deadline thử:** lần đầu deadline được lưu thành **12/10/2026** (quá hạn) thay vì 10/12/2026, vì máy tính dùng định dạng ngày tháng/ngày/năm nên ô chọn ngày của Chrome hiểu "10/12/2026" là ngày 12 tháng 10. Deadline quá hạn không được nhắc (đúng thiết kế, mục 3). Đã sửa lại hạn thành 10/12/2026 (hiện "Ngày mai") lúc khoảng 11:06 rồi mới thử nhắc. Đây không phải lỗi của PWA.
- Không dùng ảnh màn hình đa nhiệm vì có họ tên sinh viên và ứng dụng cá nhân; ảnh 3 ("Đang chạy như ứng dụng đã cài") đã cho thấy ứng dụng mở không có thanh địa chỉ.

Sau khi gộp PR, người có quyền máy chủ chạy:

```bash
git pull origin master && sudo bash deploy/deploy.sh
```

Từ máy tính, kiểm tra web thật đã có PWA chưa. Lệnh phải in ra `200` và chữ `StudyTask`:

```powershell
(iwr -UseBasicParsing https://sutdytask.io.vn/manifest.json).StatusCode; (iwr -UseBasicParsing https://sutdytask.io.vn/manifest.json).Content | Select-String short_name
```

### 6.1. Android (Chrome)

1. Mở https://sutdytask.io.vn bằng Chrome (tab thường, không ẩn danh: tab ẩn danh không cài được). Đăng nhập tài khoản sinh viên thử `sv2602003`.
2. Bấm nút bảng màu (góc dưới phải) › mục **Ứng dụng trên điện thoại** › **Cài StudyTask lên màn hình** › Cài đặt. Nếu không thấy nút: menu ⋮ › "Cài đặt ứng dụng" / "Thêm vào màn hình chính".
3. Ra màn hình chính, mở **biểu tượng StudyTask**: trang phải mở toàn màn hình, không có thanh địa chỉ. **Chụp ảnh** màn hình chính có biểu tượng, và ảnh ứng dụng đang mở.
4. Trong ứng dụng: bảng màu › **Cho phép thông báo** › Cho phép.
5. Tạo một deadline thử. Sinh viên không được ghi deadline lên máy chủ (chỉ giáo viên và phòng ban), nên dùng **máy tính**:
   - đăng nhập giáo viên `gvllct01` (dạy Triết học Mác - Lênin cho lớp CNTT26-02 của `sv2602003`);
   - vào Deadline › Thêm deadline: tên "Thử nhắc PWA", môn **Triết học Mác - Lênin**, hạn **ngày mai**.

   Trên điện thoại, mở lại StudyTask, hoặc chuyển đi rồi quay lại để trang kiểm tra. Trong khoảng 2 giây phải hiện thông báo "Deadline: Thử nhắc PWA". **Chụp ảnh** thông báo (kéo thanh thông báo xuống).
6. Chuyển sang ứng dụng khác, bấm vào thông báo đó: StudyTask phải mở lại ở trang Deadline.
7. Thử xong, giáo viên **xóa deadline "Thử nhắc PWA"**. Deadline này hiện cho cả lớp CNTT26-02 (dữ liệu kiểm tải), nên đừng để lâu.

### 6.2. iPhone (Safari, iOS 16.4 trở lên)

1. Mở https://sutdytask.io.vn bằng **Safari**, đăng nhập `sv2602003`.
2. Bấm **Chia sẻ** › **Thêm vào MH chính** › Thêm. **Chụp ảnh** biểu tượng trên màn hình chính.
3. Mở StudyTask **từ biểu tượng** (không mở từ Safari). Đăng nhập lại nếu được hỏi: ứng dụng đã cài có phiên đăng nhập riêng với Safari.
4. Bảng màu › **Cho phép thông báo** › Cho phép.
5. Làm như bước 5–7 của Android.
6. Thêm một lần thử trong **tab Safari** (chưa cài), với tài khoản và deadline thử như trên. Phải hiện **ô nổi trong trang**, vì Safari không cho thông báo khi chưa cài. Mỗi trình duyệt hoặc ứng dụng lưu "đã nhắc" riêng, nên tab Safari vẫn nhắc dù ứng dụng đã cài đã nhắc rồi.

### 6.3. Bảng kết quả

Ảnh đặt tên `pwa-dt-<máy>-<bước>.jpg`, bỏ vào `docs/kiem-thu/anh/pwa/`.

Kết quả cần đạt không bắt buộc thử cả hai dòng máy. Nếu chỉ có một máy, **ưu tiên Android**: một máy thử được cả cài đặt lẫn thông báo. Máy nào không thử thì ghi rõ "chưa thử" và lý do vào dòng tương ứng.

Trước khi thử, đóng hẳn tab StudyTask cũ trên điện thoại rồi mở tab mới. Mở bảng Tùy chỉnh: phải thấy mục **"ỨNG DỤNG TRÊN ĐIỆN THOẠI"** dưới "Cỡ chữ". Không thấy thì máy chủ chưa cập nhật, quay lại lệnh kiểm tra ở trên.

Lỗi thường gặp:

| Hiện tượng | Cách xử lý |
|---|---|
| Không thấy nút cài, menu ⋮ cũng không có "Cài đặt ứng dụng" | Chạy lại lệnh kiểm tra ở trên; nếu vẫn không được, ghi chú và chụp màn hình menu |
| Đã cho phép nhưng không có thông báo | Android: Cài đặt › Ứng dụng › Chrome › Thông báo phải bật. Cả hai máy: tắt Không làm phiền / Tập trung. Trong ứng dụng, kiểm tra công tắc "Nhắc deadline…" đang bật |
| Lần mở thứ hai không nhắc nữa | Đúng thiết kế, mỗi mốc chỉ nhắc một lần. Muốn thử lại thì giáo viên sửa hạn deadline |
| Không có hộp thoại hỏi quyền | Có thể đã từ chối trước đó. Android: biểu tượng ổ khóa › Quyền › Thông báo. iPhone: Cài đặt › Thông báo › StudyTask |

| Máy (tên, trình duyệt, phiên bản hệ điều hành) | Kiểm tra | Kết quả | Ảnh | Ghi chú |
|---|---|---|---|---|
| Samsung Galaxy A55 5G, Chrome 158.0.8127.107 | Android: cài lên màn hình, mở toàn màn hình | Đạt | [1](anh/pwa/pwa-dt-android-1-bang-tuy-chinh-nut-cai.jpg), [2](anh/pwa/pwa-dt-android-2-bieu-tuong-man-hinh-chinh.jpg), [3](anh/pwa/pwa-dt-android-3-da-cai-da-cho-phep-thong-bao.jpg) | 09/12, 10:56–10:58. Bảng Tùy chỉnh có nút "Cài StudyTask lên màn hình"; sau khi cài có biểu tượng StudyTask trên màn hình chính; mở từ biểu tượng thì bảng Tùy chỉnh báo "Đang chạy như ứng dụng đã cài.", không có thanh địa chỉ |
| Samsung Galaxy A55 5G, Chrome 158.0.8127.107 | Android: cho phép thông báo, nhắc deadline ngày mai | Đạt | [3](anh/pwa/pwa-dt-android-3-da-cai-da-cho-phep-thong-bao.jpg), [4](anh/pwa/pwa-dt-android-4-thong-bao-nhac-deadline.jpg) | Bấm "Cho phép thông báo" thì hiện "Đã cho phép thông báo.". 11:07: thông báo của hệ điều hành "Deadline: Thử nhắc PWA", dòng dưới "Triết học Mác - Lênin · Hạn ngày mai", nguồn sutdytask.io.vn |
| Samsung Galaxy A55 5G, Chrome 158.0.8127.107 | Android: bấm thông báo mở trang Deadline | Đạt | [5](anh/pwa/pwa-dt-android-5-bam-thong-bao-mo-trang-deadline.jpg), [6](anh/pwa/pwa-dt-android-6-trang-deadline-co-thu-nhac-pwa.jpg) | 11:10. Ứng dụng ở nền, bấm thông báo thì StudyTask mở ở trang "Quản lý Deadline", có dòng "Thử nhắc PWA – 10/12/2026 (Ngày mai)" (theo người thử; ảnh chụp sau khi trang mở) |
| – | iPhone: Thêm vào MH chính, mở từ biểu tượng | Chưa thử | – | Nhóm không có iPhone |
| – | iPhone (đã cài): cho phép thông báo, nhắc deadline | Chưa thử | – | Nhóm không có iPhone |
| – | iPhone (tab Safari): ô nổi trong trang | Chưa thử | – | Nhóm không có iPhone |
| Máy tính (tài khoản giáo viên) | Đã xóa deadline "Thử nhắc PWA" | Đạt | – | 09/12 khoảng 11:13: danh sách deadline không còn dòng "Thử nhắc PWA" |

[D3]: ../phan-tich/03-giu-bo-sua-them.md
