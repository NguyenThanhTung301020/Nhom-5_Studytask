# 17. Khung thông báo tràn ra ngoài màn hình trên điện thoại

Việc ngoài kế hoạch tuần 10. Nhánh `fix/khung-thong-bao-tran-dien-thoai`, cắt từ `origin/master` 9bc445f.

## Hiện tượng

Trên điện thoại, bấm chuông thông báo thì khung danh sách bị cắt ở mép trái: mất chữ đầu của tiêu đề ("Thông báo" còn "báo", "Lịch thi" còn "thi") và biểu tượng của từng thông báo.

## Nguyên nhân

Khung rộng 340 px, neo cạnh phải vào nút chuông (`right: 0` viết thẳng trong `components/Navbar.js`). Bên phải chuông còn nút bảng màu và avatar nên chuông cách mép phải màn hình khoảng 100 px; khung 340 px (tối đa 92vw) vì thế lòi ra ngoài mép trái.

## Cách sửa

- `components/Navbar.js`: bỏ `style` vị trí viết thẳng, chuyển sang lớp `.notif-panel` trong CSS (để quy tắc cho điện thoại không bị `style` viết thẳng đè).
- `style.css`: màn hình dưới 576 px, khung dùng `position: fixed`, ngay dưới thanh trên cùng (`top: var(--nav-h)`), cách hai mép 8 px; danh sách giới hạn chiều cao theo màn hình (`100dvh`) để vẫn cuộn được. Máy tính giữ như cũ.

## Kiểm thử

Máy làm việc không có Node nên không chạy `npm run dev`. Dựng lại thanh trên cùng và khung thông báo với đúng các quy tắc CSS trên trong trình duyệt:

| Khung nhìn | Kết quả |
|---|---|
| 375 × 812 (điện thoại) | khung từ x = 8 đến x = 367, không tràn; danh sách cuộn được |
| 1280 × 800 (máy tính) | khung rộng 340 px, mép phải trùng mép phải chuông, như trước |

Cần kiểm lại trên điện thoại thật sau khi triển khai.
