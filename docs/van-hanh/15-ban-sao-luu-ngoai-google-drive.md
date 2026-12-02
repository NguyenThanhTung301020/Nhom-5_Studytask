# Bản sao lưu ngoài máy trên Google Drive (việc 5 tuần 8 và việc 7 tuần 9)

- Việc 5 tuần 8: tải bản `.7z` đã mã hóa lên nơi lưu trữ ngoài máy và ghi link vào repo (bản 17/11).
- Việc 7 tuần 9: bản sao lưu ngoài mới có PDF kho sách. Trương Thanh Vui chép, Nguyễn Thanh Tùng tải lên, Trần Đức Tùng review (bản 26/11 và 30/11).
- Người thực hiện: Nguyễn Thanh Tùng. Claude Code (AI) soạn script mã hóa, tính SHA256 và soạn tệp này theo yêu cầu; cần ghi vào nhật ký sử dụng AI.
- Người review: Trương Thanh Vui (bản 17/11), Trần Đức Tùng (bản 26/11 và 30/11).
- Cập nhật lần cuối: 02/12/2026.

## 1. Link

**Link thư mục Google Drive chứa cả 3 bản `.7z` đã mã hóa:** https://drive.google.com/drive/folders/1vwrjuerySTKyTeQecDQEKXAEu75tptbl

**Bản mới nhất: `studytask-tu-may-chu-2026-11-30.7z`**, chụp lúc 29/11/2026 20:01 UTC (03:01 ngày 30/11/2026 giờ Việt Nam).

- Quyền truy cập chung: **Hạn chế**. Chỉ người được thêm mới mở được; không để "Bất kỳ ai có đường liên kết". Repo này là public nên ai cũng thấy link ghi ở đây; quyền truy cập do Google Drive kiểm soát.
- Người được thêm quyền: Trần Đức Tùng và Trương Thanh Vui, dùng tài khoản sinh viên của trường. Không ghi địa chỉ email ở đây. Cả hai chỉ có quyền **Người xem** (Nguyễn Thanh Tùng kiểm tra trong hộp thoại Chia sẻ ngày 02/12/2026). Chỉ chủ sở hữu được sửa hoặc xóa tệp.
- Chủ sở hữu thư mục và tệp: tài khoản sinh viên HCMUTE của Nguyễn Thanh Tùng.
- Link cũ của bản 17/11 (`…/file/d/1ccmuUtg…/view`) **không còn dùng được** (trả 404) vì thư mục cũ đã bị xóa ngày 02/12/2026 (xem mục 3). Bản 17/11 hiện nằm trong thư mục mới ở trên.

## 2. Các tệp đã tải lên

| Hạng mục | Bản 17/11 | Bản 26/11 | Bản 30/11 (mới nhất) |
|---|---|---|---|
| Tên tệp | `studytask-tu-may-chu-2026-11-17.7z` | `studytask-tu-may-chu-2026-11-26.7z` | `studytask-tu-may-chu-2026-11-30.7z` |
| Kích thước | 666636933 byte (636 MiB) | 1458385413 byte (1,36 GiB) | 1455719573 byte (1,36 GiB) |
| SHA256 | `3C9D2B1068CDD0D0AD9B03281AAC8937057D8C1B5EFA65AA5899F79493D321FB` | `BCAD2806519B54B0574462A566F8996D19D2E06EF18BE342FAA770BDEA16E8CD` | `FFC02427942C9931494C2CD786F4C572CB5A4E90EFECB259158C8130500C728E` |
| Thời điểm chụp mới nhất trong tệp | 16/11/2026 20:05 UTC | 26/11/2026 06:57 UTC | 29/11/2026 20:01 UTC |
| Nội dung | 12 bản sao lưu ngày từ 06/11 đến 16/11/2026 và `backup.log` (49 thư mục, 8386 tệp). Xem [biên bản 09](09-bien-ban-sao-luu-ra-o-ngoai-2026-11-11.md) mục 3 | Bản `2026-11-26_065729` (CSDL 19505152 byte, 1445 tệp tải lên, 262 PDF kho sách), `backup.log`, và thư mục `ban-truoc-thay-doi-26-11` (các bản CSDL chụp tay trước khi triển khai, giả lập HK1 và dọn dữ liệu demo ngày 26/11). Tổng 9 thư mục, 1720 tệp, 1630973156 byte trước khi nén | Bản `2026-11-29_200130` (CSDL 19505152 byte, 1445 tệp tải lên, 262 PDF kho sách) và `backup.log`. Tổng 7 thư mục, 1715 tệp, 1601443336 byte trước khi nén |
| Có PDF kho sách | Không | Có (262) | Có (262) |
| Ngày mã hóa | 17/11/2026 | 02/12/2026 | 02/12/2026 |

- **Mã hóa** (cả 3 bản): 7-Zip AES-256, có mã hóa cả tên tệp (`-mhe=on`). Bản 26/11 và 30/11 được mã hóa bằng script `ma-hoa-ban-sao-luu.ps1`. Script nằm ở thư mục cha của repo, không đưa vào repo. Mật khẩu được nhập từ bàn phím, không in ra màn hình.
- **Mật khẩu: không ghi ở đây, trong repo hay trong nhật ký AI.** Mật khẩu được cất trong trình quản lý mật khẩu Google của Nguyễn Thanh Tùng (biên bản 09 mục 3). AI không thấy mật khẩu.
- Thông tin bản chụp lấy từ `MANIFEST.txt` trong từng bản. Ngày 24/11/2026, SHA256 của bản 17/11 ở `D:\…` và bản chép ở `C:\backup\…` trùng với giá trị trên.

## 3. Kiểm tra

| Kiểm tra | Kết quả |
|---|---|
| Bản 17/11: tải lại từ Drive về thư mục `Downloads` rồi so SHA256 với bản gốc (24/11) | **Trùng**: `3C9D2B10…93D321FB`, 666636933 byte |
| Bản 26/11 và 30/11: chạy `7z t` với đúng mật khẩu ngay sau khi nén (02/12) | Cả hai báo `Everything is Ok`. Số tệp trong tệp nén bằng số tệp trong thư mục gốc (1720 và 1715) |
| Bản 26/11 và 30/11: tính lại SHA256 trên máy sau khi nén | Trùng với giá trị script in ra (bảng mục 2) |
| Dung lượng hiển thị trên Drive (02/12) | 635,8 MB, 1,36 GB và 1,36 GB, khớp với bảng mục 2. Drive chỉ hiện số đã làm tròn, không hiện từng byte |
| Mở link thư mục mới khi chưa đăng nhập Google (02/12) | Drive chuyển sang trang đăng nhập, không hiện danh sách tệp |
| Hộp thoại Chia sẻ của thư mục mới (02/12) | Quyền truy cập chung: **Hạn chế**. Chủ sở hữu và 2 thành viên nhóm, cả hai có quyền **Người xem** |
| Mở link thư mục cũ và link tệp cũ của bản 17/11 khi chưa đăng nhập (02/12) | Cả hai trả **404** |

**Lịch sử nơi lưu:** khi mới tải lên (02/12), bản 26/11 và 30/11 nằm trong một thư mục con của thư mục nhóm "Backup Đồ Án Tốt Nghiệp". Thư mục này đang để "Bất kỳ ai có đường liên kết đều có thể chỉnh sửa", nên tệp có thể bị xóa hoặc thay bởi người có link. Cùng ngày, cả 3 bản được chuyển sang thư mục mới nằm trong "Drive của tôi", để **Hạn chế**. Thư mục cũ đã bị xóa và thùng rác Drive đã được dọn.

## 4. Giới hạn và việc còn lại

- **Chưa thử khôi phục từ Drive với bản 26/11 và 30/11:** chưa tải lại về để so SHA256 và chạy `7z t`. Kiểm tra mới làm trên tệp ở máy trước khi tải lên. Bản 17/11 trong thư mục mới cũng chưa được so lại SHA256 sau khi chuyển chỗ. Đề xuất người review (Trần Đức Tùng) tải bản 30/11 về, so SHA256 với bảng mục 2 và chạy `7z t`.
- Bản trên Drive **không tự cập nhật**. Các bản sao lưu sau 29/11/2026 20:01 UTC chưa có bản ngoài máy được mã hóa.
- Dung lượng Drive là 15 GB, dùng chung với Gmail và Ảnh; 3 bản hiện chiếm khoảng 3,4 GB. Mỗi bản mới khoảng 1,4 GB, nên cần xóa bớt bản cũ khi chép thêm (bản 26/11 gần trùng nội dung với bản 30/11).
- Tệp nằm trên tài khoản sinh viên của trường: tài khoản có thể bị khóa hoặc xóa sau khi ra trường, khi đó các bản này mất. Trước thời điểm đó cần chuyển sang nơi lưu trữ khác.
- Nếu mất mật khẩu thì không mở được tệp. Nếu tài khoản Google bị chiếm thì người lấy được chỉ có tệp đã mã hóa, nhưng vẫn nên đổi mật khẩu ứng dụng email (`mail-config`) như biên bản 09 mục 3.
- Hai thư mục gốc chưa mã hóa (`studytask-tu-may-chu-2026-11-26` và `-11-30`) vẫn còn trên ổ D máy Nguyễn Thanh Tùng. Hai thư mục này có `config/mail.json` và `studytask.db`. Xóa hay giữ do Nguyễn Thanh Tùng quyết định; chưa xóa tính đến 02/12/2026.
