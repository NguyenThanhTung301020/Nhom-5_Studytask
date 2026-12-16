# 19. Dashboard, Deadline, Trắc nghiệm, Môn học: số liệu sai và việc gần nhất khó thấy

Phát hiện khi mô phỏng nhiệm vụ thử nghiệm ngày 10/12/2026 (việc 8 tuần 10), trên `master` 6c28080.

| # | Hiện tượng | Nguyên nhân | Cách sửa |
|---|---|---|---|
| 1 | Dashboard ghi "4 bài tập cần làm" khi còn 8 bài; khung "Bài tập cần làm" chỉ hiện 4 bài quá hạn lâu nhất, che mất bài còn hạn | `pages/Dashboard.js` cắt danh sách rồi mới đếm, và xếp hạn cũ nhất trước | Đếm toàn bộ, ghi thêm số bài quá hạn; khung hiện bài còn hạn trước. Deadline sửa cùng cách (trước đây tối đa 5) |
| 2 | Sinh viên thấy nút "Thêm deadline" ở Dashboard nhưng trang Deadline không cho thêm | Nút không xét quyền của sinh viên | Đổi thành "Xem deadline". Quyền không đổi |
| 3 | Trang Deadline xếp việc đã xong lên đầu; việc gần nhất ở dòng 11/15 | Mặc định xếp theo ngày tăng dần | Thêm kiểu xếp "Cần làm" làm mặc định; kiểu "Ngày" cũ vẫn chọn được |
| 4 | Trang Trắc nghiệm của sinh viên ghi "5 đề đang mở, Chưa làm: 1" và nhãn "Đang mở" dù cả 5 đề đã hết hạn | `pages/Quiz.js` chỉ xét trạng thái, không xét hạn | Chỉ đếm đề chưa hết hạn; đề hết hạn ghi nhãn "Hết hạn". Đề thi trực tuyến tính theo giờ thi ở Lịch thi, giống máy chủ. Giáo viên vẫn thấy trạng thái thật để đóng đề |
| 5 | Danh sách đề trong trang Môn học cũng ghi "Đang mở" cho đề đã hết hạn; đề thi trực tuyến ghi "0 câu" và có nút "Làm bài" mở ra đề trống | `pages/Subjects.js` có mã hiển thị riêng: chỉ xét trạng thái, không nhận biết đề thi trực tuyến | Dùng chung `isExamQuiz`, `quizOver` (`utils/exams.js`) với trang Trắc nghiệm. Đề thi trực tuyến ghi đúng số câu, nút dẫn sang Lịch thi, hết giờ thi thì ẩn nút |

Thứ tự "Cần làm" (`compareTodo` trong `utils/helpers.js`): chưa xong và còn hạn (gần nhất trước), rồi quá hạn (mới nhất trước), rồi đã xong.

## Kiểm thử

Thêm 6 ca vào `tests/logic.test.mjs`. Máy làm việc không có Node nên chưa chạy `npm run test:logic`, `npm run lint`, `vite build`; CI sẽ chạy.

Thay vào đó, nạp các tệp đã sửa vào Edge chạy ẩn với dữ liệu giả lập:

- Dashboard: "7 deadline sắp tới, 9 bài tập cần làm (8 quá hạn)"; bài còn hạn đứng đầu khung; nút "Xem deadline" mở trang Deadline.
- Deadline: việc còn hạn, quá hạn, đã xong theo đúng thứ tự; chọn "Ngày" thì về thứ tự cũ.
- Trắc nghiệm: sinh viên thấy "1 đề đang mở, Chưa làm: 1" với 1 đề còn hạn và 2 đề hết hạn; giáo viên không đổi.
- Đề thi trực tuyến: quá hạn của đề nhưng chưa tới giờ thi vẫn ghi "Đang mở"; đã qua giờ thi thì ghi "Hết hạn" và không được đếm.
- Môn học: nhãn và nút của năm đề thử (hai đề thường, ba đề thi trực tuyến) khớp với trang Trắc nghiệm; giáo viên vẫn thấy trạng thái thật, có thêm nhãn "Bài thi trực tuyến".
- `tests/logic.test.mjs` chạy bằng `node:test` thay thế: 243 ca đạt; 3 ca cũ không chạy được ngoài Node (cần `Buffer` và `localStorage` giả).

## Thử lại trên web thật (tuần 11)

Ngày 16/12/2026, Trần Đức Tùng thử trên https://sutdytask.io.vn bằng tài khoản sinh viên thử.

| # | Trang | Kết quả thấy được | Đánh giá |
|---|---|---|---|
| 1 | Dashboard, câu tóm tắt | "5 deadline sắp tới, 5 bài tập cần làm (4 quá hạn)", khớp trang Deadline (15 tổng, 10 xong) và khối tiến độ (18/23 bài) ([ảnh](../kiem-thu/anh/viec9-web-that-tuan-11/02-dashboard.png)) | Đạt |
| 2 | Dashboard, khung "Bài tập cần làm" và nút "Xem deadline" | Bài còn hạn (3 ngày) đứng đầu, sau đó là các bài quá hạn 60, 61, 87 ngày; nút "Xem deadline" mở đúng trang Deadline ([ảnh](../kiem-thu/anh/viec9-web-that-tuan-11/06-dashboard-bai-tap.png)) | Đạt |
| 3 | Deadline | Mặc định "Cần làm": 5 việc còn hạn đứng đầu, gần nhất trước, rồi tới việc đã xong ([ảnh](../kiem-thu/anh/viec9-web-that-tuan-11/03-deadline.png)) | Đạt |
| 4 | Trắc nghiệm | "1 đề đang mở, Chưa làm: 1"; 5 đề quá hạn ghi "Hết hạn" ([ảnh](../kiem-thu/anh/viec9-web-that-tuan-11/04-trac-nghiem.png)) | Đạt |
| 5 | Môn học | Nhãn hai đề của môn Triết học Mác - Lênin giống trang Trắc nghiệm ([ảnh](../kiem-thu/anh/viec9-web-that-tuan-11/05-mon-hoc.png)) | Đạt |

Chưa thử được trên web thật: deadline quá hạn và đề thi trực tuyến, vì tài khoản thử không có dữ liệu này; hai trường hợp đã thử với dữ liệu giả lập ở mục Kiểm thử.
