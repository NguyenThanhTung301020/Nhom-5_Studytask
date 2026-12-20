# 32. Web Push: thông báo tin nhắn Liên hệ kể cả khi đóng ứng dụng

Nhánh `feat/web-push-tin-nhan`. Tiếp nối [31](31-chuong-thong-bao-tin-nhan-lien-he.md): thông báo hệ điều hành trên điện thoại chỉ hiện khi trang còn chạy nền (SSE còn sống). Đóng hẳn ứng dụng thì không có gì, vì chưa có Web Push.

## Cách hoạt động

1. Người dùng bật công tắc "Thông báo tin nhắn khi đóng ứng dụng" ở đầu trang **Liên hệ** (mọi vai trò). Trình duyệt hỏi quyền thông báo, rồi `pushManager.subscribe` tạo một đăng ký riêng cho thiết bị đó.
2. Trang gửi đăng ký lên `POST /api/push/subscribe`. Máy chủ lưu trong bảng `push_subs` theo tài khoản, thiết bị (`endpoint`) và phiên đăng nhập.
3. Có tin mới (`POST /api/chat/messages`), máy chủ chọn người nhận cùng quy tắc với SSE nhưng gồm cả người đang offline: bên nhận gửi thì chỉ người hỏi; người hỏi gửi vào hộp thư đơn vị thì mọi tài khoản của đơn vị đó (Admin, Phòng Đào tạo, Phòng Tài chính); vào hộp thư giáo viên thì chính giáo viên. Không bao giờ gửi cho người gửi.
4. Nội dung `{title, body, tag, page, intent}` được mã hóa (RFC 8291) và ký VAPID (RFC 8292) rồi gửi tới dịch vụ đẩy của trình duyệt. `public/sw.js` nhận sự kiện `push` và hiện thông báo; bấm vào thì `notificationclick` mở đúng cuộc trò chuyện (`intent` là `{box}` cho người hỏi, `{thread}` cho bên nhận, giống thông báo trong trang).

Việc gửi chạy ở luồng nền sau khi tin đã lưu và đã phát SSE, nên lỗi push không làm hỏng việc gửi tin.

## Quy tắc chính

- **Phiên đăng nhập quyết định**: mỗi đăng ký gắn với token phiên. Đăng xuất thì xóa đăng ký của phiên đó; phiên hết hạn hoặc bị xóa (đổi mật khẩu) thì không gửi nữa. Mỗi lần mở ứng dụng (khi SSE kết nối) `syncPush()` gửi lại đăng ký của thiết bị đã bật để gắn với phiên hiện tại. Máy dùng chung, người sau đăng nhập không nhận thông báo của người trước.
- **Dọn đăng ký chết**: dịch vụ đẩy trả 404 hoặc 410 thì xóa dòng đó. Mã lỗi khác chỉ ghi nhật ký (`journalctl -u studytask-api | grep '\[push\]'`).
- **Giới hạn**: tối đa 10 thiết bị mỗi tài khoản (đăng ký cũ nhất bị thay). Đăng ký lại cùng thiết bị không nhân đôi.
- **Không bị lợi dụng để gọi ra ngoài**: máy chủ chỉ nhận `endpoint` https của dịch vụ đẩy thật (`fcm.googleapis.com`, `push.services.mozilla.com`, `push.apple.com`, `notify.windows.com`); địa chỉ khác bị từ chối 400.
- **Trang đang mở và đang được dùng**: service worker bỏ qua push (trang đã tự báo qua chuông, toast, âm). Riêng iPhone/iPad không bỏ qua, vì Safari bắt buộc mọi push đều phải hiện thông báo; thông báo cùng `tag` (`chat-<thread>`) với thông báo trong trang nên chỉ thay thế nhau.
- `public/sw.js` vẫn **không có sự kiện `fetch` và không lưu đệm** (có test kiểm).

## Khóa VAPID

Máy chủ tự tạo cặp khóa lần đầu cần tới và lưu ở `/var/lib/studytask/vapid.json` (quyền 0600, nằm ngoài git, cùng thư mục dữ liệu nên đi theo sao lưu). Khóa công khai trả qua `GET /api/push/key`.

- **Không xóa hay đổi** `vapid.json`: đổi khóa thì mọi đăng ký cũ vô hiệu (dịch vụ đẩy từ chối 403). Giao diện tự phát hiện khóa đổi và đăng ký lại, nhưng chỉ khi người dùng mở ứng dụng.
- Liên hệ của máy chủ trong VAPID (`sub`) mặc định `mailto:studytask@example.com`; đặt địa chỉ thật bằng biến môi trường `STUDYTASK_VAPID_SUB` trong `studytask-api.service` (ví dụ `Environment=STUDYTASK_VAPID_SUB=mailto:quantri@truong.edu.vn`). Một số dịch vụ đẩy (Apple) kiểm tra dạng này.

## Cài đặt trên máy chủ

**Không cần cài thêm gói nào.** Chọn tự cài đặt thuật toán bằng thư viện chuẩn của Python (`server/webpush.py`: ECDSA/ECDH P-256, AES-128-GCM, HKDF) thay vì `pywebpush`, vì `pywebpush` kéo theo `cryptography`, `py-vapid`, `http-ece`, `requests`; máy chủ chỉ có `python3` chuẩn và `deploy.sh` không cài `pip`. Mã đã đối chiếu từng byte với ví dụ RFC 8291 mục 5 và vector AES-GCM của NIST. Mỗi tin mất khoảng vài chục mili giây CPU ở luồng nền.

Điều cần lưu ý khi cài:

1. `server/webpush.py` phải nằm **cùng thư mục** với `studytask_api.py` (`/opt/studytask/`). `deploy/deploy.sh` đã được thêm dòng `install` cho tệp này; nếu cài tay thì chép cả hai tệp.
2. Khởi động lại dịch vụ: `sudo systemctl restart studytask-api`. Bảng `push_subs` được tạo tự động. Thiếu `webpush.py` thì máy chủ vẫn chạy bình thường, `GET /api/push/key` trả `enabled: false` và giao diện báo "Máy chủ chưa bật thông báo đẩy".
3. Máy chủ phải gọi được ra Internet qua HTTPS cổng 443 tới các dịch vụ đẩy nói trên (đã có sẵn nếu gửi được email/tải được gói).
4. Trang phải chạy trên **https** (đã đúng với tên miền của đồ án); `localhost` cũng được khi thử.

## Cách bật trên điện thoại

- **Android (Chrome)**: mở StudyTask, vào Liên hệ, bật công tắc, bấm Cho phép. Thêm ra màn hình chính là nên làm nhưng không bắt buộc.
- **iPhone/iPad**: cần **iOS/iPadOS 16.4 trở lên** và **phải thêm StudyTask ra màn hình chính** (Safari → Chia sẻ → Thêm vào MH chính), rồi mở ứng dụng từ biểu tượng đó. Trong tab Safari thường thì trình duyệt không cung cấp push; giao diện hiện đúng hướng dẫn này.
- Máy tính: Chrome, Edge, Firefox đều dùng được.
- Tắt: gạt công tắc về tắt (xóa đăng ký ở máy chủ và ở trình duyệt).

## Tệp thay đổi

- `server/webpush.py` (mới): mật mã, VAPID, kiểm tra `endpoint`, `push_recipients`, `push_payload`, `send`.
- `server/studytask_api.py`: bảng `push_subs`; `GET /api/push/key`, `POST /api/push/subscribe`, `POST /api/push/unsubscribe`; gửi push sau khi lưu tin; đăng xuất xóa đăng ký của phiên.
- `deploy/deploy.sh`: cài thêm `webpush.py`.
- `utils/webpush.js` (mới), `components/PushToggle.js` (mới), `pages/Contact.js` (công tắc thay cho nút "Bật thông báo" cũ), `utils/chat.js` (`syncPush`), `public/sw.js` (sự kiện `push`).
- Test: `tests/server/test_webpush.py` (mới), ba test cuối `tests/logic.test.mjs`.

## Kiểm thử

- `npm run test:logic` 301/301, `npx eslint .` sạch, `npx vite build` đạt, toàn bộ `tests/server/*.py` đạt.
- `tests/server/test_webpush.py` (API tạm cổng 8841, dịch vụ đẩy giả cổng 8842, không gọi ra Internet): vector RFC 8291 và NIST; chữ ký VAPID kiểm lại bằng khóa công khai; từ chối `endpoint` lạ; người nhận đúng cho từng trường hợp (hộp thư đơn vị gửi cả hai nhân viên, trả lời chỉ đến sinh viên, giáo viên, không gửi cho người gửi); nội dung giải mã được bằng khóa của thiết bị giả; 410 làm mất đăng ký; hủy đăng ký, đăng xuất, đăng nhập lại; giới hạn 10 thiết bị; khóa VAPID giữ nguyên sau khi khởi động lại.
- Chạy cục bộ (API + Vite, dữ liệu tạm): công tắc hiện ở trang Liên hệ, `GET /api/push/key` trả khóa, `vapid.json` được tạo. Trình duyệt trong khung thử đang chặn thông báo nên công tắc hiện đúng trạng thái "bị chặn".

## Chưa kiểm được cục bộ

- **Nhận push thật trên điện thoại** (Android, iPhone đã thêm ra màn hình chính): cần dịch vụ đẩy thật (FCM, Apple) qua Internet và thiết bị thật. Mã hóa đã đối chiếu với vector chuẩn, nhưng chưa có lần chạy nào qua FCM/Apple; nếu dịch vụ từ chối, nhật ký máy chủ có dòng `[push] ... mã <HTTP>` (400/403 thường là do `sub` VAPID hoặc khóa).
- Bấm vào thông báo mở đúng cuộc trò chuyện từ khi ứng dụng đóng hẳn (`openWindow` rồi `postMessage` lúc trang chưa nạp xong): trường hợp ứng dụng đã mở nền đã có sẵn từ mục 31; trường hợp đóng hẳn chỉ mở được trang chính, chưa chuyển tới cuộc trò chuyện (cần thêm `?intent=` hoặc hàng đợi ở `app.js`, để lại vì nhánh khác đang sửa `app.js`).
- ~~Chưa commit, đẩy hay cài lên máy chủ.~~ **Cập nhật 20/12:** đã gộp ([PR168], 16/12) và cài ngày 16/12 (`09b10fc`). Các mục chưa kiểm được ở trên vẫn giữ.

[PR168]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/168
