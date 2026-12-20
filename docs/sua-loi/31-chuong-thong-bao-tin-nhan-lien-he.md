# 31. Chuông thông báo: tin nhắn Liên hệ có số đếm nhưng không có dòng nội dung

Nhánh `fix/tuan9-ngoai-ke-thong-bao-chuong`. Việc ngoài kế hoạch, theo ảnh chụp thanh trên cùng của web thật (Quản trị viên: chuông "9+", tab "(1) StudyTask…") và báo cáo của người dùng về điện thoại.

## Hiện tượng

1. Có người nhắn ở trang Liên hệ, tab hiện "(1) StudyTask…" và Sidebar có số, nhưng mở chuông không thấy dòng nào nói về tin nhắn đó.
2. Điện thoại đã bật thông báo và thêm StudyTask ra màn hình chính: có báo "có thông báo" nhưng không thấy nội dung, hoặc không có thông báo hệ điều hành khi tin đến lúc ứng dụng ở nền. Lỗi này nằm ở thông báo của hệ điều hành điện thoại, không thấy được trên giao diện web.

## Nguyên nhân

| # | Nguyên nhân | Chỗ |
|---|---|---|
| 1 | Hai nguồn riêng: tiêu đề tab, Sidebar, Dashboard lấy `chatUnread` (GET `/chat/status`); danh sách và số trên chuông chỉ dựng từ deadline, lịch thi, ghi chú môn, học phí, xét tốt nghiệp. Tin nhắn chưa bao giờ được đưa vào `notifications`. | `app.js` |
| 2 | Thông báo hệ điều hành cho tin nhắn gọi `desktopNotify`, tức `new Notification()`, và nuốt lỗi. Chrome Android và PWA đã cài không cho trang gọi cách này (phải qua service worker), nên điện thoại không hiện nội dung. | `utils/chat.js`, `app.js` |
| 3 | Bấm vào thông báo hệ điều hành chỉ mang `page`, không mang cuộc trò chuyện, nên mở ra không đúng chỗ. | `public/sw.js` |
| 4 | Con số "9+" trên chuông của Quản trị viên thuộc nhóm thông báo thường (deadline, lịch thi…), vốn đúng với danh sách; chỉ phần tin nhắn bị lệch. | |

## Cách sửa

- `utils/notifications.js` (hàm thuần, có test): `chatNotifications` biến mỗi cuộc trò chuyện còn tin chưa đọc thành một dòng (tiêu đề, nội dung ngắn, "N tin chưa đọc", thời gian ngắn gọn, `intent` để mở đúng hộp thư/cuộc trò chuyện). Phần chênh giữa tổng của máy chủ và danh sách (tải lỗi, quá 200 cuộc) gom vào dòng "Tin nhắn chưa đọc" để số đếm và danh sách luôn khớp. `mergeNotifications`, `countUnread`, `markSeen`, `tabTitle`, `notifTime`.
- Quy tắc đếm: số trên chuông = số dòng chưa đọc. Mở chuông chỉ đánh dấu đã xem thông báo thường; dòng tin nhắn chỉ hết khi cuộc trò chuyện được đọc (máy chủ đánh dấu `read`). Tiêu đề tab và số trên biểu tượng ứng dụng (`navigator.setAppBadge`) dùng cùng số đó.
- `app.js`: làm mới gọi `chatStatus` + `chatBoxes` + `chatThreads` (theo `ownBox`), cùng lúc có tin mới/đã đọc qua SSE và 60 giây một lần. Tin nhắn khi tab ẩn: ưu tiên `showSystemNotification` (service worker), chỉ khi không được mới dùng `desktopNotify`.
- `components/Navbar.js`: dòng có `intent` mở bằng `openContact`; hiện thời gian; mô tả tối đa 3 dòng, tự xuống dòng (`style.css`) để không tràn ở 375 px.
- `utils/pwa.js`, `public/sw.js`: thông báo hệ điều hành mang `intent`; bấm vào thì mở đúng cuộc trò chuyện.

## Kiểm thử

- `npm run test:logic` 298/298 (5 test mới ở cuối `tests/logic.test.mjs`), `npx eslint .` sạch, `npx vite build` đạt, `tests/server/*.py` đạt.
- Chạy cục bộ bằng dữ liệu tạm (API cổng 8787, Vite cổng 5500), ba tài khoản: sinh viên, Phòng Đào tạo, Quản trị viên. Sinh viên gửi cho Đào tạo và Admin, Đào tạo trả lời.
  - Sinh viên, 375 px: tab "(1)", chuông 1, dòng "Phòng Đào tạo đã trả lời · vừa xong · Phòng Đào tạo đã nhận…", khung 8–367 px, `scrollWidth` 375 (không cuộn ngang). Bấm vào: mở đúng cuộc trò chuyện, chuông và tab về 0.
  - Quản trị viên, 375 px: chuông 1 và tab "(1)", dòng "SinhVien vừa nhắn tin … (3 tin chưa đọc)". Chưa kiểm được bước bấm vào (khung trình duyệt đóng giữa chừng); nhánh mở `intent.thread` là mã sẵn có của trang Liên hệ.

## Chưa làm được / lưu ý

- Thông báo hệ điều hành khi ứng dụng đóng hẳn cần Web Push (máy chủ gửi, khóa VAPID, lưu đăng ký của từng thiết bị). Hiện chỉ hiện được khi trang đang chạy nền (SSE còn sống). Chưa thử trên điện thoại thật.
- ~~Chưa commit, đẩy hay cài lên máy chủ.~~ **Cập nhật 20/12:** đã gộp ([PR167], 16/12) và cài ngày 16/12 (`09b10fc`). Web Push nêu ở trên đã làm ở [biên bản 32](32-web-push-tin-nhan-lien-he.md).

[PR167]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/167
