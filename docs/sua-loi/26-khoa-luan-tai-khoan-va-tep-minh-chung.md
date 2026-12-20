# 26. Khóa luận: gắn với tài khoản và lưu tệp minh chứng trên máy chủ

Việc 7 tuần 11. Nhánh `feat/tuan11-viec7-khoa-luan`, cắt từ `origin/master` d2c2464.

## Hiện trạng trước khi sửa

Trang Công bố khóa luận chỉ có 1 khóa luận mẫu; tên sinh viên và giảng viên hướng dẫn nhập bằng chữ, toàn văn chỉ là đường link, không tải được tệp.

## Cách làm

- `server/studytask_api.py`:
  - `theses/{id}` thêm `studentUid`, `advisorUid`, `evidence`. Khi ghi, máy chủ kiểm tra uid đúng vai trò sinh viên, giáo viên; tệp minh chứng là tệp đã tải lên bằng `purpose=thesis`, tối đa 5 tệp.
  - `POST /api/upload?purpose=thesis`: chỉ Phòng Đào tạo và Admin; nhận PDF, JPG, PNG, tối đa 10 MB, kiểm tra cả nội dung tệp.
  - `GET /api/files/theses/<tệp>`: chỉ Phòng Đào tạo, Admin, sinh viên thực hiện và giảng viên hướng dẫn của khóa luận đang dẫn tới tệp.
- `deploy/nginx-studytask.conf`: `/uploads/theses/` đi qua API, không phục vụ trực tiếp.
- `pages/Theses.js`: chọn sinh viên (gõ MSSV hoặc họ tên) và giảng viên hướng dẫn từ tài khoản; tải, bỏ tệp minh chứng. Người không có quyền chỉ thấy số tệp.
- `scripts/seed_theses.py`: nạp khóa luận **mẫu** cho một khóa (mặc định khóa đã học xong), chia đều giảng viên bộ môn chuyên ngành, mỗi khóa luận một tệp PDF ghi rõ là dữ liệu mẫu; sao lưu CSDL trước khi ghi; `--dry-run`, `--remove`.

Thông tin khóa luận đã công bố (tên đề tài, sinh viên, giảng viên, tóm tắt, link toàn văn) vẫn hiện với mọi tài khoản đăng nhập như trước; chỉ tệp minh chứng bị giới hạn.

## Kiểm tra

- `tests/server/test_theses.py` 36/36 đạt (thêm vào CI); các kiểm thử máy chủ khác và `npm run test:logic` đạt; ESLint không báo lỗi; build thành công.
- Chạy bản build với API tạm: Phòng Đào tạo công bố khóa luận kèm tệp trên giao diện; sinh viên thực hiện và giảng viên hướng dẫn mở được tệp.

## Cài lên máy chủ

1. Cài bản có nhánh này (`deploy/deploy.sh` cài cả cấu hình nginx; thiếu cấu hình này thì tệp dưới `/uploads/theses/` bị phục vụ công khai).
2. `python3 scripts/seed_theses.py --data-dir /var/lib/studytask --dry-run`, xem số lượng, rồi chạy lại không có `--dry-run` bằng tài khoản chạy dịch vụ API.

## Giới hạn

- **Cập nhật 18/12/2026:** đã cài lên máy chủ và nạp dữ liệu (123 khóa luận mẫu kèm tệp minh chứng, nạp ngày 15/12 bằng `scripts/seed_theses.py`; bộ nạp sau đó đổi sang nhóm 1–3 sinh viên, xem [27](27-khoa-luan-nhom-sinh-vien.md)). Trước đó chưa cài.
- Dữ liệu nạp là dữ liệu giả lập, không phải khóa luận thật.
- Khóa luận mẫu cũ chưa gắn tài khoản vẫn hiển thị; khi sửa phải chọn tài khoản. Đến 18/12/2026 trên máy chủ còn **1** khóa luận như vậy (không có tệp minh chứng), chưa được gắn tài khoản hay gỡ.
- **Cập nhật 20/12/2026:** khóa luận còn lại (`t-demo-1`, đề tài demo đầu tiên của nhóm) được **giữ lại** và đã gắn vào tài khoản sinh viên `student`, giảng viên `teacher`; bỏ liên kết toàn văn trỏ tới tệp không còn. Đã đối chiếu (chỉ đọc) trên máy chủ. Ô MSSV của đề tài để trống vì ô chọn sinh viên không đọc MSSV trong hồ sơ (chưa sửa).
- Gỡ khóa luận hoặc bỏ tệp không xóa tệp trên đĩa; sau đó chỉ Phòng Đào tạo và Admin mở được.
