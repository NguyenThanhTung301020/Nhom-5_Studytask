# Theo dõi các yêu cầu bổ sung trong tuần 12

Người lập: Trương Thanh Vui. Ngày: 22/12/2026, cập nhật 24/12/2026. Công cụ AI: Claude Code. Tình trạng nộp trên trang Quản lý Đề tài cần kiểm lại trước khi chốt.

| # | Yêu cầu | Tình trạng ngày 24/12 | Người phụ trách (kế hoạch tuần 12) |
|---|---|---|---|
| 1 | Nộp minh chứng còn thiếu lên trang Quản lý Đề tài | Xem bảng dưới. Hạn 25/12, báo cáo cuối 26/12 | Cả nhóm |
| 2 | Sửa link demo trong bản cam kết; theo dõi duyệt bảng phân công | Link trong bản cam kết (`sutdytask.io.vn`) là **đúng**: trả HTTP 200, còn `studytask.io.vn` không tồn tại trong DNS. Đã sửa đề cương báo cáo tổng kết. Cần báo giảng viên hướng dẫn để sửa chỗ ghi `studytask.io.vn` ở hạng mục đã nộp | Cả nhóm |
| 3 | Hoàn thành kế hoạch tuần 12: lỗi tồn đọng, biên bản sửa lỗi, minh chứng triển khai | Việc 1, 2, 3, 5, 8, 17 đã gộp; `c639256` (gồm PR 193, 194) đã cài ngày 24/12, biên bản 38, 39, 42 có kết quả thử. Việc 12, 14 đã đóng gói, chưa nộp | Trương Thanh Vui, Trần Đức Tùng |
| 4a | Giảm LCP trên di động dưới 2,9 giây | **Chưa ghi đạt**: đã tách mã từng trang, gộp PR 193 và cài ngày 24/12. Giả lập Playwright trên trang thật 1,78 giây, nhưng chưa đo lại bằng Lighthouse (lần đo Lighthouse gần nhất 2,96 giây, 18/12). Xem [biên bản 42](../sua-loi/42-lcp-tach-tung-trang.md) | Trương Thanh Vui (tuần 12), Nguyễn Thanh Tùng (tuần 11) |
| 4b | Theo dõi RSS đủ 2–3 tuần, ghi số liệu | **Đang theo dõi**: khoảng 9 ngày, trung vị 51 MB, cao nhất 79 MB ([báo cáo 01](../van-hanh/01-bao-cao-suc-khoe-may-chu.md) mục 8.4o). Đủ 2 tuần khoảng 29/12, đủ 3 tuần khoảng 05/01/2027 | Trương Thanh Vui |
| 5a | Lên lịch thuyết trình chéo | **Chưa có lịch**. Tuần 11 mới ghi chép trao đổi chéo từ lịch sử review ([tài liệu 06](../phan-tich/06-trao-doi-cheo-theo-module.md)) | Nguyễn Thanh Tùng |
| 5b | Minh chứng kết quả nổi bật | Đã ghi "chưa có" và hạn chế của nhóm ([tài liệu](01-minh-chung-ket-qua-noi-bat.md)); chờ hướng dẫn của giảng viên nếu cần trình bày khác | Trương Thanh Vui |

## Minh chứng cần nộp và vị trí tài liệu

| Minh chứng | Việc | Phụ trách | Tài liệu trong repo | Ghi chú |
|---|---|---|---|---|
| Link repository | 9 | Nguyễn Thanh Tùng | <https://github.com/NguyenThanhTung301020/Nhom-5_Studytask> | Repo công khai |
| SRS/SDD và sơ đồ | 11 | Trần Đức Tùng | [docs/thiet-ke/](../thiet-ke/), kiến trúc tổng quan ở [tài liệu 08](../thiet-ke/08-kien-truc-tong-quan-va-phan-cong-module.md) | Chưa thấy tệp SRS riêng |
| Kế hoạch kiểm thử, test case, độ phủ, defect | 13 | Trần Đức Tùng | [docs/kiem-thu/](../kiem-thu/), [tests/](../../tests/), [docs/sua-loi/](../sua-loi/) | Chưa đo độ phủ |
| Phân tích tĩnh, quét secret, quy ước mã | 12 | Trương Thanh Vui | [Báo cáo phân tích](../kiem-thu/phan-tich-tinh-quet-secret-tuan-12.md), [quy ước mã nguồn](../quy-uoc/quy-uoc.md#03-quy-uoc-ma-nguon) | Gói phân tích sâu nộp kèm trên trang, không đưa lên repo |
| Pipeline, lịch sử chạy và triển khai | 14 | Trương Thanh Vui | [ci.yml](../../.github/workflows/ci.yml), [pr-guard.yml](../../.github/workflows/pr-guard.yml), [lịch sử chạy](https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/actions) | Gói báo cáo triển khai nộp kèm trên trang, không đưa lên repo |
| Thực nghiệm người dùng | 15 | Nguyễn Thanh Tùng | [Biên bản tuần 10](../kiem-thu/bien-ban-thu-nghiem-nhom-sinh-vien-tuan-10.md), [tuần 11](../kiem-thu/bien-ban-thu-nghiem-nhom-sinh-vien-tuan-11.md), [khảo sát 17/12](../kiem-thu/ket-qua-khao-sat-thu-nghiem-17-12.md) | |
| Báo cáo tổng kết | 18 | Nguyễn Thanh Tùng | [Đề cương](00-de-cuong.md), [kết quả nổi bật](01-minh-chung-ket-qua-noi-bat.md) | Mới có đề cương |
