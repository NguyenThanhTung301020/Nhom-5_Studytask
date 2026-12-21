# Sửa lỗi 38: phiếu xét tốt nghiệp theo hồ sơ sinh viên, dọn tệp minh chứng không còn dùng (việc 3 tuần 12)

Người thực hiện: Trương Thanh Vui. Ngày: 20/12/2026. Công cụ AI: Claude Code (`claude-sonnet-5-5`). Nguồn: biên bản 10 mục "Chưa làm", biên bản 11 mục "Giới hạn đã biết".

## Vấn đề

1. Phiếu lưu họ tên, lớp, ngành do sinh viên khai lúc nộp. Hồ sơ đổi thì phiếu không đổi, Đào tạo phải chỉnh tay vì không đọc được hồ sơ cá nhân.
2. Tệp minh chứng đã gỡ hoặc thay vẫn nằm trên ổ đĩa và vẫn tính vào giới hạn 10 tệp.
3. Phát hiện khi làm: bấm **Gỡ** một minh chứng rồi nộp lại, minh chứng cũ **vẫn còn** trong phiếu, do máy chủ gộp sâu nên không xóa được khóa.

## Cách sửa

- Máy chủ điền họ tên (theo tài khoản), lớp, ngành (theo hồ sơ Admin cấp) khi đọc và khi ghi phiếu. Trường hồ sơ để trống thì giữ giá trị đã khai.
- Phiếu **đã duyệt hoặc từ chối giữ nguyên** giá trị lúc xét. Mở lại phiếu thì theo hồ sơ hiện tại.
- Giao diện khóa các ô lấy từ hồ sơ (phía sinh viên và phía Đào tạo).
- `certEvidence` được thay trọn khi ghi.
- Sinh viên nộp phiếu: máy chủ xóa các tệp minh chứng của chính sinh viên đó mà phiếu không còn dẫn tới. Rút phiếu thì không xóa ngay, vì sinh viên có thể nộp lại cùng tệp.
- Xóa tài khoản: xóa luôn phiếu và tệp minh chứng.
- Tệp tồn đọng: `python3 studytask_api.py prune-graduation` chỉ liệt kê; thêm `--apply` mới xóa. Bỏ qua tệp tải trong 24 giờ gần nhất.

## Kiểm tra (chạy trên máy cá nhân)

- `tests/server/test_graduation.py`: thêm ca cho các mục trên, đạt.
- Các bộ kiểm thử Python trong CI: đạt. `npm run lint`, `npm run test:logic` (315/315), `npm run build`: đạt.

## Chưa làm

- Phần dọn tệp minh chứng (gỡ, thay, xóa tài khoản) chưa thử trên web thật.
- Chưa chạy `prune-graduation` trên máy chủ. Trước khi chạy `--apply` cần sao lưu và xem danh sách ở lần chạy thử.

## Cài đặt và thử trên web thật (21/12/2026)

Cài `fe5aab4` (gồm PR #184) lên máy chủ lúc 07:28 UTC, kiểm tra sau cài đạt. Dữ liệu được sao lưu trước khi cài.

| Thử (tài khoản mẫu `sv2610024`, chỉ xem, không nộp phiếu) | Kết quả |
|---|---|
| Họ tên, lớp, ngành trên phiếu lấy theo hồ sơ | Đạt: Nguyễn Văn Hải, CNTT26-10, Công nghệ thông tin |
| Ba ô trên bị khóa, có ghi chú "sai thì liên hệ Admin" | Đạt |

![Phiếu khóa họ tên, lớp, ngành](../kiem-thu/anh/web-that-tuan-12/sv-03-phieu-tot-nghiep-theo-ho-so.jpg)
