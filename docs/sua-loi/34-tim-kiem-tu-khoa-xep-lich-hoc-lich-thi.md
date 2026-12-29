# 34. Xếp lịch học & Lịch thi: thêm ô tìm theo từ khóa

Việc ngoài kế hoạch tuần (17/12/2026). Nhánh `feat/lich-hoc-tim-kiem`, [PR171], tách từ `master` sau PR #168. Số 33 đã dùng cho PR #169 (lọc tài khoản theo lớp), nên file này đánh số 34.

## Vấn đề

Trang **Xếp lịch học & Lịch thi** của Admin hiện 190 tiết học trong một tuần, xếp theo ngày. Muốn tìm một môn, một phòng hay một giáo viên, người dùng chỉ có thể lọc theo khóa ("Tất cả khóa"), theo lớp ("Tất cả lớp (40)"), rồi cuộn để dò từng thẻ. Không có cách nào hỏi "tuần này phòng A4.401 có những tiết nào" hay "lịch của TS. Huỳnh Hữu Hoàng".

## Cách sửa

### Giao diện (`pages/Schedule.js`)

- Thêm **ô tìm** có biểu tượng kính lúp và gợi ý "Tìm môn, mã HP, lớp, phòng, giáo viên…". Ô nằm ở đầu hàng bộ lọc của cả hai tab:
  - **Thời khóa biểu**: ở hàng dưới thanh chuyển tuần, trước ô "Tất cả khóa" và "Tất cả lớp". Hàng này trước đây chỉ hiện khi có từ 2 khóa hoặc 2 lớp trở lên. Nay luôn hiện, để ai cũng dùng được ô tìm (kể cả sinh viên, giáo viên chỉ có một lớp).
  - **Lịch thi**: ở đầu hàng lọc khóa, học kỳ, lớp. Với người không có hàng lọc này (sinh viên, hoặc dữ liệu chỉ có một khóa, một học kỳ), ô tìm đứng riêng một hàng.
- Gõ tới đâu lọc tới đó, kết hợp với bộ lọc khóa, lớp, học kỳ đang chọn. Hai tab dùng chung một từ khóa.
- Khi đang tìm:
  - Số đếm "N tiết học trong tuần", "N lịch thi khớp" và số trên nút "Lịch thi (N)" là số mục khớp.
  - Tab Thời khóa biểu chỉ hiện những ngày có mục khớp. Nếu vẫn hiện đủ 7 ngày, ngày không khớp sẽ bị gắn nhãn "Nghỉ" như thể không có tiết, gây hiểu sai.
  - Không có mục nào khớp thì báo rõ: *Tuần này không có tiết học hay lịch thi nào khớp "…"*, kèm gợi ý là ô tìm chỉ tìm trong tuần đang xem. Tab Lịch thi báo *Không có lịch thi nào khớp "…"*. Hai thông báo này thay cho câu "Tuần này không có tiết học" và gợi ý "tuần nằm ngoài học kỳ", vốn không đúng khi đang tìm.
  - Nút "Bỏ lọc" (tab Thời khóa biểu) xóa cả từ khóa. Tab Lịch thi có thêm nút "Xóa từ khóa".
- Hai nút "Trích lục lịch học" và "Trích lục lịch thi" xuất đúng danh sách đang hiện. Khi đang tìm, file CSV chỉ chứa các mục khớp.

### Logic (`utils/scheduleSearch.js`, mới, thuần, có test)

- `scheduleSearchText(item, subject, kind)`: gom những chữ hiện trên thẻ: tên và mã học phần, lớp (`className`, `classId`), phòng, giáo viên hoặc giám thị, hình thức (Trực tiếp, Trực tuyến, Kết hợp; với lịch thi là Trắc nghiệm, Tự luận, Vấn đáp…), học kỳ ("HK1 · 2026-2027"), thứ (tiết học: "Thứ Hai"; lịch thi: thứ của ngày thi, "Thứ 2"), ghi chú.
- `matchesSchedule(item, subject, q, kind)`: mọi từ trong ô tìm phải có mặt, không phân biệt hoa thường, **bỏ dấu tiếng Việt** (gõ `nguyen van an` vẫn ra "TS. Nguyễn Văn An"). Dùng lại `foldText` của `utils/library.js`, cùng cách tìm với trang Thư viện và trang quản trị. Từ khóa rỗng hoặc toàn dấu cách thì khớp tất cả.

Không sửa máy chủ và dữ liệu: chỉ lọc trên danh sách trang đã tải.

## Phạm vi tìm

- Tab Thời khóa biểu: tìm **trong tuần đang xem**, như mọi bộ lọc khác của tab này. Muốn tìm tuần khác thì chuyển tuần, từ khóa được giữ nguyên.
- Tab Lịch thi: tìm trong các lịch thi theo khóa, học kỳ, lớp đang chọn (mặc định học kỳ hiện tại).
- Trang "Lịch theo tháng" chưa có ô tìm (ngoài phạm vi yêu cầu).

## Tệp thay đổi

- `utils/scheduleSearch.js` (mới): `scheduleSearchText`, `matchesSchedule`.
- `pages/Schedule.js`: trạng thái `q`, ô tìm cho hai tab, lọc `dayItems` / `dayExams` / `shownSchedule` / `shownExams` theo từ khóa, ẩn ngày không khớp, thông báo khi không có kết quả, nút "Bỏ lọc" và "Xóa từ khóa".
- `tests/logic.test.mjs`: nhóm test mới "tìm theo từ khóa trong thời khóa biểu và lịch thi (scheduleSearch)", gồm 4 test.

## Kiểm thử

### Tự động

Chạy trên nhánh `feat/lich-hoc-tim-kiem`, ngày 17/12/2026. Máy không cài Node nên các lệnh chạy bằng Node đi kèm VS Code.

| Lệnh | Kết quả |
|---|---|
| `node --test tests/logic.test.mjs` | 268/268 đạt, 0 lỗi (`master` có 264, thêm 4 test mới) |
| `npx eslint .` | sạch |
| `npx vite build` | đạt |

Các test mới kiểm:

- Tìm theo tên môn không dấu và có dấu, chữ hoa (`quan ly du an`, `QUẢN LÝ`). Phải có đủ mọi từ (`quan ly giai tich` không khớp).
- Tìm được theo mã HP (`it4501`), lớp (`cntt23-08`), phòng (`a4.401`), giáo viên (`vu thu oanh`), hình thức (`truc tiep`), học kỳ (`hk1`, `2026-2027`), thứ (`thu hai`), ghi chú. Lớp khác (`cntt23-05`) và hình thức khác (`truc tuyen`) không khớp.
- Lịch thi: tìm theo hình thức thi (`trac nghiem`), giám thị cùng phòng (`le minh b2.101`), thứ của ngày thi (`thu 2`). Hình thức khác (`tu luan`) không khớp.
- Từ khóa rỗng hoặc toàn dấu cách khớp tất cả. Mục thiếu học phần vẫn tìm được theo lớp, phòng. Chuỗi tìm không chứa chữ `undefined` hay `null`.

### Trên trình duyệt (bản dựng, chế độ offline)

Chạy `vite preview` bản vừa dựng ở `http://localhost:4173/?offline`, đăng nhập tài khoản demo Quản trị viên. Dùng dữ liệu mẫu `SAMPLE_SCHEDULE` vì máy không có API. Tuần 14/12 – 20/12/2026 có 4 tiết học, 3 lịch thi.

| Thao tác | Kết quả |
|---|---|
| Mở trang | Ô tìm hiện ở hàng dưới thanh chuyển tuần |
| Gõ `nguyen van an` (không dấu) | Còn "1 tiết học trong tuần": Toán cao cấp, TS. Nguyễn Văn An. Chỉ hiện Thứ Hai. Nút "Lịch thi (3)" thành "Lịch thi (1)". Có nút "Bỏ lọc" |
| Gõ `B2.104` (phòng) | Còn 1 tiết: Lập trình cơ bản, phòng B2.104 |
| Gõ `khong co mon nay` | "0 tiết học trong tuần" và thông báo *Tuần này không có tiết học hay lịch thi nào khớp "khong co mon nay"* |
| Bấm "Bỏ lọc" | Ô tìm trống, về "4 tiết học trong tuần" |
| Gõ `trac nghiem` rồi mở tab Lịch thi | Ô tìm giữ từ khóa, "1 lịch thi khớp": Vật lý đại cương, Trắc nghiệm |
| Gõ `vat ly` ở tab Lịch thi, bấm "Xóa từ khóa" | Từ 1 lịch thi về "Lịch thi (3)" |

Console không có lỗi mới. Hai lỗi 502 là của lần tải đầu không có `?offline` (gọi API không có).

## Chưa kiểm được cục bộ

- **Cập nhật 22/12:** đã [thử trên web thật](../kiem-thu/kiem-thu-web-that-viec4-tuan-12.md#biên-bản-34) bằng tài khoản Quản trị viên: 3 bước với dữ liệu thật và khổ 375 px ở hai mục dưới đây đều đạt. Chưa thử trên điện thoại thật.
- **Cập nhật 29/12:** đã [thử lại trên điện thoại thật](../kiem-thu/kiem-thu-web-that-viec4-tuan-12.md#thử-trên-điện-thoại-android-thật-việc-5-tuần-13) (Samsung Galaxy A55, Android 17, Chrome 159), đạt, có ảnh: lớp `CNTT23-08` tìm `oanh` còn 1 tiết; tab Lịch thi giữ từ khóa, đổi học kỳ từ 13 còn 3 lịch thi; hai tệp trích lục mỗi tệp 1 dòng; ô tìm và các ô lọc nằm gọn trong màn hình. "Xóa từ khóa" và "Về học kỳ hiện tại" chạy đúng.
- ~~**Dữ liệu thật**~~ (190 tiết/tuần, 40 lớp, nhiều khóa) và các ô lọc khóa, lớp, học kỳ đặt cạnh ô tìm: dữ liệu demo chỉ có một khóa, một học kỳ nên các ô này không hiện. Khi có máy chủ cần kiểm:
  1. Chọn "Tất cả lớp" → `CNTT23-08`, gõ `oanh`: chỉ còn tiết của PGS.TS. Vũ Thu Oanh ở lớp đó.
  2. Ở tab Lịch thi, đổi học kỳ khi đang có từ khóa: danh sách đổi theo học kỳ, từ khóa giữ nguyên.
  3. Bấm "Trích lục lịch học" khi đang tìm: file CSV chỉ có các mục khớp.
- ~~**Màn hình điện thoại 375 px**~~: ô tìm co giãn (`flex: 1 1 220px`, tối đa 320 px) và hàng lọc tự xuống dòng, nhưng chưa chụp lại ở khổ di động.
- ~~Chưa gộp và chưa cài lên máy chủ.~~ **Cập nhật 22/12:** đã gộp ([PR171], 17/12 11:35, `bc4f71e`) và cài lên máy chủ ngày 17/12 lúc 11:47 (bản cài `bc4f71e`, xem [cách xác định](../kiem-thu/bien-ban-thu-nghiem-nhom-sinh-vien-tuan-11.md)).

[PR171]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/171
