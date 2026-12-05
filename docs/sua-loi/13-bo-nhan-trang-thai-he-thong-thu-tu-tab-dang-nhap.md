# 13 – Bỏ các nhãn trạng thái hệ thống; sửa thứ tự Tab trang đăng nhập

Việc ngoài kế hoạch tuần 9 (03/12/2026). Nhánh `chore/bo-nhan-trang-thai-he-thong`, commit `b7c9ff5`.

## Vấn đề
1. Hệ thống đã ổn định nhưng giao diện vẫn nhắc lại trạng thái kỹ thuật cho người dùng cuối: nhãn "Kết nối máy chủ" và dòng "StudyTask v3.0 – Phân quyền 3 vai trò" ở trang đăng nhập, nhãn "Máy chủ" ở Hồ sơ, mục "Lưu trữ dữ liệu" ở ngăn Tùy chỉnh (còn ghi sai "Nâng cấp: kết nối Supabase").
2. Trang đăng nhập: nút "Quên mật khẩu?" nằm giữa ô mật khẩu và nút xem mật khẩu nên Tab bị vướng.

## Cách sửa
- Bỏ: nhãn "Kết nối máy chủ" và "Chế độ cục bộ" (đăng nhập); dòng v3.0 (đăng nhập); nhãn "Máy chủ" và "Lưu cục bộ" (Hồ sơ); mục "Lưu trữ dữ liệu" (Tùy chỉnh giao diện). Tệp: `components/Login.js`, `pages/Profile.js`, `components/SettingsDrawer.js`.
- Đưa "Quên mật khẩu?" xuống sau nút Đăng nhập, bảng đặt lại mật khẩu mở ngay bên dưới. Thứ tự Tab: tên đăng nhập, mật khẩu, nút xem mật khẩu, Đăng nhập, Quên mật khẩu.

## Cố ý giữ
- Thanh lỗi đỏ khi máy chủ từ chối lưu (`syncError`, `app.js`): chỉ hiện khi có lỗi thật.
- Các thông báo "Chế độ demo / cần kết nối máy chủ" (Admin, Điểm, Đổi mật khẩu, Tin nhắn, Dữ liệu cũ): chỉ hiện khi chạy không có máy chủ, bản thật không thấy.
- Các ghi chú có ích cho người dùng: mật khẩu được băm nên không xem lại được, đáp án đúng không hiển thị, câu hỏi thường gặp, "tệp không gửi lên máy chủ" ở Tiện ích.

## Kiểm tra
- `npm run test:logic` 260/260 đạt, `npm run lint` 0 lỗi, `npm run build` đạt. 27/28 test máy chủ đạt; `test_backup_library.sh` báo thiếu `rsync` (máy Windows), CI Linux chạy lại.
- Trên trình duyệt (`?offline=1`): bắt sự kiện `focusin` khi bấm Tab đúng thứ tự trên; nhập `admin`/`demo` rồi Enter vẫn đăng nhập. Ngăn Tùy chỉnh và Hồ sơ không còn các chuỗi trên. Chưa mở bản có máy chủ thật.
