# Kiểm thử nhập danh sách lớp trên web thật ([D3] mục 14)

- Việc: việc 3 kế hoạch tuần 9 (thử việc 7 tuần 8 trên web thật).
- Người được phân công: Trần Đức Tùng. Người review theo kế hoạch: Trương Thanh Vui.
- Website: https://sutdytask.io.vn, bản đóng gói giao diện `assets/index-l3oCIQjG.js`.
- Căn cứ: [PR87] (nhập danh sách lớp từ CSV/Excel, chỉ Admin và Phòng Đào tạo).

## 1. Bản đang chạy có chức năng

Web chạy bản đóng gói Vite (sau [PR104]), không còn tải từng tệp `components/*.js`. Tệp `assets/index-l3oCIQjG.js` có hộp thoại "Nhập danh sách lớp" và gọi `POST /api/admin/import-students` của [PR87].

## 2. Kết quả

| Ca | Vai | Nội dung | Mong đợi | Kết quả |
|---|---|---|---|---|
| N1 | Admin, Phòng Đào tạo | Nút "Nhập danh sách lớp" | Hai vai đều thấy nút | **Đạt** |
| N2 | Admin | Tải mẫu CSV | Mở bằng Excel không lỗi dấu | **Đạt** |
| N3 | Admin | Tệp có dòng lỗi | Báo lỗi theo dòng, chưa gửi lên máy chủ | **Đạt** |
| N4 | Admin | Nhập tệp hợp lệ 4 dòng | Tạo 3, bỏ qua 1, lỗi 0 | **Đạt** |
| N5 | Admin | Tải mật khẩu ban đầu | Tệp có 3 dòng, đúng tên đăng nhập | **Đạt** |
| N6 | Admin | Tài khoản đã có (`sv2602003`) | Bỏ qua, không ghi đè họ tên và lớp | **Đạt** |
| N7 | Sinh viên mới | Đăng nhập `sv990000001` | Đăng nhập được, vai Sinh viên | **Đạt** |
| N8 | Admin | Dán từ Excel | Nhận đúng 4 cột, tạo 1 | **Đạt** |
| N9 | Phòng Đào tạo | Nhập 1 sinh viên | Tạo 1 | **Đạt** |
| N10 | Giáo viên | Trang Hồ sơ | Chỉ xem, không có nút nhập | **Đạt** |
| N11 | Giáo viên | Gọi thẳng `POST /api/admin/import-students` | Máy chủ trả 403, không tạo tài khoản | **Đạt** |

## 3. Chuẩn bị

| Vai | Tài khoản |
|---|---|
| Admin | Tài khoản Admin của nhóm |
| Phòng Đào tạo | Tài khoản Phòng Đào tạo của nhóm |
| Giáo viên | TS. Phạm Phương Ngân (mã GVLLCT001) |

Tệp `thu-nhap-lop-hop-le.csv` (CSV UTF-8):

```
mssv,ho_ten,lop,khoa
990000001,Thử Nhập Một,ZZTEST-01,2024-2028
990000002,Thử Nhập Hai,ZZTEST-01,2024-2028
990000003,Thử Nhập Ba,ZZTEST-01,
2602003,Tên Khác Để Thử Trùng,ZZTEST-01,2024-2028
```

Tệp `thu-nhap-lop-loi.csv`:

```
mssv,ho_ten,lop,khoa
12AB,Sai Mã,ZZTEST-01,2024-2028
990000004,,ZZTEST-01,2024-2028
990000005,Sai Lớp,zz test,2024-2028
990000006,Sai Khóa,ZZTEST-01,2024
990000001,Lặp Mã,ZZTEST-01,2024-2028
990000001,Lặp Mã,ZZTEST-01,2024-2028
```

Dữ liệu dán từ Excel (N8): dòng tiêu đề và dòng `990000007, Thử Dán Excel, ZZTEST-01, 2024-2028`.

## 4. Chi tiết

- N3: xem trước báo 1 sinh viên hợp lệ và 5 lỗi (dòng 2 mã SV, dòng 3 họ tên, dòng 4 mã lớp, dòng 5 khóa, dòng 7 mã lặp). Dòng 6 là lần đầu xuất hiện của `990000001` nên hợp lệ. Chỉ xem, bấm Hủy.
- N6: sau khi nhập, `sv2602003` vẫn là Dương Ngọc Ngân, lớp CNTT26-02, khóa 2026-2030.
- N11: lệnh chạy trong Console của trình duyệt khi đăng nhập giáo viên:
  ```js
  fetch('/api/admin/import-students',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({rows:[{mssv:'990000099',name:'Thu Chan',classId:'ZZTEST-01'}]})}).then(r=>r.status)
  ```
  Kết quả `403`; tìm `sv99000000` sau đó (ảnh 10) không có `sv990000099`.
- Lần đầu, N1–N7 làm nhầm bằng tài khoản Phòng Đào tạo; đã xóa các tài khoản tạo ra lúc đó và làm lại bằng Admin. Vì vậy số sinh viên trong các ảnh có lúc tăng, lúc giảm.

## 5. Minh chứng

Ảnh có tệp mật khẩu đã che cột `mat_khau`.

| Ảnh | Nội dung |
|---|---|
| [00](anh/kiem-thu-nhap-lop-web-that/00-admin-co-nut-nhap.jpg) | Admin, có nút nhập |
| [01](anh/kiem-thu-nhap-lop-web-that/01-pdt-co-nut-nhap.jpg) | Phòng Đào tạo, có nút nhập |
| [02](anh/kiem-thu-nhap-lop-web-that/02-mau-csv-mo-bang-excel.jpg) | Mẫu CSV mở bằng Excel |
| [03](anh/kiem-thu-nhap-lop-web-that/03-tep-loi-5-loi.jpg) | Tệp lỗi: 1 hợp lệ, 5 lỗi |
| [04](anh/kiem-thu-nhap-lop-web-that/04-tep-hop-le-xem-truoc.jpg) | Tệp hợp lệ, xem trước |
| [05](anh/kiem-thu-nhap-lop-web-that/05-admin-tao-3-bo-qua-1.jpg) | Tạo 3, bỏ qua 1 |
| [06](anh/kiem-thu-nhap-lop-web-that/06-sv990000001-dang-nhap.jpg) | Sinh viên mới đăng nhập |
| [07](anh/kiem-thu-nhap-lop-web-that/07-dan-excel-xem-truoc.jpg) | Dán từ Excel, xem trước |
| [08](anh/kiem-thu-nhap-lop-web-that/08-dan-excel-tao-1.jpg) | Dán từ Excel, tạo 1 |
| [09](anh/kiem-thu-nhap-lop-web-that/09-pdt-tao-990000008.jpg) | Phòng Đào tạo tạo 1 |
| [10](anh/kiem-thu-nhap-lop-web-that/10-tim-5-tai-khoan-thu.jpg) | 5 tài khoản thử |
| [11](anh/kiem-thu-nhap-lop-web-that/11-sv2602003-khong-ghi-de.jpg) | `sv2602003` không bị ghi đè |
| [12](anh/kiem-thu-nhap-lop-web-that/12-gv-khong-co-nut.jpg) | Giáo viên không có nút nhập |
| [13](anh/kiem-thu-nhap-lop-web-that/13-gv-api-403.jpg) | Máy chủ trả 403 |
| [14](anh/kiem-thu-nhap-lop-web-that/14-sau-don-tim-trong.jpg) | Sau khi dọn: tìm `sv99000000` không thấy, còn 983 sinh viên |
| [15](anh/kiem-thu-nhap-lop-web-that/15-admin-xoa-tai-khoan-thu.jpg) | Admin xóa tài khoản thử trong trang Quản trị |

Tệp dữ liệu thử (không có mật khẩu):

| Tệp | Nội dung |
|---|---|
| [thu-nhap-lop-hop-le.csv](anh/kiem-thu-nhap-lop-web-that/thu-nhap-lop-hop-le.csv) | Tệp hợp lệ dùng ở N4, N6 |
| [thu-nhap-lop-loi.csv](anh/kiem-thu-nhap-lop-web-that/thu-nhap-lop-loi.csv) | Tệp có dòng lỗi dùng ở N3 |
| [mau-danh-sach-lop-tu-web.csv](anh/kiem-thu-nhap-lop-web-that/mau-danh-sach-lop-tu-web.csv) | Mẫu CSV tải từ web ở N2 |
| [n8-du-lieu-dan-tu-excel.xlsx](anh/kiem-thu-nhap-lop-web-that/n8-du-lieu-dan-tu-excel.xlsx) | Bảng Excel dùng để copy ở N8 |

## 6. Dữ liệu còn lại và giới hạn

- Đã xóa 5 tài khoản thử (`sv990000001`, `002`, `003`, `007`, `008`); tìm `sv99000000` không còn kết quả, số sinh viên về 983. Đã xóa các tệp mật khẩu ban đầu trên máy thử.
- Thẻ sinh viên nhập không có khóa (`sv990000003`) không hiện tên lớp, vì giao diện chỉ hiện dòng "Khóa … · lớp …" khi có khóa; lớp vẫn được lưu. Không sửa trong việc này.
- Chưa thử nhập 500 dòng và tệp quá 2 MB.
- Chưa thử đọc thẳng tệp `.xlsx` (việc 14).

[PR87]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/87
[PR104]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/104
