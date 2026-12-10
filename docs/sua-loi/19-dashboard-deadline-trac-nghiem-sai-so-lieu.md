# 19. Dashboard, Deadline, Trắc nghiệm: số liệu sai và việc gần nhất khó thấy

Phát hiện khi mô phỏng nhiệm vụ thử nghiệm ngày 10/12/2026 (việc 8 tuần 10), trên `master` 6c28080.

| # | Hiện tượng | Nguyên nhân | Cách sửa |
|---|---|---|---|
| 1 | Dashboard ghi "4 bài tập cần làm" khi còn 8 bài; khung "Bài tập cần làm" chỉ hiện 4 bài quá hạn lâu nhất, che mất bài còn hạn | `pages/Dashboard.js` cắt danh sách rồi mới đếm, và xếp hạn cũ nhất trước | Đếm toàn bộ, ghi thêm số bài quá hạn; khung hiện bài còn hạn trước. Deadline sửa cùng cách (trước đây tối đa 5) |
| 2 | Sinh viên thấy nút "Thêm deadline" ở Dashboard nhưng trang Deadline không cho thêm | Nút không xét quyền của sinh viên | Đổi thành "Xem deadline". Quyền không đổi |
| 3 | Trang Deadline xếp việc đã xong lên đầu; việc gần nhất ở dòng 11/15 | Mặc định xếp theo ngày tăng dần | Thêm kiểu xếp "Cần làm" làm mặc định; kiểu "Ngày" cũ vẫn chọn được |
| 4 | Trang Trắc nghiệm của sinh viên ghi "5 đề đang mở, Chưa làm: 1" và nhãn "Đang mở" dù cả 5 đề đã hết hạn | `pages/Quiz.js` chỉ xét trạng thái, không xét hạn | Chỉ đếm đề chưa hết hạn; đề hết hạn ghi nhãn "Hết hạn". Đề thi trực tuyến tính theo giờ thi ở Lịch thi, giống máy chủ. Giáo viên vẫn thấy trạng thái thật để đóng đề |

Thứ tự "Cần làm" (`compareTodo` trong `utils/helpers.js`): chưa xong và còn hạn (gần nhất trước), rồi quá hạn (mới nhất trước), rồi đã xong.

## Kiểm thử

Thêm 3 ca vào `tests/logic.test.mjs`. Máy làm việc không có Node nên chưa chạy `npm run test:logic`, `npm run lint`, `vite build`; CI sẽ chạy.

Thay vào đó, nạp các tệp đã sửa vào Edge chạy ẩn với dữ liệu giả lập:

- Dashboard: "7 deadline sắp tới, 9 bài tập cần làm (8 quá hạn)"; bài còn hạn đứng đầu khung; nút "Xem deadline" mở trang Deadline.
- Deadline: việc còn hạn, quá hạn, đã xong theo đúng thứ tự; chọn "Ngày" thì về thứ tự cũ.
- Trắc nghiệm: sinh viên thấy "1 đề đang mở, Chưa làm: 1" với 1 đề còn hạn và 2 đề hết hạn; giáo viên không đổi.
- Đề thi trực tuyến: quá hạn của đề nhưng chưa tới giờ thi vẫn ghi "Đang mở"; đã qua giờ thi thì ghi "Hết hạn" và không được đếm.
- `tests/logic.test.mjs` chạy bằng `node:test` thay thế: 240 ca đạt; 3 ca cũ không chạy được ngoài Node (cần `Buffer` và `localStorage` giả).

Cần kiểm lại trên web thật sau khi triển khai.
