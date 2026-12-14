# Máy chủ StudyTask (thay Firebase)

API Python chỉ dùng thư viện chuẩn, lưu dữ liệu bằng SQLite. Lý do chuyển đổi và bằng chứng: [docs/thiet-ke/06-chuyen-firebase-sang-may-chu-rieng.md](../docs/thiet-ke/06-chuyen-firebase-sang-may-chu-rieng.md).

## Chạy thử trên máy cá nhân

```bash
export STUDYTASK_DATA=/tmp/studytask-dev        # nơi lưu cơ sở dữ liệu và file tải lên
python3 server/studytask_api.py create-user admin MatKhau123 admin "Quản trị viên"
python3 server/studytask_api.py serve           # nghe 127.0.0.1:8787
```

API chỉ phục vụ `/api/*`. Để chạy cả giao diện cần một web server chuyển `/api/` tới cổng 8787 và `/uploads/` tới thư mục `uploads` (xem `deploy/nginx-studytask.conf`). Riêng `/uploads/submissions/` (bài nộp của sinh viên) không phục vụ trực tiếp: nginx chuyển về `GET /api/files/submissions/<tên tệp>`, API kiểm tra đăng nhập và chỉ cho người nộp hoặc nhân viên (admin/giáo viên/đào tạo) tải; phản hồi `Cache-Control: private, no-store`. Tệp nộp trước khi có bảng `submission_files` không có chủ ghi nhận nên chỉ nhân viên mở được. `/uploads/notices/` (công văn, minh chứng, biểu mẫu) cũng đi qua `GET /api/files/notices/<tên tệp>`: mọi tài khoản đã đăng nhập mở được; tải lên bằng `/api/upload?purpose=notice`, chỉ người được đăng tin. `/uploads/theses/` (tệp minh chứng khóa luận) đi qua `GET /api/files/theses/<tên tệp>`: chỉ Phòng Đào tạo, Admin, sinh viên thực hiện và giảng viên hướng dẫn mở được; tải lên bằng `/api/upload?purpose=thesis` (Phòng Đào tạo, Admin).

## Lệnh quản trị

| Lệnh | Việc làm |
|---|---|
| `create-user USERNAME PASSWORD ROLE "Tên"` | Tạo tài khoản. `ROLE`: `admin`, `teacher`, `training`, `finance`, `student`. Tên đăng nhập 3–32 ký tự `a-z 0-9 . _ -` |
| `set-password USERNAME PASSWORD` | Đặt lại mật khẩu (đăng xuất mọi phiên) |
| `delete-user USERNAME` | Xóa tài khoản và dữ liệu liên quan |
| `mail-config SMTP_HOST PORT USER "Tên <mail>"` | Lưu cấu hình gửi email (hỏi mật khẩu SMTP, ghi vào `$STUDYTASK_DATA/mail.json`, quyền 600) |
| `mail-test EMAIL` | Gửi thử một thư |

Biến môi trường: `STUDYTASK_DATA` (mặc định `/var/lib/studytask`), `STUDYTASK_PORT` (mặc định 8787), `STUDYTASK_MAIL_DEBUG=1` (chỉ để thử: ghi nội dung email ra log thay vì gửi).

### Gửi email (mã khôi phục mật khẩu)

Với Gmail: bật xác minh 2 bước, tạo "mật khẩu ứng dụng" tại https://myaccount.google.com/apppasswords, rồi

```bash
python3 /opt/studytask/studytask_api.py mail-config smtp.gmail.com 587 TEN@gmail.com "StudyTask <TEN@gmail.com>"
python3 /opt/studytask/studytask_api.py mail-test email_nhan@example.com
```

Không cần khởi động lại dịch vụ. Lỗi gửi được ghi dòng `MAIL-ERROR` trong `journalctl -u studytask-api`.

## Các tuyến API

| Nhóm | Tuyến |
|---|---|
| Xác thực | `POST /api/auth/login`, `/logout`, `/forgot`, `/reset`, `/change-password`; `GET /api/auth/me` |
| Tài khoản | `GET /api/account`; `POST/DELETE /api/account/email`, `POST /api/account/email/verify`; `POST/DELETE /api/account/avatar` |
| Dữ liệu | `GET /api/doc/{collection}`, `GET/PUT/DELETE /api/doc/{collection}/{id}`, `POST /api/doc/{collection}/{id}/append` |
| Quản trị | `POST /api/admin/users`, `POST /api/admin/users/{uid}/password`, `DELETE /api/admin/users/{uid}` |
| File | `POST /api/upload?filename=` (giáo viên/admin), `POST /api/upload?filename=&hw=` (sinh viên nộp bài) |
| Bài nộp | `DELETE /api/homework/{id}/submission` (sinh viên hủy nộp / bỏ đánh dấu: xóa `homeworkSubs[id]`, sự kiện `homework` trong `activities`, tệp và dòng `submission_files` của chính mình); `POST /api/homework/{id}/submission/prune` `{keep}` (cập nhật bài nộp: xóa các tệp bài nộp khác của chính mình cho bài này, giữ tệp `keep`) |
| Liên hệ | `GET /api/chat/status`, `/boxes`, `/students` (giáo viên), `/threads`, `/messages`; `POST /api/chat/messages`, `/read`, `/upload?filename=`; `GET /api/files/chat/{id}`; `GET /api/events` (Server-Sent Events) |

Phân quyền theo vai trò nằm trong hàm `can()`, chuyển từ `firestore.rules`.

Ghi `sharedData/global` (`PUT` và `append`): sau khi qua `can()`, máy chủ kiểm tra cấu trúc, kiểu dữ liệu của deadline, bài tập, tài liệu, lịch học mới hoặc đã đổi và của điểm nhập tay (`guard_shared_data`). Sai thì trả 400 `bad-deadline`, `bad-homework`, `bad-material`, `bad-schedule` hoặc `bad-grades`, không ghi gì. Quy tắc từng trường: [docs/sua-loi/22-kiem-tra-cau-truc-du-lieu-ghi.md](../docs/sua-loi/22-kiem-tra-cau-truc-du-lieu-ghi.md).

Danh sách tài khoản `GET /api/doc/user`: Admin, giáo viên, Đào tạo, Tài chính nhận mọi tài khoản; sinh viên chỉ nhận hồ sơ của mình và `name`, `role`, `subjectIds` của giáo viên dạy môn mình học. Sinh viên đọc lẻ `GET /api/doc/user/{uid}` của người khác bị từ chối (403).

## Kiểm thử

```bash
python3 tests/server/test_migrate.py
python3 tests/server/test_account.py
python3 tests/server/test_users.py
bash tests/server/test_submit.sh
```

Mỗi bộ test tự tạo cơ sở dữ liệu tạm và cổng riêng, không đụng dữ liệu thật. Cũng chạy tự động trong job `server-tests` của CI.

Nạp dữ liệu giả lập quy mô lớn để đo chịu tải và lưu trữ: `python3 scripts/seed_curriculum.py --data-dir <thư mục MỚI> --preset medium`, kiểm tải bằng `scripts/loadtest_studytask.py`. Mật khẩu của tài khoản sinh ra là `<vai trò>123` (đoán được), vì vậy **chỉ dùng với bản chạy riêng, không nạp vào dữ liệu thật**: xem [docs/van-hanh/10-du-lieu-kiem-tai-tu-khung-dao-tao.md](../docs/van-hanh/10-du-lieu-kiem-tai-tu-khung-dao-tao.md).

## Triển khai lên Ubuntu

```bash
sudo bash deploy/deploy.sh
```

Máy chủ cần Node 20.19+ hoặc 22.12+ cài cho cả hệ thống (gói `nodejs` mặc định của Ubuntu 24.04 là bản 18, không đủ) và mạng để tải gói. Script dựng giao diện trước tiên; thiếu Node hoặc dựng lỗi thì dừng, chưa thay đổi gì. Không cài Node trên máy chủ thì dùng `scripts/van-hanh/trien-khai-tu-may-ca-nhan.ps1` (dựng trên máy cá nhân, gửi `dist/`, chạy `deploy.sh --prebuilt`).

Lùi giao diện về bản ngay trước đó: `sudo mv /var/www/studytask /var/www/studytask.loi && sudo mv /var/www/studytask.prev /var/www/studytask`. Lệnh này không lùi API; muốn lùi trọn bản thì `git checkout` commit trước rồi chạy lại `deploy.sh`.

Script cài API vào `/opt/studytask`, đăng ký dịch vụ systemd `studytask-api`, dựng giao diện bằng Vite rồi chép `dist/` vào `/var/www/studytask` (bản trước giữ ở `/var/www/studytask.prev`) và nạp cấu hình nginx. Dữ liệu nằm ở `/var/lib/studytask` (ngoài thư mục web). Báo cáo thông số máy chủ: `bash deploy/server-report.sh`.

## Sao lưu

```bash
sudo tar czf ~/studytask-backup-$(date +%F).tar.gz /var/lib/studytask
```

## Liên hệ (hộp thư và quyền)

Mỗi hội thoại là cặp (người hỏi, hộp thư nhận). Quản trị viên, Phòng Đào tạo, Phòng Tài chính dùng hộp thư chung theo vai trò; mỗi giáo viên có hộp thư riêng. Sinh viên gửi được ba đơn vị và giáo viên đang dạy mình; giáo viên gửi ba đơn vị; phòng ban gửi Admin. Chỉ người hỏi và bên nhận đọc được (Admin không đọc hộp thư khác). Giáo viên được nhắn trước sinh viên mình đang dạy; phòng ban chỉ trả lời.

Tệp đính kèm (ảnh, PDF, Word, Excel, txt, zip; tối đa 10MB/tệp, 5 tệp/tin, 30 tệp/ngày) nằm ở `$STUDYTASK_DATA/chat-files/`, ngoài `uploads/`, chỉ tải qua API. Không cần đổi nginx; khi cài cần cập nhật cả script sao lưu để thư mục này được sao lưu.
