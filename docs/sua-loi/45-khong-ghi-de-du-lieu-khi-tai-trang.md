# 45. Trang ghi đè dữ liệu khi vừa tải; nút "Đăng tin" chỉ hiện sau khi tải lại

Người thực hiện: Trương Thanh Vui. Ngày: 29/12/2026. Công cụ AI: Claude Code (`claude-opus-5-6`). Nguồn: phát hiện khi tăng độ phủ kiểm thử tự động (việc 4 tuần 13).

## Vấn đề

1. **Mất dữ liệu cá nhân.** Một lần đọc `userData/{uid}` lỗi (ví dụ 502) bị coi là "tài khoản chưa có dữ liệu". Trang ghi giá trị mặc định lên máy chủ: `library`, `contacts` thành rỗng, `profile`, `submissions` bị ghi đè. Không cần giả lập: khi nhiều trang cùng mở, API tạm của kiểm thử trả 502 thật và dữ liệu mất ngay lúc đăng nhập.
2. **Ghi ngược danh sách vừa đọc.** Admin, giáo viên, Phòng Đào tạo đăng nhập hoặc tải lại trang là gửi lại các danh sách dùng chung vừa đọc (Admin cả 9), có thể đè lên thay đổi người khác vừa lưu. Dữ liệu cá nhân cũng bị gửi lại, ở mọi vai trò.
3. **Thiếu nút "Đăng tin".** Giáo viên được phân công đăng tin phải tải lại trang mới thấy nút.

Cùng nguyên nhân với lỗi 1, phát hiện khi sửa:

- Đọc `sharedData/global` lỗi thì nhân viên thấy danh sách rỗng, và trang gửi danh sách rỗng đó lên máy chủ.
- Đọc `user/{uid}` lỗi thì mọi vai trò bị coi là sinh viên.
- Hỏi phiên (`/api/auth/me`) lỗi hoặc phiên hết hạn thì trang vẫn mở với dữ liệu trống.

## Nguyên nhân

- `loadAppData` (`app.js`) bắt lỗi đọc rồi đi tiếp với `null`, giống hệt khi máy chủ trả lời là chưa có dữ liệu.
- Các `useEffect` tự lưu chạy cả khi state vừa được đặt bằng dữ liệu đọc về. `echoGuard` chỉ dùng sau lần lưu lỗi và chỉ bỏ qua một lần.
- `app.js` và `Login.js` tự dựng đối tượng người dùng riêng; bản ở `Login.js` thiếu `postScopes` và ghi đè bản đủ.

## Cách sửa

| Tệp | Nội dung |
|---|---|
| `app.js` | Đọc lỗi thì dừng, giữ `dataReady = false` nên không có lệnh ghi nào, kể cả vào `localStorage`. Bỏ kết quả của lần tải cũ về muộn sau khi đăng xuất hoặc đổi tài khoản |
| `components/LoadError.js` (mới) | Màn hình "Chưa tải được dữ liệu" với nút **Thử lại** và **Đăng xuất**, thay cho trang. Không cho sửa trên dữ liệu trống |
| `utils/firebase.js` | `onAuth` phân biệt "chưa đăng nhập" với "không hỏi được phiên"; `checkAuth()` để thử lại. Phiên hết hạn thì về trang đăng nhập |
| `utils/sharedSync.js` | `echoGuard` nhớ bản cuối đã đọc hoặc đã gửi của từng khóa; chỉ gửi khi giá trị khác bản đó. Áp dụng cho cả dữ liệu cá nhân |
| `utils/sessionUser.js` (mới) | Một hàm dựng đối tượng người dùng, dùng chung cho `app.js` và `Login.js` |

## Kiểm tra (trên máy cá nhân)

- Mới: `tests/e2e/luu-du-lieu.spec.mjs` (13 ca), 3 ca trong `tests/logic.test.mjs`; sửa ca `echoGuard` theo quy tắc mới.
- Trên mã chưa sửa, 12/13 ca e2e hỏng; ca còn lại (tài khoản mới, chưa có dữ liệu) vốn phải đạt cả trước và sau. Gỡ riêng từng bản sửa 1, 2, 3 thì các ca của lỗi đó hỏng.
- `tests/e2e/api_e2e.py`: nới hàng đợi kết nối của API tạm, để kiểm thử không gặp 502 thật khi chạy song song.
- `npm run lint`, `npm run test:logic` (325/325), `npm run build`, kiểm thử đầu cuối (19/19, Chrome) đều đạt.

## Giới hạn

- Mỗi danh sách dùng chung vẫn được lưu cả khóa. Hai người cùng sửa một danh sách từ hai trang đã mở sẵn thì người lưu sau vẫn có thể đè người trước.
- Kết quả trắc nghiệm máy chủ trả về vẫn được chép vào `userData.submissions` sau mỗi lần sinh viên mở trang, như trước.
- Lưu dữ liệu cá nhân bị lỗi thì chưa báo cho người dùng.
- Bản sửa không khôi phục dữ liệu đã mất trước đây; cần lấy từ bản sao lưu nếu có người báo mất.
- Đã cài lên máy chủ ngày 30/12/2026 (commit `235850b`, 02:24 UTC): tệp khớp mã băm, `smoke_live.py` đạt. Chưa thử tay lại trên web thật sau khi cài.
