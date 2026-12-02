# Đánh giá khả thi: nhập danh sách lớp đọc thẳng tệp `.xlsx` ([D3] mục 14)

Việc 14 tuần 9. Người thực hiện: Trần Đức Tùng. Người review: Trương Thanh Vui.

## 1. Câu hỏi cần trả lời

Chức năng nhập danh sách lớp ([D3] mục 14) đã làm ở tuần 8: Admin và Phòng Đào tạo nhập bằng tệp CSV UTF-8 hoặc dán từ Excel. Phần chưa làm là cho chọn thẳng tệp `.xlsx`.

Tài liệu này đánh giá phần chưa làm đó theo ba ý: có làm được không, rủi ro thế nào, và công sức bỏ ra có tương xứng với lợi ích không. Từ đó nhóm quyết định làm hay không làm trong đợt này.

## 2. Hiện trạng

| Nội dung | Hiện có |
|---|---|
| Cách nhập | Chọn tệp `.csv`, `.tsv`, `.txt`, hoặc dán thẳng các ô copy từ Excel vào ô nhập |
| Mã | `utils/classImport.js` (37 dòng), `components/ClassImportModal.js` (119 dòng); API `POST /api/admin/import-students` |
| Kiểm thử tự động | `tests/logic.test.mjs` (đọc và kiểm tra dữ liệu), `tests/server/test_import_students.py` (API, phân quyền) |
| Thử trên web thật | 11/11 ca đạt, có ca dán từ Excel (N8) và ca tệp CSV lưu từ Excel ([kiểm thử nhập lớp trên web thật](../kiem-thu/kiem-thu-nhap-lop-web-that.md)) |
| Người dùng | Chỉ Admin và Phòng Đào tạo; thường nhập vào đầu khóa, mỗi lần tối đa 500 dòng |

Người dùng có tệp `.xlsx` hiện phải thêm **một bước**: trong Excel chọn *Lưu thành CSV UTF-8*, hoặc chọn vùng dữ liệu rồi Ctrl+C, Ctrl+V vào ô nhập.

## 3. Các phương án

Bản dựng hiện tại của web (Vite): tệp JS chính **630 KB** (khoảng **177 KB** sau khi nén gzip).

### 3.1. Có làm được không, dung lượng và rủi ro bảo mật

| Phương án | Có làm được không | Dung lượng thêm | Rủi ro bảo mật |
|---|---|---|---|
| A. Gói `xlsx` (SheetJS) trên npm | Được | Bản rút gọn khoảng 251 KB (79 KB gzip), tức +40% | **Cao.** npm dừng ở bản 0.18.5, còn 2 lỗi bảo mật đã công bố, cả hai xảy ra **khi đọc tệp**: CVE-2023-30533 (prototype pollution) và CVE-2024-22363 (ReDoS). Đây đúng là việc chức năng này sẽ làm với tệp người dùng đưa vào |
| B. SheetJS bản mới, tải từ trang của SheetJS (ngoài npm) | Được | Tương tự A | Trung bình. Không cài từ npm nên `npm audit` và Dependabot không theo dõi; nhóm phải tự canh bản vá |
| C. Gói `exceljs` 4.4.0 | Được | Khoảng 948 KB (258 KB gzip), tức +150% | Trung bình. Nhiều thư viện phụ thuộc |
| D. Tự viết bộ đọc (giải nén bằng `DecompressionStream` có sẵn trong trình duyệt, đọc XML) | Được | Vài KB | Trung bình. Mã đọc tệp do nhóm tự viết, tự bảo trì |

### 3.2. Công sức: việc phải làm, độ khó, khả năng phát sinh lỗi

Phương án nào cũng phải làm **phần chung** sau, ngoài phần riêng ở bảng dưới:
- cho ô chọn tệp nhận `.xlsx`;
- chọn trang tính (sheet) và tìm hàng tiêu đề cột;
- đổi ô dạng số, ô ngày, ô công thức sang chữ đúng như đang hiện trên Excel;
- giới hạn kích thước tệp, bỏ hàng ẩn;
- thêm ca kiểm thử với tệp mẫu từ Excel, LibreOffice, Google Sheets;
- thử lại trên web thật và sửa hướng dẫn trong hộp thoại.

Mục 5 giải thích vì sao các việc này cần thiết.

| Phương án | Việc riêng phải làm | Độ khó | Khả năng phát sinh lỗi |
|---|---|---|---|
| A | Thêm gói từ npm, gọi hàm đọc tệp | Thấp | **Cao**: lỗi bảo mật đã biết nằm đúng ở bước đọc tệp, không có bản vá trên npm. Không nên dùng |
| B | Tải bản từ trang SheetJS, khai báo trong `package.json` bằng đường dẫn tệp; lập cách tự kiểm tra bản vá | Trung bình | Trung bình: lỗi đọc tệp phụ thuộc thư viện; dễ quên cập nhật vì không có cảnh báo tự động |
| C | Thêm `exceljs`; tách tải riêng (chỉ tải khi mở hộp thoại) để trang không chậm | Trung bình | Trung bình: nhiều phụ thuộc; tách tải sai thì trang chậm hoặc hộp thoại lỗi khi mạng yếu |
| D | Tự giải nén tệp zip; đọc bảng chuỗi dùng chung, XML của sheet, kiểu ô, định dạng ngày; chống tệp nén độc hại | **Cao** | **Cao**: định dạng `.xlsx` phức tạp, dễ sót trường hợp (ô gộp, chuỗi có định dạng, tệp do LibreOffice hoặc Google Sheets tạo) |

## 4. So sánh công sức và lợi ích

- **Lợi ích:** bớt một bước (lưu CSV hoặc copy-dán) cho 2 nhóm người dùng (Admin, Phòng Đào tạo), số lần nhập ít (chủ yếu đầu khóa). Dữ liệu nhập vào không khác so với cách hiện tại.
- **Độ khó khi thêm vào:** phương án dễ nhất (A) không dùng được vì lỗi bảo mật; các phương án còn lại có độ khó trung bình đến cao (mục 3.2). Phần khó nhất không phải gọi thư viện mà là phần chung: tìm hàng tiêu đề, chọn sheet, giữ đúng mã sinh viên dạng số, bỏ hàng ẩn (mục 5). Cách dán hoặc lưu CSV hiện nay để người dùng tự làm các bước này trên Excel.
- **Rủi ro:** hoặc thêm thư viện xử lý tệp từ bên ngoài, có lỗi đã biết hoặc không được theo dõi bản vá; hoặc tự viết mã đọc tệp mà nhóm phải bảo trì. Chức năng nhập lớp tạo tài khoản thật, nên đọc sai tệp (lấy nhầm hàng ẩn, sai mã sinh viên) là tạo sai tài khoản.
- **Tính nhất quán:** phần nhập đề trắc nghiệm ([D05](../thiet-ke/05-trac-nghiem-tach-dap-an-cham-diem-may-chu.md)) cũng chỉ nhận CSV hoặc dán từ Excel. Thêm `.xlsx` cho riêng một chỗ sẽ khiến hai chỗ nhập dữ liệu chạy khác nhau.

## 5. Các vấn đề kỹ thuật khi đọc thẳng `.xlsx`

Ngoài chuyện phải thêm thư viện, đọc thẳng tệp Excel còn phát sinh các vấn đề mà cách hiện tại (người dùng tự chọn vùng dữ liệu rồi dán, hoặc lưu CSV) đã tránh được:

| Vấn đề | Giải thích | Cách hiện tại |
|---|---|---|
| Danh sách lớp thật thường có dòng tiêu đề | Tệp của Phòng Đào tạo hay có vài dòng đầu như tên trường, "DANH SÁCH LỚP…", ô gộp, rồi mới tới hàng tiêu đề cột. Chương trình phải tự đoán hàng nào là tiêu đề | Người dùng chỉ chọn đúng vùng có dữ liệu rồi dán |
| Tệp có nhiều trang tính (sheet) | Phải hỏi người dùng chọn sheet, hoặc đoán sheet nào chứa danh sách | Người dùng mở đúng sheet rồi copy |
| Mã sinh viên lưu dạng số | Excel có thể bỏ số 0 ở đầu hoặc hiện dạng `2.4E+09`; tệp lưu giá trị gốc, cần xử lý riêng | Dán hoặc CSV lấy đúng chữ đang hiện trên ô |
| Ô có công thức, ô ngày | Tệp chỉ lưu giá trị tính sẵn. Tệp tạo bằng công cụ khác Excel có thể không có giá trị này; ngày lưu dạng số thứ tự | Dán hoặc CSV lấy kết quả đã hiện |
| Hàng ẩn, bộ lọc | Đọc tệp sẽ lấy cả hàng đang bị ẩn hoặc lọc, có thể tạo nhầm tài khoản | Copy vùng đang lọc chỉ lấy hàng đang hiện |
| Không chỉ có `.xlsx` | Người dùng có thể có `.xls` (Excel cũ), `.xlsm`, `.ods` (LibreOffice). Chỉ hỗ trợ `.xlsx` vẫn phải hướng dẫn cách khác cho các tệp này | Mọi chương trình bảng tính đều copy hoặc lưu CSV được |
| Tệp nén độc hại | `.xlsx` thực chất là tệp zip. Tệp được làm riêng có thể giải nén ra rất lớn, làm treo trình duyệt (zip bomb); phải giới hạn kích thước trước và sau giải nén | CSV là văn bản thường, đã giới hạn 500 dòng |
| Khối lượng kiểm thử | Phải chuẩn bị tệp mẫu từ Excel nhiều phiên bản, LibreOffice, Google Sheets và thử lại trên web thật | Đã thử đạt ([PR108]) |
| Ảnh hưởng tốc độ tải trang | [D3] mục 9 đang nhắm cải thiện LCP 2,9 s và Lighthouse 72/100. Thêm 250–950 KB thư viện đi ngược mục tiêu này nếu không tách tải riêng | Không thêm gì |

## 6. Kết luận

Trả lời các ý trong review của Trương Thanh Vui:

| Ý review | Kết quả đánh giá |
|---|---|
| Khả năng có thể cập nhật được | Làm được về kỹ thuật (4 phương án, mục 3.1). A không dùng được vì lỗi bảo mật; B, C làm được với độ khó trung bình; D độ khó cao |
| Mức rủi ro | A: cao (lỗi bảo mật đã biết khi đọc tệp, không có bản vá trên npm). B: trung bình (phải tự canh bản vá). C: trung bình (nhiều phụ thuộc, tăng dung lượng). D: cao (mã đọc tệp tự viết). Mọi phương án đều có nguy cơ đọc sai tệp, dẫn đến tạo sai tài khoản (mục 4, 5) |
| Tỉ lệ công sức so với công dụng | Công dụng: bớt một bước cho Admin và Phòng Đào tạo. Công sức: phần riêng của từng phương án cộng phần chung khó (mục 3.2, 5). **Công sức và rủi ro lớn hơn công dụng** |
| Không đáp ứng thì phải có văn bản minh chứng trên GitHub, không chỉ sửa tệp phân tích | Đánh giá trên cho thấy không đáp ứng, nên có tài liệu riêng này; [D3] mục 14 chỉ ghi quyết định và dẫn link tới đây |

**Quyết định: không làm trong đợt này.** Cách hiện tại (lưu CSV UTF-8 hoặc dán từ Excel) đã đáp ứng nhu cầu và đã thử đạt trên web thật ([PR108]). Đã ghi vào [D3](03-giu-bo-sua-them.md) mục 14.

Xem lại khi có một trong các điều kiện sau:
- người dùng thực tế (Phòng Đào tạo) phản ánh bước lưu CSV gây khó;
- SheetJS có bản vá trên npm, hoặc nhóm chọn được thư viện không có lỗi bảo mật đã biết;
- nhóm cần đọc `.xlsx` ở nhiều chỗ (nhập lớp, nhập đề), khi đó làm chung một lần.

Nếu làm, nên chọn **B hoặc C**, chỉ tải thư viện khi mở hộp thoại nhập. Kèm theo đó: làm đủ phần chung ở mục 3.2, thêm ca kiểm thử với tệp mẫu, và giới hạn kích thước tệp trước khi đọc.

[D3]: 03-giu-bo-sua-them.md
[PR108]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/108
