# Báo cáo tuần 13

**Đề tài:** Xây dựng website quản lý deadline học tập cho sinh viên (sản phẩm: StudyTask)  
**GVHD:** TS. Huỳnh Xuân Phụng  
**Nhóm:**  
- Nguyễn Thanh Tùng (24TX810027)  
- Trần Đức Tùng (24TX810026)  
- Trương Thanh Vui (24TX810021)  

**Thời gian:** 27/12/2026 – 02/01/2027

**Repo GitHub (public):** https://github.com/NguyenThanhTung301020/Nhom-5_Studytask  

---

## Phần 1. Tóm tắt

Tuần 13 là tuần cuối của giai đoạn phát triển. Nhóm sửa các lỗi còn mở, đưa phép đo độ phủ vào CI, thử trên điện thoại thật, chốt số liệu bộ nhớ máy chủ và **kết thúc việc phát triển, chỉnh sửa mã nguồn** (Phần 6).

- **Nguyễn Thanh Tùng:** thử biên bản 33, 34 trên điện thoại Android thật, 16 bước đều đạt, 20 ảnh ([PR201]); tổng hợp nhật ký AI tuần 13 ([PR208]); kiểm tra, phê duyệt và gộp [PR202], [PR203].
- **Trần Đức Tùng:** xuất CSV tài khoản có đủ MSSV, Excel giữ số 0 đầu của số điện thoại ([PR204]); sửa bốn lỗi giao diện ở chuông, ô chọn môn, Quy chế điểm, Hồ sơ ([PR205]); tìm nguyên nhân hai lỗi số liệu GEN101 và số môn của Quản trị viên, sửa cách đếm ở Bảng điểm ([PR206]); kiểm tra, phê duyệt và gộp [PR207].
- **Trương Thanh Vui:** phép đo độ phủ chạy lại được bằng một lệnh, đưa độ phủ và `test_webpush.py` vào CI ([PR202]); kết luận theo dõi RSS của API ([PR207]); cài bản cuối lên máy chủ; kiểm tra, phê duyệt và gộp [PR201], [PR204], [PR205], [PR206], [PR208].

**Ngoài kế hoạch** (không tính vào khối lượng theo kế hoạch):
- Trương Thanh Vui: trang không ghi đè dữ liệu khi vừa tải, giáo viên được phân công thấy ngay nút "Đăng tin" ([PR203]); tăng độ phủ kiểm thử tự động của API và giao diện ([PR207]).

---

## Phần 2. Tự đánh giá của các thành viên

### 2.1. Nguyễn Thanh Tùng

**Việc làm được:**
- Việc 5: thử lại các bước của biên bản 33 (lọc tài khoản theo lớp, xuất danh sách lớp) và biên bản 34 (tìm kiếm, xếp lịch học, lịch thi) trên Samsung Galaxy A55, Android 17, Chrome 159, tài khoản Quản trị viên, chỉ xem, lọc và xuất CSV. Cả 16 bước đạt, có 20 ảnh; bốn tệp CSV tải từ điện thoại mở bằng Excel đúng tiếng Việt, đủ dòng. Biên bản 33, 34 và `docs/kiem-thu/kiem-thu-web-that-viec4-tuan-12.md` cập nhật ([PR201], Trương Thanh Vui kiểm tra, phê duyệt và gộp). Hạn chế: hai bước 33-5 và 34-3 không có ảnh riêng; ở giao diện tối, chữ trên thẻ lịch học, lịch thi khó đọc và bảng tài khoản vẫn nền trắng, nhóm ghi nhận, không sửa.
- Việc 7: tổng hợp nhật ký AI tuần 13 từ phần của từng thành viên ([PR208], Trương Thanh Vui kiểm tra, phê duyệt và gộp).

### 2.2. Trần Đức Tùng

**Việc làm được:**
- Việc 1: `GET /api/directory` lấy MSSV từ tài khoản khi hồ sơ chưa có, nên CSV xuất từ Hồ sơ sinh viên và Quản lý lớp học đủ cột MSSV (L46); cột số điện thoại ở cả ba chỗ xuất CSV được ghi dạng văn bản nên Excel giữ số 0 đầu (L47). Thêm 5 ca kiểm thử: `tests/server/test_directory.py` 16/16, `test:logic` 327/327 đạt; trên mã cũ hỏng đúng ca L46. [Biên bản 46], có ảnh tệp CSV mở bằng Excel ([PR204], Trương Thanh Vui kiểm tra, phê duyệt và gộp).
- Việc 2: sửa bốn lỗi giao diện, `test:logic` 330/330 đạt, [biên bản 47] có 10 ảnh ([PR205], Trương Thanh Vui kiểm tra, phê duyệt và gộp):
  - L36: chuông tự hiện deadline mới, trang đọc lại deadline và lịch thi mỗi 60 giây và khi quay lại tab, không gửi ngược dữ liệu lên máy chủ;
  - L38: môn trùng tên và mã có thêm học kỳ, trùng cả học kỳ thì thêm mã nội bộ;
  - L40: Quy chế điểm ở 1440 px hiện đủ chữ, nút một dòng; khổ hẹp nút tròn không còn che ô;
  - L48: Hồ sơ đếm đúng số môn và tín chỉ đang học.
- Việc 3: tìm được nguyên nhân của cả hai lỗi, [biên bản 48] ([PR206], Trương Thanh Vui kiểm tra, phê duyệt và gộp):
  - L37 (GEN101 ghi 276 và 245 sinh viên): lỗi ở cách đếm của giao diện. Bảng điểm tính cả 31 sinh viên chưa được gán môn nào (276 − 245 = 31). Đã sửa để hai tab dùng chung một cách lấy danh sách, thêm 2 ca kiểm thử, `test:logic` 329/329 đạt;
  - L39 (số môn 180 rồi 160): không phải lỗi đếm, 160 = 228 học phần − 68 học phần chưa đến kỳ. Danh sách học phần trên máy chủ bị ghi đè giữa hai lần mở, cùng nguyên nhân với lỗi đã sửa ở [PR203].
- Hạn chế: việc 2 thử các khổ màn hình bằng chế độ giả lập của trình duyệt; kết quả thử tay của ba việc là trên máy cá nhân với dữ liệu giả, chưa thử tay lại trên web thật sau khi cài. Không xác định được 20 học phần dư lúc thấy số 180, vì dữ liệu không lưu lịch sử.

### 2.3. Trương Thanh Vui

**Việc làm được:**
- Việc 4 (nhận lại từ Trần Đức Tùng): một lệnh `python tests/server/do_phu.py` đo độ phủ API, tính cả tiến trình con; CI có thêm job `do-phu` với mức sàn và bước `test_webpush.py`, đều đạt. [Biên bản 43] ghi nguyên nhân số cũ không chạy lại được. Số API 90,95% ở báo cáo tuần 12 không dùng nữa; đo lại trên mã lúc đó là 90,59% ([PR202], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Việc 6: 2.159 lần đo RSS của API trong 15 ngày: trung vị 51 MB, cao nhất 79 MB, 4 lần vượt 60 MB (0,19%), lần đo kế tiếp đều đã về dưới 60 MB; không tăng dần, không thấy dấu hiệu rò rỉ bộ nhớ. Kết luận điều kiện 3 mốc T+30: **đạt một phần** ([báo cáo 01] mục 8.4p; [PR207], Trần Đức Tùng kiểm tra, phê duyệt và gộp).
- Cập nhật GitHub vào server: bản `235850b`, gồm mọi thay đổi mã ứng dụng của tuần 13.
- Ngoài kế hoạch: đọc dữ liệu lỗi thì trang dừng và hiện nút "Thử lại", không ghi giá trị mặc định đè lên dữ liệu cá nhân; trang không gửi lại các danh sách dùng chung vừa đọc; giáo viên được phân công thấy ngay nút "Đăng tin". 13 ca Playwright mới, trên mã cũ hỏng 12 ca; [biên bản 45] ([PR203], Nguyễn Thanh Tùng kiểm tra, phê duyệt và gộp).
- Ngoài kế hoạch: thêm kiểm thử API và Playwright cho 5 vai trò. Độ phủ API 90,59% → 94,43%; toàn bộ giao diện (93 tệp) lần đầu đo được, 94,11%. Mức sàn trong CI: API 92%, giao diện 90%, logic 75%; [biên bản 44] ([PR207], Trần Đức Tùng kiểm tra, phê duyệt và gộp). Hạn chế: độ phủ cho biết dòng mã đã chạy qua, không chứng minh kết quả đúng; 14 ca mở trang chỉ kiểm tra trang không báo lỗi JavaScript.

---

## Phần 3. Phản hồi nhận xét của giảng viên

| Ý kiến của thầy | Thực tế tuần 13 | Minh chứng |
|---|---|---|
| (1) Đồng ý cho nhóm chạy kế hoạch tuần 13; xong mỗi việc ghi tình trạng mới của các lỗi trên (L36–L40, L46–L48) kèm PR | **Đã tiếp thu:** cả 8 lỗi đã sửa, PR đã gộp và đã cài lên máy chủ; tình trạng từng lỗi ở bảng dưới. Chưa thử tay lại trên web thật sau khi cài | [PR203], [PR204], [PR205], [PR206]; biên bản 45–48 |
| (2) Cập nhật báo cáo tổng kết và trang Quản lý Đề tài bằng minh chứng mới theo quy ước của tuần này | **Đã hoàn thành phần minh chứng trên GitHub:** biên bản 43–48, kết quả thử điện thoại, kết luận RSS. **Chưa đưa lên trang Quản lý Đề tài:** các mục nộp báo cáo, minh chứng trên trang đã đóng nên nhóm chưa cập nhật được; nhóm xin thầy mở lại (Phần 6, mục Xin ý kiến giảng viên) | [PR201] đến [PR207]; [báo cáo 01] mục 8.4p |

**Tình trạng mới của 8 lỗi trong kế hoạch tuần 13**

| Lỗi | Nội dung | Tình trạng mới | PR | Biên bản |
|---|---|---|---|---|
| L36 | Chuông không tự hiện deadline mới | Đã sửa, đã cài | [PR205] | [biên bản 47] |
| L37 | GEN101 ghi 276 và 245 sinh viên ở hai tab | Đã sửa, đã cài | [PR206] | [biên bản 48] |
| L38 | Ô chọn môn có dòng trùng tên và mã | Đã sửa, đã cài | [PR205] | [biên bản 47] |
| L39 | Số môn của Quản trị viên đổi từ 180 thành 160 | Đã có nguyên nhân (không phải lỗi đếm), đã sửa, đã cài | [PR203]; nguyên nhân ghi ở [PR206] | [biên bản 45], [biên bản 48] |
| L40 | Quy chế điểm bị cắt chữ, nút xuống hai dòng ở 1440 px | Đã sửa, đã cài | [PR205] | [biên bản 47] |
| L46 | Cột MSSV trống khi xuất CSV | Đã sửa, đã cài | [PR204] | [biên bản 46] |
| L47 | Excel bỏ số 0 đầu của số điện thoại | Đã sửa, đã cài | [PR204] | [biên bản 46] |
| L48 | Hồ sơ đếm sai môn đang học | Đã sửa, đã cài | [PR205] | [biên bản 47] |

Về theo dõi RSS (thầy nhắc mốc đủ 2 tuần 29/12, đủ 3 tuần 05/01): nhóm chốt số liệu ngày 30/12, đủ 2 tuần (15 ngày, 2.159 lần đo), không theo dõi đến mốc 3 tuần; kết luận điều kiện 3 đạt một phần ([báo cáo 01] mục 8.4p). Bảng phân việc ở Phần 4 vẫn có cột số giờ từng người; kế hoạch tuần 13 không lập số giờ dự kiến nên không ghi bù.

---

## Phần 4. Tình trạng các việc trong kế hoạch tuần 13

Cột "Thời gian push" ghi thời điểm commit cuối cùng của PR (không tính commit gộp vào `master`), theo lịch sử commit. Cột "Số giờ thực hiện" của Trần Đức Tùng và Trương Thanh Vui là số ước lượng từ dấu thời gian trong nhật ký phiên làm việc, đã trừ các khoảng nghỉ trên 10 phút, không gồm việc làm ngoài phiên. Cách tính này khác tuần 12 (tính từ giờ bắt đầu đến giờ kết thúc) nên không so trực tiếp số giờ hai tuần.

| # | Việc | Người phụ trách | Tình trạng | Minh chứng | Thời gian push | Số giờ thực hiện |
|---|---|---|---|---|---|---|
| 1 | Sửa cách xuất CSV tài khoản (L46, L47) | Trần Đức Tùng | **Đạt:** CSV đủ MSSV, Excel giữ số 0 đầu; 5 ca kiểm thử mới, CI đạt; Trương Thanh Vui phê duyệt và gộp | [PR204]; [biên bản 46] | 29/12 18:57 | 1 giờ 10 phút (29/12 17:43-18:57) |
| 2 | Sửa các lỗi giao diện (L36, L38, L40, L48) | Trần Đức Tùng | **Đạt:** đã sửa cả bốn lỗi, có ca kiểm thử cho phần logic (L36, L38, L48), L40 là lỗi bố cục nên thử tay; CI đạt; Trương Thanh Vui phê duyệt và gộp | [PR205]; [biên bản 47] | 29/12 21:06 | 1 giờ 29 phút (29/12 19:01-21:06) |
| 3 | Tìm nguyên nhân hai lỗi số liệu (L37, L39) | Trần Đức Tùng | **Đạt:** có nguyên nhân của cả hai lỗi; L37 sửa trong mã, 2 ca kiểm thử, CI đạt; L39 đã hết nguyên nhân nhờ [PR203]; Trương Thanh Vui phê duyệt và gộp | [PR206]; [biên bản 48] | 30/12 08:22 | 1 giờ 50 phút (29/12 21:08-22:00 + 30/12 07:25-08:23) |
| 4 | Thêm bước đo độ phủ và `test_webpush.py` vào CI | Trương Thanh Vui (nhận lại từ Trần Đức Tùng) | **Đạt:** job `do-phu` và bước `test_webpush.py` chạy trong CI, đạt; Nguyễn Thanh Tùng phê duyệt và gộp | [PR202]; [biên bản 43] | 29/12 10:29 | 39 phút (29/12 09:50-10:29) |
| 5 | Thử lại biên bản 33, 34 trên điện thoại Android thật | Nguyễn Thanh Tùng | **Đạt:** 16 bước đạt, 20 ảnh, biên bản cập nhật; Trương Thanh Vui phê duyệt và gộp | [PR201]; [thử điện thoại] | 29/12 09:33 | 1 giờ 3 phút (29/12 08:30–09:33) |
| 6 | Theo dõi RSS của API, kết luận điều kiện 3 mốc T+30 | Trương Thanh Vui | **Đạt một phần:** đã có số liệu và kết luận. Kế hoạch ghi theo dõi đến 31/12, nhóm chốt số liệu ngày 30/12. **Ghi nhận hạn chế:** điều kiện 3 đạt một phần vì còn 4 lần vượt 60 MB thoáng qua; Trần Đức Tùng phê duyệt và gộp | [PR207]; [báo cáo 01] mục 8.4p | 30/12 09:46 | 6 phút (30/12 09:25-09:31) |
| 7 | Nhật ký AI và báo cáo tuần 13 | Cả nhóm | **Đạt:** nhật ký AI đã tổng hợp phần của ba thành viên, Trương Thanh Vui phê duyệt và gộp; báo cáo tuần 13 là tài liệu này | [PR208] | 31/12 11:45 (PR208); báo cáo chưa push | AI-log: 1 giờ 30 phút (30/12 18:00–19:30) và báo cáo tuần: 2 giờ (31/12 07:00-09:00) |

**Ngoài kế hoạch** (Trương Thanh Vui):

| Việc | Tình trạng | Minh chứng | Thời gian push | Số giờ thực hiện |
|---|---|---|---|---|
| Không ghi đè dữ liệu khi vừa tải trang; nút "Đăng tin" hiện ngay | **Đạt:** CI của PR đạt; Nguyễn Thanh Tùng phê duyệt và gộp | [PR203]; [biên bản 45] | 29/12 11:55 | 11 phút (29/12 11:45-11:55) |
| Tăng độ phủ kiểm thử tự động API và giao diện | **Đạt:** API 94,43%, giao diện 94,11%, CI đạt; Trần Đức Tùng phê duyệt và gộp | [PR207]; [biên bản 44] | 30/12 09:46 | 1 giờ 33 phút (gồm 35 phút đẩy nhánh, xử lý CI của [PR207]) (30/12 09:31-10:05) |

---

## Phần 5. Tổng hợp các hạn chế khi kết thúc phát triển

**A. Các hạn chế nhóm đã nhận xử lý trong tuần 13** (bảng A, Phần 5 báo cáo tuần 12)

| # | Hạn chế | Kết quả tuần 13 |
|---|---|---|
| A1 | CI chưa đo độ phủ, chưa chạy `test_webpush.py` | **Đã xử lý** ([PR202], [PR207]) |
| A2 | Hai lỗi xuất CSV (L46, L47) | **Đã sửa, đã cài** ([PR204]) |
| A3 | Bốn lỗi giao diện (L36, L38, L40, L48) | **Đã sửa, đã cài** ([PR205]) |
| A4 | Hai lỗi số liệu (L37, L39) | **Đã có nguyên nhân, đã sửa, đã cài** ([PR206], [PR203]) |
| A5 | Biên bản 33, 34 chưa thử trên điện thoại thật | **Đã thử, đạt** ([PR201]) |
| A6 | Theo dõi RSS chưa đủ 2–3 tuần | **Đã kết luận:** đủ 2 tuần, điều kiện 3 đạt một phần ([PR207]) |

Hạn chế B5 của báo cáo tuần 12 (phần lớn trang giao diện chưa có kiểm thử tự động) cũng đã giảm: [PR207] có ca kiểm thử mở các trang của 5 vai trò và các luồng nghiệp vụ, đo trên toàn bộ 93 tệp giao diện.

**B. Các hạn chế còn lại, không sửa tiếp trong đồ án**

| # | Hạn chế | Nguồn |
|---|---|---|
| B1 | Bản cài cuối đã qua kiểm tra tự động sau khi cài; các phần sửa ở biên bản 45–48 chưa thử tay lại trên web thật | Biên bản 45–48 |
| B2 | RSS của API có 4 lần vượt 60 MB thoáng qua, đỉnh tiến trình 98 MB; muốn đạt đủ điều kiện 3 phải sửa thêm mã và theo dõi lại | [báo cáo 01] mục 8.4p |
| B3 | Mỗi danh sách dùng chung được lưu cả danh sách: hai người cùng sửa từ hai trang đã mở sẵn thì người lưu sau có thể đè người trước | [Biên bản 45] |
| B4 | Lưu dữ liệu cá nhân bị lỗi thì trang chưa báo cho người dùng | [Biên bản 45] |
| B5 | Gửi email chưa kiểm tra chứng chỉ của máy chủ SMTP | [Biên bản 44] |
| B6 | Hộp Sửa tài khoản để trống ô "Mã số sinh viên" với tài khoản nhập từ danh sách lớp; thẻ sinh viên và tệp CSV vẫn đúng | [Biên bản 46] |
| B7 | Chuông hiện deadline mới chậm nhất khoảng 60 giây; khung "Môn học đang theo học" ở Hồ sơ còn liệt kê môn đã kết thúc | [Biên bản 47] |
| B8 | Ở giao diện tối, chữ trên thẻ lịch khó đọc, bảng tài khoản vẫn nền trắng | [Thử điện thoại] |
| B9 | Hai lỗi chưa tái hiện được: trang lịch thi tải chậm (L35); CI của `master` lỗi một lần ở `test_migrate.py` (L41). Tuần 13 CI của `master` lỗi thêm một lần ở bước đo độ phủ API sau khi gộp [PR203] ([lần chạy lỗi]), chưa rõ nguyên nhân; bốn lần chạy sau trên `master` đều đạt | [Báo cáo tuần 12]; GitHub Actions |
| B10 | Các hạn chế B1–B4, B7, B8 của báo cáo tuần 12 giữ nguyên: chưa đo thời gian thao tác khi thử nghiệm người dùng, không thuyết trình chéo trực tiếp, không làm phần việc thêm của đề cương, đề thi trực tuyến mới thử với dữ liệu giả lập, sơ đồ vẽ tay còn thiếu sót, chưa có minh chứng kết quả nổi bật | [Báo cáo tuần 12] Phần 5 |

---

## Phần 6. Kết thúc phát triển và chỉnh sửa mã nguồn

Nhóm kết thúc việc phát triển và chỉnh sửa mã nguồn của StudyTask trong tuần 13, để chuẩn bị báo cáo trước hội đồng ngày 09/01/2027. Các hạn chế ở bảng B Phần 5 được ghi nhận là hạn chế của đề tài.

**Phiên bản khi kết thúc**

| Nội dung | Giá trị |
|---|---|
| Mã nguồn cuối trên `master` | [`18a62d8`][ma cuoi] ([PR207], gộp 30/12/2026); [PR208] gộp sau đó chỉ thêm nhật ký AI |
| Bản đang chạy trên máy chủ | [`235850b`][ma cai], cài ngày 30/12/2026 |
| Khác nhau giữa hai bản | Chỉ có kiểm thử, cấu hình CI và tài liệu; mã ứng dụng (giao diện, API) giống nhau |
| CI của `18a62d8` | Đạt cả 4 job: `test`, `server-tests`, `e2e`, `do-phu` ([lần chạy cuối]) |
| Kiểm thử tự động | 332 ca logic, 39 tệp kiểm thử API, 51 ca Playwright, đều đạt (kết quả chạy trên máy, ghi ở [PR207]) |
| Độ phủ dòng | API 94,43%; toàn bộ giao diện 94,11% |
| PR còn mở | Không có |

**Việc còn lại sau tuần 13 (không sửa mã):**

- Cập nhật báo cáo tổng kết và trang Quản lý Đề tài bằng minh chứng mới của tuần 13 (theo nhận xét của thầy): độ phủ mới, tình trạng 8 lỗi đã sửa, kết quả thử trên điện thoại thật, kết luận RSS, các hạn chế ở bảng B Phần 5. Hiện chưa đưa lên trang Quản lý Đề tài; nhóm cập nhật ngay khi thầy mở lại các mục báo cáo.
- Chuẩn bị nội dung để báo cáo trước hội đồng.

**Xin ý kiến giảng viên:**

Theo nhận xét của thầy, nhóm cần cập nhật báo cáo tổng kết và trang Quản lý Đề tài bằng minh chứng mới của tuần 13. Hiện các mục đã nộp trên trang đã đóng, nhóm chưa cập nhật được. Nhóm nhờ thầy mở lại các mục sau để nhóm nộp bản cập nhật:
- Báo cáo cuối cùng của đề tài (báo cáo tổng kết).
- Kế hoạch kiểm thử, bộ test case, mã nguồn test tự động, báo cáo độ phủ, danh sách lỗi và trạng thái.

---

## Phần 7. Khai báo công cụ AI

Trong tuần 13, nhóm sử dụng Claude Code (Anthropic), gồm Claude Opus 5.6 (Nguyễn Thanh Tùng, Trương Thanh Vui), Claude Sonnet 5.6 (Trương Thanh Vui) và Claude Opus 5.5 (Trần Đức Tùng). Danh sách dưới đây chỉ gồm các việc có commit, PR trên GitHub:
- soạn phiếu thử, ghi kết quả thử biên bản 33, 34 trên điện thoại thật; tổng hợp nhật ký AI tuần 13 (Nguyễn Thanh Tùng);
- sửa xuất CSV; sửa bốn lỗi giao diện; tìm nguyên nhân hai lỗi số liệu và sửa cách đếm; ca kiểm thử, thử tay với dữ liệu giả và biên bản 46, 47, 48 (Trần Đức Tùng);
- đo độ phủ trong CI; kết luận theo dõi RSS; cài bản mới lên máy chủ (Trương Thanh Vui);
- phần ngoài kế hoạch: không ghi đè dữ liệu khi vừa tải trang; tăng độ phủ kiểm thử tự động (Trương Thanh Vui).

Chi tiết từng việc, phần sinh viên tự kiểm tra và các sai sót của AI được ghi trong `docs/ai-log/tuan-13.md`. Lệch quy ước nhãn: `b397a2a`, `09040f3` ([PR204]), `f7a9d77` ([PR205]), `c580d19` ([PR206]) tiêu đề PR có `[AI]` nhưng commit thiếu `[AI]` và `Co-Authored-By`. Mô tả [PR201], [PR204] có tóm tắt nhưng các mục của mẫu PR để trống; mô tả [PR208] để nguyên mẫu, chưa điền.

---

## Phụ lục A. Commit trong tuần 13

### Nguyễn Thanh Tùng

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `6118d9c` | 29/12 | Thử biên bản 33, 34 trên điện thoại Android thật (việc 5) | [PR201] |
| `f85cd03` | 31/12 | Nhật ký AI tuần 13 (việc 7) | [PR208] |

Commit gộp PR do Nguyễn Thanh Tùng bấm Merge: `edfbcce` ([PR202]), `d5072b4` ([PR203]).

### Trần Đức Tùng

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `b397a2a` | 29/12 | Xuất CSV có MSSV, Excel giữ số 0 đầu số điện thoại (việc 1) | [PR204] |
| `09040f3` | 29/12 | Đổi tên ảnh biên bản 46 theo thứ tự bước thử (việc 1) | [PR204] |
| `f7a9d77` | 29/12 | Chuông, ô chọn môn, Quy chế điểm, Hồ sơ (việc 2) | [PR205] |
| `c580d19` | 30/12 | Bảng điểm đếm sinh viên như tab Theo dõi hoạt động; nguyên nhân L37, L39 (việc 3) | [PR206] |

Commit gộp PR do Trần Đức Tùng bấm Merge: `18a62d8` ([PR207]).

### Trương Thanh Vui

| Commit | Ngày | Nội dung | PR |
|---|---|---|---|
| `6234aee` | 29/12 | Đo độ phủ chạy lại được, `test_webpush.py` trong CI (việc 4) | [PR202] |
| `06fa0ad` | 29/12 | Gộp được số liệu của `test_submit.sh` trên Linux (việc 4) | [PR202] |
| `214641c` | 29/12 | Biên bản 43: kết quả CI (việc 4) | [PR202] |
| `69c0762` | 29/12 | Không ghi đè dữ liệu khi vừa tải trang, nút "Đăng tin" (ngoài kế hoạch) | [PR203] |
| `bfa9af6` | 30/12 | Kết luận RSS điều kiện 3 (việc 6); biên bản 45–48 ghi đã cài | [PR207] |
| `5bc03c5` | 30/12 | Tăng độ phủ kiểm thử API và giao diện (ngoài kế hoạch) | [PR207] |
| `0644f1e` | 30/12 | Gộp `master` vào nhánh tăng độ phủ | [PR207] |
| `4784cfa` | 30/12 | Gộp nhánh tài liệu việc 6 vào nhánh tăng độ phủ | [PR207] |

Commit gộp PR do Trương Thanh Vui bấm Merge: `fdde978` ([PR201]), `6c42420` ([PR204]), `a0748ea` ([PR205]), `235850b` ([PR206]), `79c34a5` ([PR208]).

---

## Phụ lục B. Kiểm tra, phê duyệt và gộp PR trong tuần 13

| PR | Người mở | Review | Người gộp | Ngày gộp |
|---|---|---|---|---|
| [PR201] | Nguyễn Thanh Tùng | Trương Thanh Vui phê duyệt: minh chứng kiểm thử và tài liệu theo phân công | Trương Thanh Vui | 29/12 |
| [PR202] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: đo độ phủ API chạy lại được, có job `do-phu` và `test_webpush.py`, không đổi mã ứng dụng | Nguyễn Thanh Tùng | 29/12 |
| [PR203] | Trương Thanh Vui | Nguyễn Thanh Tùng phê duyệt: tải lỗi không ghi đè, không gửi lại dữ liệu vừa đọc, giáo viên thấy nút "Đăng tin" ngay; có kiểm thử | Nguyễn Thanh Tùng | 29/12 |
| [PR204] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: đúng phân công, đã kiểm tra | Trương Thanh Vui | 29/12 |
| [PR205] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: có kiểm thử trên kích thước điện thoại (không phải điện thoại thật) | Trương Thanh Vui | 30/12 |
| [PR206] | Trần Đức Tùng | Trương Thanh Vui phê duyệt: có minh chứng kiểm thử | Trương Thanh Vui | 30/12 |
| [PR207] | Trương Thanh Vui | Trần Đức Tùng phê duyệt: kiểm thử API mới và `test:logic` 332/332 đạt, CI đạt, không xung đột; chỉ thêm kiểm thử, CI và tài liệu, không đổi mã ứng dụng | Trần Đức Tùng | 30/12 |
| [PR208] | Nguyễn Thanh Tùng | Trương Thanh Vui phê duyệt: nhật ký AI tuần 13 | Trương Thanh Vui | 31/12 |

---

## Phụ lục C. Link GitHub

- [PR201] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/201
- [PR202] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/202
- [PR203] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/203
- [PR204] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/204
- [PR205] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/205
- [PR206] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/206
- [PR207] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/207
- [PR208] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/208
- [biên bản 43] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/43-do-phu-tai-hien-duoc.md
- [biên bản 44] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/44-tang-do-phu-kiem-thu-tu-dong.md
- [biên bản 45] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/45-khong-ghi-de-du-lieu-khi-tai-trang.md
- [biên bản 46] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/46-xuat-csv-mssv-so-dien-thoai.md
- [biên bản 47] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/47-loi-giao-dien-chuong-o-chon-mon-quy-che-ho-so.md
- [biên bản 48] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/48-so-lieu-bang-diem-va-so-mon-quan-tri.md
- [thử điện thoại] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/kiem-thu/kiem-thu-web-that-viec4-tuan-12.md
- [báo cáo 01] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/01-bao-cao-suc-khoe-may-chu.md
- [Báo cáo tuần 12] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tuan/tuan-12.md
- [lần chạy lỗi] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/actions/runs/52488169321
- [lần chạy cuối] https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/actions/runs/52688746548
- commit 18a62d8: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/commit/18a62d8
- commit 235850b: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/commit/235850b

[PR201]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/201
[PR202]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/202
[PR203]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/203
[PR204]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/204
[PR205]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/205
[PR206]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/206
[PR207]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/207
[PR208]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/208
[biên bản 43]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/43-do-phu-tai-hien-duoc.md
[biên bản 44]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/44-tang-do-phu-kiem-thu-tu-dong.md
[biên bản 45]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/45-khong-ghi-de-du-lieu-khi-tai-trang.md
[biên bản 46]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/46-xuat-csv-mssv-so-dien-thoai.md
[biên bản 47]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/47-loi-giao-dien-chuong-o-chon-mon-quy-che-ho-so.md
[biên bản 48]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/sua-loi/48-so-lieu-bang-diem-va-so-mon-quan-tri.md
[thử điện thoại]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/kiem-thu/kiem-thu-web-that-viec4-tuan-12.md
[báo cáo 01]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/van-hanh/01-bao-cao-suc-khoe-may-chu.md
[Báo cáo tuần 12]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/blob/master/docs/bao-cao-tuan/tuan-12.md
[lần chạy lỗi]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/actions/runs/52488169321
[lần chạy cuối]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/actions/runs/52688746548
[ma cuoi]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/commit/18a62d8
[ma cai]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/commit/235850b
