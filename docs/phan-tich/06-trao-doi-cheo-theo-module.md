# Ghi chép trao đổi chéo theo module (trích lịch sử review pull request)

- **Việc:** 12 tuần 11, phần "tổ chức buổi thuyết trình chéo trong nhóm" ([Bảng 2] mục 2)
- **Ngày lập:** 18/12/2026
- **Người lập:** Nguyễn Thanh Tùng
- **Công cụ AI:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`) đọc lịch sử review bằng `gh` (chỉ đọc), chọn và tóm tắt các lượt hỏi đáp; nhóm kiểm tra.
- **Phân công module:** [Thiết kế 08] mục 12 (chốt 18/12/2026)

> **Nguồn và giới hạn.** Nhóm không có biên bản một buổi thuyết trình trực tiếp. Theo yêu cầu của Nguyễn Thanh Tùng (18/12/2026), phần này được lập từ **lịch sử review trên GitHub**:
>
> - người tạo pull request là người trình bày thay đổi của module;
> - người review là người đặt câu hỏi;
> - câu trả lời là phản hồi hoặc commit sửa theo review.
>
> Mọi câu hỏi dưới đây đều có trên pull request; nội dung được tóm tắt, không thêm câu hỏi hay câu trả lời nào ngoài pull request.

## 1. Mức độ review chéo

Số pull request đã gộp mà mỗi người review (Approve hoặc nhận xét) cho người khác, từ PR #1 đến #179 (174 PR đã gộp):

| Người review ↓ / Người tạo PR → | Nguyễn Thanh Tùng | Trần Đức Tùng | Trương Thanh Vui |
|---|---|---|---|
| Nguyễn Thanh Tùng | – | 13 | 47 |
| Trần Đức Tùng | 31 | – | 40 |
| Trương Thanh Vui | 26 | 21 | – |

Phần lớn lượt review chỉ ghi "đã xem và gộp". Mục 2 chỉ chọn các lượt có **câu hỏi hoặc yêu cầu sửa cụ thể** và có câu trả lời.

## 2. Các lượt hỏi đáp theo module

| # | Module (người phụ trách) | PR (người trình bày) | Người hỏi, ngày | Câu hỏi, góp ý | Trả lời, kết quả |
|---|---|---|---|---|---|
| 1 | M3 Phân quyền (Nguyễn Thanh Tùng) | #52 vá V4 (Nguyễn Thanh Tùng) | Trần Đức Tùng, 12/11 | (1) Nhật ký đầy 2000 sự kiện thì máy chủ cắt mất điểm quiz cũ. (2) Thử tay trang Quản lý lớp học bằng tài khoản giáo viên. (3) Giới hạn `refId` ≤ 100 ký tự. (4) Chỉ nhận sự kiện của môn sinh viên đang học | Nguyễn Thanh Tùng trả lời trên PR ngày 12/11, sửa cả 4 điểm ở `01886c5`: `trim_activity_events()` giữ sự kiện quiz; `ACTIVITY_REF_MAX`; `studies_subject()`; ghi kết quả thử tay vào mô tả PR; `test_activities.py` 162/162. Trương Thanh Vui xác nhận đã sửa, Trần Đức Tùng Approve 13/11 |
| 2 | M3 Phân quyền (Nguyễn Thanh Tùng) | #31 hoàn thiện rules (Nguyễn Thanh Tùng) | Trương Thanh Vui, 06/11 | Bản vá V4 mới sửa một phần | Trương Thanh Vui Approve, đề xuất dời phần còn lại sang tuần 6; vá hoàn toàn ở #52 (dòng 1) |
| 3 | M2, M4 API, hồ sơ | #41 đồng bộ `user.phone` (Trương Thanh Vui) | Trần Đức Tùng, 10/11 | Chỉ đồng bộ khi chính yêu cầu có gửi `profile.phone`; giá trị ghi lấy từ bản đã gộp, vì đó là bản đã qua kiểm tra | Trương Thanh Vui sửa ở `56aa6b6` ("sửa theo review PR41"); Trần Đức Tùng Approve cùng ngày |
| 4 | M4 Tài khoản, email (Nguyễn Thanh Tùng) | #27 luồng email cá nhân, đặt lại mật khẩu (Trương Thanh Vui) | Nguyễn Thanh Tùng, 04/11 | 11 câu hỏi, trong đó: bộ đếm 5 lần thử có reset khi xin mã mới không; giới hạn gửi lại có trả mã lỗi khác làm lộ tài khoản tồn tại không; lấy IP thật phía sau nginx thế nào; hạn mức gửi Gmail; có kiểm tra chứng chỉ TLS khi gửi SMTP không | Nguyễn Thanh Tùng Approve cùng ngày, ghi "đã được Thanh Vui giải đáp những thắc mắc". **Nội dung trả lời không ghi trên PR** |
| 5 | M7 Trắc nghiệm (Trần Đức Tùng) | #40 máy chủ chấm trắc nghiệm (Trương Thanh Vui) | Trần Đức Tùng, 10/11 | Chặn chủ tài khoản tự thêm sự kiện quiz trong `activity_write_ok()`. Máy chủ ghi sự kiện này bằng `doc_put()`, không qua `activity_write_ok()`, nên chặn ở đây không ảnh hưởng luồng chấm điểm | Trương Thanh Vui sửa ở `6dcfe70` ("sửa theo review PR40"); Trần Đức Tùng Approve cùng ngày |
| 6 | M11 Xét tốt nghiệp (Trương Thanh Vui); M9, M10 | #9 sáu trang mới, sổ điểm, lịch học (Trương Thanh Vui) | Nguyễn Thanh Tùng, 06/11 và 13/11 | Link minh chứng ở trang Xét tốt nghiệp không kiểm tra `http(s)`; xuất CSV ở sổ điểm bị chèn công thức (`=`, `@` đầu ô); mở trùng môn khi một mã môn nằm ở hai module bắt buộc; bớt môn còn dữ liệu chỉ cảnh báo | Nguyễn Thanh Tùng sửa lần đầu ở #37 (gộp 06/11). Review lần 2 (13/11) chạy thử lại, ghi còn 7 điểm R1–R7: R1 sửa ở #50; R2–R7 (chặn hẳn bớt môn còn dữ liệu, link minh chứng, CSV đề trắc nghiệm) sửa ở #56, Trần Đức Tùng chạy lại kiểm thử và Approve 13/11 |
| 7 | M12 Thư viện (Trương Thanh Vui) | #70 thư viện sách Archive (Trương Thanh Vui) | Trần Đức Tùng, 19/11 | API tải sách có kiểm tra đăng nhập, chặn dò đường dẫn. Riêng 33 sách chưa rõ giấy phép nên gỡ hoặc chỉ để link sang Archive.org | Trương Thanh Vui làm #78: lọc sách không rõ giấy phép, lệnh `--prune` gỡ sách. Nguyễn Thanh Tùng review và Approve 22/11 |
| 8 | M9 Nhập lớp (Trần Đức Tùng) | #113 lý do không đọc thẳng `.xlsx` (Trần Đức Tùng) | Trương Thanh Vui, 02/12 | Biên bản chưa đủ cho một việc lớn: cần xác định khả thi (rủi ro, công sức so với giá trị); nếu không làm thì phải có văn bản riêng, không chỉ sửa tệp phân tích có sẵn | PR có văn bản riêng [05-danh-gia-kha-thi-doc-xlsx.md](05-danh-gia-kha-thi-doc-xlsx.md). Trương Thanh Vui Approve cùng ngày: "thỏa điều kiện hạn chế mở rộng thêm chức năng và có văn bản ghi nhận" |
| 9 | M15 Hạ tầng (Trương Thanh Vui) | #39 kiểm thử đặt lại mật khẩu, script triển khai (Trương Thanh Vui) | Nguyễn Thanh Tùng, 09/11 | `deploy/evidence-check.sh` ghi sai mã thoát; script PowerShell kiểm tra trạng thái dịch vụ sai, có thể báo thành công khi lệnh thất bại; nên chờ API sẵn sàng trước khi chạy test | Trương Thanh Vui sửa ở `3f2cdd5` ("sửa theo review PR39"); Nguyễn Thanh Tùng Approve 10/11 |
| 10 | M16 Kiểm thử (Trần Đức Tùng) | #15 báo cáo kiểm thử rules (Trương Thanh Vui) | Nguyễn Thanh Tùng, 29/10 | Báo cáo nhắc tệp kiểm thử chuyên sâu, công cụ đột biến nhưng PR không có; dòng "Nhánh Git" để trống; thiếu nhật ký AI; tên tệp có hai khoảng trắng | Trương Thanh Vui trả lời trên PR ngày 01/11, sửa ở `c551ca4` (thêm 69 ca kiểm thử, `scripts/mutate.mjs`, nhật ký AI). Nguyễn Thanh Tùng kiểm tra từng điểm, ghi "Đạt", Approve |
| 11 | M16 Kiểm thử (Trần Đức Tùng) | #25 lưu ý lỗi Emulator trên Windows (Trần Đức Tùng) | Nguyễn Thanh Tùng, 04/11 | Lệnh tắt cổng quá rộng (tắt mọi tiến trình giữ cổng, ẩn lỗi); cổng 5500 không phải của Emulator; mã `0xC000013A` thường là Ctrl+C | Trần Đức Tùng sửa README ở `277faac`; Nguyễn Thanh Tùng Approve cùng ngày, kèm gợi ý nhỏ không bắt buộc |

## 3. Tổng hợp

| Module | Có lượt hỏi đáp (mục 2) |
|---|---|
| M2, M3, M4, M7, M9, M11, M12, M15, M16 | Có |
| M1, M5, M6, M8, M10, M13, M14 | Không. Các PR của những module này chỉ có Approve kèm tóm tắt hoặc "đã xem và gộp" |

Mỗi thành viên vừa hỏi vừa trả lời: Nguyễn Thanh Tùng hỏi ở dòng 4, 6, 9, 10, 11 và trả lời ở dòng 1, 2; Trần Đức Tùng hỏi ở dòng 1, 3, 5, 7 và trả lời ở dòng 8, 11; Trương Thanh Vui hỏi ở dòng 2, 8 và trả lời ở dòng 3–7, 9, 10.

### Phạm vi dừng lại

Nhóm dừng ở mức hiện tại, không tổ chức thêm buổi thuyết trình trực tiếp vì không đủ thời gian; với quy mô sản phẩm (đồ án tốt nghiệp hệ không chính quy, 3 sinh viên), trao đổi chéo qua review pull request được ghi nhận là hình thức thuyết trình chéo của nhóm (Nguyễn Thanh Tùng ghi nhận ngày 18/12/2026). Các điểm sau là giới hạn phạm vi, không phải lỗi:

- Trao đổi bằng văn bản trên pull request, không có thời lượng hay phần trình bày toàn bộ module.
- Dòng 4: câu trả lời diễn ra ngoài GitHub, không có nội dung.
- Bảy module chưa có lượt hỏi đáp; câu hỏi gợi ý ở [Thiết kế 08] mục 13 dùng để tham khảo khi cần giải thích các module này.

[Bảng 2]: 01-nhan-xet-gvhd-gvpb.md
[Thiết kế 08]: ../thiet-ke/08-kien-truc-tong-quan-va-phan-cong-module.md
