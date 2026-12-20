# Thử trên web thật bằng tài khoản đăng nhập (việc 5 tuần 12)

Ngày 20/12/2026, `https://sutdytask.io.vn`. Trương Thanh Vui đăng nhập, Claude Code (`claude-sonnet-5-5`) thao tác và ghi kết quả. Chỉ xem, không đăng, gửi hay lưu gì.

## Lượt 1: sinh viên mẫu `sv2610024`

| Biên bản | Nội dung thử | Kết quả | Ảnh |
|---|---|---|---|
| 25 | Bảng điểm trên máy tính: điểm thành phần và tỉ lệ là cột | Đạt (hiển thị); cuối kỳ ghi "Chưa có" | [ảnh](anh/web-that-tuan-12/sv-01-bang-diem-may-tinh.jpg) |
| 25 | Khổ 360 px: nút "Điểm thành phần", không cuộn ngang | Đạt | [ảnh](anh/web-that-tuan-12/sv-07-bang-diem-360px.jpg) |
| 24 | Bảng điểm, ô chọn môn ở Quy chế điểm chỉ có học phần đã đến kỳ | 5/5 học phần học kỳ 1. Tài khoản không đăng ký học phần chưa đến kỳ nên **chưa kiểm được việc ẩn** | [ảnh](anh/web-that-tuan-12/sv-04-o-chon-mon.jpg) |
| 18 | Nút "Hỏi Phòng Đào tạo": chọn sẵn nơi nhận, điền sẵn ngữ cảnh; thấy giảng viên của 5 môn | Đạt (không gửi tin) | [ảnh](anh/web-that-tuan-12/sv-02-lien-he.jpg) |
| 16 | Sinh viên không có nút đăng tin; có tab Lưu trữ với bộ lọc năm, lĩnh vực | Đạt; kho đang trống nên chưa thử tải công văn | [ảnh](anh/web-that-tuan-12/sv-06-luu-tru.jpg) |

## Phát hiện: tỉ lệ điểm ở Bảng điểm sinh viên khác Quy chế điểm

Môn Triết học Mác - Lênin (GEN101), cùng tài khoản, cùng lúc:

| Thành phần | Quy chế điểm ([ảnh](anh/web-that-tuan-12/sv-03-quy-che-diem-ti-le.jpg)) | Bảng điểm |
|---|---|---|
| Chuyên cần | 4% | 4% |
| Bài tập / TN | 35% | 25% |
| Giữa kỳ | 11% | 21% |
| Cuối kỳ | 50% | 50% |

Nguyên nhân theo đọc mã: `gradeBreakdown` (`utils/graduationAudit.js`) chỉ đếm cột bài tập **đã có điểm** khi tính tỉ lệ tự động; Quy chế điểm đếm mọi cột (18 cột), và Bảng điểm của giáo viên (`components/GradeBook.js`) cũng truyền mọi cột. Trang Xét tốt nghiệp dùng cùng hàm này nên điểm tổng kết có thể lệch với bảng điểm của giáo viên. **Chưa sửa.** Cần đối chiếu thêm bằng tài khoản giáo viên.

## Lượt 2: giáo viên `gvllct01` (17 học phần, 3 học phần chưa đến kỳ)

| Biên bản | Nội dung thử | Kết quả | Ảnh |
|---|---|---|---|
| 24 | Ô chọn môn ở Quy chế điểm và Bảng điểm | Đạt: 14/17 học phần, không có 3 học phần chưa đến kỳ | [ảnh](anh/web-that-tuan-12/gv-03-o-chon-mon.jpg) |
| 04 | Mở Bảng điểm & Chấm điểm | Đạt: mở được, 96 sinh viên, cột Giữa kỳ 11%, Cuối kỳ 50% | [ảnh](anh/web-that-tuan-12/gv-01-bang-diem.jpg) |
| 04 | Mở Theo dõi hoạt động (báo cáo lớp) | Đạt: sĩ số, tỉ lệ và điểm trung bình hiển thị | [ảnh](anh/web-that-tuan-12/gv-02-theo-doi-hoat-dong.jpg) |
| 18 | Hộp thư đến riêng, nút "Nhắn sinh viên" | Đạt (hộp thư trống, không gửi tin) | [ảnh](anh/web-that-tuan-12/gv-04-hop-thu.jpg) |
| 16 | Giáo viên chưa được phân công không có nút đăng tin | Đạt | [ảnh](anh/web-that-tuan-12/gv-05-tin-tuc.jpg) |

Ô chọn môn ở Deadline và Trắc nghiệm chưa thử trong lượt này.

Đối chiếu phát hiện ở lượt 1: Bảng điểm giáo viên ghi Giữa kỳ **11%**, khớp Quy chế điểm; Bảng điểm sinh viên ghi 21%. Lỗi nằm ở phía sinh viên.

## Lượt 3: Phòng Đào tạo `daotao`

| Biên bản | Nội dung thử | Kết quả | Ảnh |
|---|---|---|---|
| 16 | Có nút "Đăng tin"; lĩnh vực khóa ở "Đào tạo", đơn vị đăng là "Phòng Đào tạo"; đủ loại thông báo mới | Đạt (mở biểu mẫu rồi hủy, không đăng) | [ảnh](anh/web-that-tuan-12/dt-02-dang-tin-linh-vuc.jpg) |
| 18 | Hộp thư chung của phòng, không có nút nhắn trước sinh viên | Đạt (hộp thư trống) | [ảnh](anh/web-that-tuan-12/dt-03-hop-thu.jpg) |

## Lượt 4: quản trị viên `admin`

| Biên bản | Nội dung thử | Kết quả | Ảnh |
|---|---|---|---|
| 04 | Mở Bảng điểm & Chấm điểm | Đạt: mở được | [ảnh](anh/web-that-tuan-12/ad-01-bang-diem.jpg) |
| 04 | Mở Theo dõi hoạt động | Đạt: mở được | [ảnh](anh/web-that-tuan-12/ad-02-theo-doi-hoat-dong.jpg) |
| 16 | Đăng tin được mọi lĩnh vực (Thông báo chung, Đào tạo, Tài chính) | Đạt (mở biểu mẫu rồi hủy) | [ảnh](anh/web-that-tuan-12/ad-03-dang-tin-linh-vuc.jpg) |
| 16 | Phân quyền đăng tin cho giáo viên | Đạt: có ở Quản trị → **Phân công môn học** (biên bản 16 ghi là "danh sách người dùng"); không thay đổi gì | [ảnh](anh/web-that-tuan-12/ad-04-phan-quyen-dang-tin.jpg) |

Ghi nhận thêm, chưa tìm nguyên nhân: môn GEN101 học kỳ 1 2026-2027, tab Bảng điểm ghi **276** sinh viên, tab Theo dõi hoạt động ghi **245** (bằng số sinh viên đăng ký môn trên máy chủ).

## Chưa thử

- Việc ẩn học phần chưa đến kỳ ở phía sinh viên (không sinh viên mẫu nào đăng ký học phần như vậy).
- Ô chọn môn ở Deadline và Trắc nghiệm trên web thật.
- Gửi tin nhắn, đăng tin, tải công văn: không thử để không tạo dữ liệu trên web đang chạy.
