# Đo LCP và Lighthouse sau khi chuyển Vite (việc 3 tuần 10)

Người đo: Trương Thanh Vui. Ngày: 07/12/2026.

## Cách đo

- Công cụ: Lighthouse 13.7.0, Chrome 158 chạy ẩn (headless), chỉ hạng mục Performance.
- Trang: `https://sutdytask.io.vn/` (màn hình đăng nhập, chưa đăng nhập). Máy chủ đang chạy `10786d4`.
- Hai chế độ: di động (mặc định của Lighthouse, giả lập mạng và CPU chậm) và máy tính (`--preset=desktop`). Mỗi chế độ 3 lần, lấy trung vị.

## Kết quả

| Chỉ số | Di động (3 lần) | Di động (trung vị) | Máy tính (3 lần) | Máy tính (trung vị) |
|---|---|---|---|---|
| Điểm Performance | 88, 89, 89 | **89** | 99, 99, 99 | **99** |
| LCP (s) | 3,47; 3,46; 3,46 | **3,46** | 0,89; 0,77; 0,75 | **0,77** |
| FCP (s) | 2,18; 2,16; 2,16 | 2,16 | 0,82; 0,61; 0,60 | 0,61 |
| Total Blocking Time (ms) | 115; 15; 16 | 16 | 0; 0; 0 | 0 |
| CLS | 0 | 0 | 0 | 0 |
| Dung lượng tải (KiB) | 481, 480, 480 | 480 | 480 | 480 |

## So với số cũ (LCP 2,9 s; 72/100)

Repo không ghi số cũ được đo bằng công cụ, thiết bị, chế độ hay trang nào, nên so sánh **chỉ mang tính tham khảo**.

- Điểm Performance: 72 → 89 (di động), cao hơn.
- LCP: 2,9 s → 3,46 s (di động), **không cải thiện theo số đo này**; máy tính 0,77 s.

## Nguyên nhân LCP di động còn cao (theo báo cáo Lighthouse)

- Phần tử LCP là ảnh `logo.png`; ảnh do React vẽ nên trình duyệt không thấy trong HTML ban đầu.
- 4 tệp từ `cdn.jsdelivr.net` chặn hiển thị: CSS Bootstrap, CSS Bootstrap Icons, `bootstrap.bundle.min.js`, `chart.js` (Lighthouse ước tính tiết kiệm khoảng 1,3 s).
- Mã chưa dùng ở trang đăng nhập khoảng 205 KiB (gói chính và `chart.js`).

## Hướng cải thiện (chưa làm)

Khai báo tải trước `logo.png`; tải `chart.js` và Bootstrap JS không chặn hiển thị; tách gói theo trang.
