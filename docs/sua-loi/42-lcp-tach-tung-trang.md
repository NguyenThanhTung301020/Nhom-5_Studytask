# 42. LCP di động: tách mã từng trang, tải khi cần

Tiếp việc 4 tuần 11 ([biên bản 30](30-lcp-di-dong-tai-truoc-logo-chart-bootstrap.md)) theo yêu cầu tuần 12. Người thực hiện: Trương Thanh Vui. Ngày 22/12/2026. Công cụ AI: Claude Code.

## Vấn đề

LCP di động trên trang thật còn 2,96 s (18/12), chưa dưới mốc 2,9 s. Phần tử LCP là logo ở trang đăng nhập, do React vẽ, nên phải chờ tải và chạy xong gói JS chính. Gói này gồm mã của cả 22 trang: 770,63 kB (nén 225,71 kB).

## Cách sửa

- `app.js`: mỗi trang là một tệp riêng, tải khi mở (`React.lazy`, `Suspense`).
- Sau khi đăng nhập 2 giây, tải trước mã các trang còn lại để chuyển trang không phải chờ.
- `utils/lazyPage.js` (mới): tệp trang tải hỏng (mất mạng, hoặc vừa triển khai bản mới) thì hiện thông báo và nút **Tải lại**, không trắng trang.

## Số đo

Gói JS chính sau khi dựng: 770,63 kB → 256,40 kB (nén 225,71 → 85,26 kB).

Đo bản dựng trên máy (`vite preview`), trang đăng nhập, Chrome ẩn qua Playwright, màn hình 412×823, giả lập độ trễ 150 ms, 1,6 Mbps, CPU chậm 4 lần, 9 lượt mỗi bản, chạy xen kẽ:

| Trung vị | Trước | Sau |
|---|---|---|
| LCP | 2,37 s | **1,57 s** (−0,80 s) |
| FCP | 2,12 s | 1,35 s |
| Dung lượng tải | 290 KB | 153 KB |

**Đây không phải Lighthouse** và không phải trang thật, nên chỉ so trước với sau, không so với 2,96 s. Chưa được ghi là đạt mốc 2,9 s cho đến khi cài lên máy chủ và đo lại bằng Lighthouse như biên bản 30.

## Kiểm thử (22/12/2026)

| Lệnh | Kết quả |
|---|---|
| `npm run lint` | sạch |
| `npm run test:logic` | 322/322, gồm 2 ca mới cho `lazyPage` |
| `npm run build` | đạt |
| `playwright test --workers=1` (Chrome đã cài trên máy) | 6/6 |
| Mở lần lượt mọi mục menu: quản trị 19, giáo viên 16, sinh viên 16 trang (dữ liệu thử, chạy tạm, không lưu vào repo) | không trang hỏng, không lỗi JavaScript |

Chưa mở thử bằng vai trò Phòng Đào tạo và Phòng Tài chính.

## Giới hạn còn lại

- Trang đầu sau khi đăng nhập phải tải thêm một tệp nhỏ, có thể thấy vòng quay trong chốc lát.
- Sau đăng nhập, tổng dung lượng tải gần như cũ (các trang được tải trước lúc rảnh).
- 3 tệp CSS vẫn chặn hiển thị.

## Cài lên máy chủ và kiểm tra trên trang thật (24/12/2026)

PR 193 gộp ngày 22/12; cài `c639256` lên máy chủ lúc 01:55 UTC ngày 24/12, kiểm tra sau cài đạt (tệp khớp gói đã gửi, ba dịch vụ chạy).

| Kiểm tra trên https://sutdytask.io.vn | Kết quả |
|---|---|
| Gói JS chính đang phục vụ | 256,40 kB (trước khi cài: 770,63 kB); 35 tệp `.js` đều tải được |
| Mở lần lượt 19 trang bằng tài khoản quản trị (chỉ xem) | Trang nào cũng hiện, không ghi nhận lỗi JavaScript |
| LCP trang đăng nhập, giả lập bằng Playwright (412×823, độ trễ 150 ms, 1,6 Mbps, CPU chậm 4 lần), 9 lượt | Trung vị **1,78 s** (1,73 – 1,86 s); FCP 1,56 s; tải 156 KB |

**Số 1,78 s không phải Lighthouse** nên không so trực tiếp với 2,96 s (18/12). Chưa ghi đạt mốc 2,9 s cho đến khi đo lại bằng Lighthouse. Chưa thử các vai trò khác trên trang thật.
