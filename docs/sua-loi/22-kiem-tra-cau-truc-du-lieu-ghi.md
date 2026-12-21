# 22. Máy chủ chưa kiểm tra cấu trúc, kiểu dữ liệu của deadline, bài tập, tài liệu, lịch học, điểm nhập tay

Việc 1 tuần 11, người thực hiện: Nguyễn Thanh Tùng (24TX810027). Nhận xét số 8 của giáo viên phản biện: "Security Rules chưa kiểm tra cấu trúc, kiểu dữ liệu" ([Bảng 2](../phan-tich/01-nhan-xet-gvhd-gvpb.md) mục 8, [D3](../phan-tich/03-giu-bo-sua-them.md) mục 5). Phần hồ sơ, nhật ký hoạt động, đề trắc nghiệm, tin tức, biểu mẫu, phiếu tốt nghiệp đã kiểm tra từ trước; tài liệu này là phần còn lại.

Nhánh `fix/tuan11-viec1-kiem-tra-du-lieu-ghi`, cắt từ `origin/master` `dfed7fe`.

## Vấn đề ban đầu

Năm nhóm dữ liệu nằm trong tài liệu dùng chung `sharedData/global` (SQLite, bảng `docs`):

| Nhóm | Khóa | Ai ghi (theo `can()`) |
|---|---|---|
| Deadline | `deadlines` (danh sách) | Admin, Phòng Đào tạo; giáo viên với môn mình dạy |
| Bài tập | `homeworks` (danh sách) | như trên |
| Tài liệu | `materials` (danh sách) | như trên |
| Lịch học | `schedule` (danh sách) | như trên; giáo viên có phân lớp chỉ sửa lớp mình dạy |
| Điểm nhập tay | `grades` (bảng `{uid sinh viên: {mã môn: ô điểm}}`) | Admin, Phòng Đào tạo, giáo viên |

Máy chủ chỉ kiểm tra **quyền** ghi. Nội dung từng mục chỉ được form ở giao diện kiểm tra, nên gọi thẳng API (hoặc giao diện lỗi) vẫn lưu được vào SQLite:

- deadline, bài tập không tên, ngày hết hạn `2026-02-30` hoặc `mai`;
- điểm `99`, điểm `"tám"`, điểm `null` (giao diện gửi `NaN` thì JSON thành `null`);
- tài liệu có đường dẫn `javascript:alert(document.cookie)`. Giao diện đặt đường dẫn này vào `href`, sinh viên bấm vào là chạy mã;
- lịch học thứ 9, giờ `25:00`, khối tiết bắc qua giờ nghỉ trưa, ngày kết thúc trước ngày bắt đầu;
- trường lạ bất kỳ, mục trùng mã.

Bằng chứng: chạy bộ kiểm thử mới trên mã khi chưa có phần kiểm tra (tạm tắt `guard_shared_data`), **103 ca dữ liệu sai được máy chủ nhận và ghi vào CSDL**. Bật lại thì cả 103 ca bị từ chối và CSDL không đổi.

## Nguyên nhân

`PUT /api/doc/sharedData/global` và `POST /api/doc/sharedData/global/append` gọi `can()` → `shared_write_ok()`. Hàm này chỉ xét vai trò và phạm vi môn, lớp (`teacher_shared_ok`). Riêng đề trắc nghiệm (`guard_quizzes`) và lịch thi trực tuyến (`guard_exams`) có kiểm tra nội dung. Năm nhóm trên khi chuyển từ Firestore sang máy chủ riêng chưa được bổ sung phần kiểm tra cấu trúc.

## API và trường dữ liệu được kiểm tra

Hai tuyến ghi: `PUT /api/doc/sharedData/global` (giao diện gọi qua `saveSharedKey`, gửi lại cả danh sách) và `POST /api/doc/sharedData/global/append`.

Quy tắc lấy từ form nhập ở giao diện (`pages/Deadlines.js`, `pages/Subjects.js`, `pages/Schedule.js`, `components/GradeBook.js`, `utils/gradeGrid.js`), hằng số ở `utils/constants.js`, `utils/periods.js`, `utils/scope.js` và script nạp dữ liệu (`scripts/seed_curriculum.py`, `scripts/seed_semester.py`). Không tự đặt cấu trúc mới.

Chung cho bốn danh sách:

- mỗi mục là một đối tượng, có `id` là số nguyên (giao diện dùng `Date.now()`) hoặc chuỗi 1–100 ký tự (như `refId` của nhật ký); không trùng `id` với mục khác;
- `subjectId` **không bắt buộc**: mục không có `subjectId` là mục chung, mọi sinh viên đều thấy (quy tắc đã có ở `project_shared`, `teacher_shared_ok`). Nếu có thì phải là mã một môn đang có trong `subjects`;
- không nhận trường ngoài danh sách dưới đây;
- ngày dạng `YYYY-MM-DD` và là ngày có thật; link chỉ nhận rỗng, `http(s)://…` hoặc tệp đã tải lên `/uploads/…` (không có đoạn `..`).

| Nhóm | Bắt buộc | Trường khác (kiểu, giới hạn) | Quan hệ giữa các trường |
|---|---|---|---|
| Deadline | `id`, `title` (chuỗi, không rỗng, ≤ 200), `dueDate` | `priority` ∈ low/medium/high; `status` ∈ pending/in_progress/completed; `description` ≤ 5000; `seed` ≤ 40 | – |
| Bài tập | `id`, `title`, `dueDate` | `type` ∈ assign/submit/quiz; `status` như deadline; `description` ≤ 5000; `fileUrl` (link); `fileName` ≤ 255; `allowSubmit` (true/false); `allowedExts` (danh sách định dạng nộp bài máy chủ nhận, không trùng); `score` null hoặc 0–10; `seed` | Cho nộp bài thì `allowedExts` không được rỗng |
| Tài liệu | `id`, `title` | `type` ∈ giaoTrinh/slide/baiTap/thamKhao/khac; `description`; `url` (link); `fileName`, `stored` ≤ 255; `size` số nguyên 0–25 MB (giới hạn tải lên); `uploadedBy` ≤ 100; `uploadedAt` (ngày); `seed` | – |
| Lịch học | `id`, `day` (số nguyên 2–8: Thứ Hai … Chủ nhật), `start`, `end` (HH:MM) | `tietStart`, `tietEnd` số nguyên 1–16; `startDate`, `endDate` (ngày hoặc rỗng); `room`, `teacher`, `classId`, `className` ≤ 100; `format` ∈ offline/online/hybrid; `link`; `description`; `khoa`, `namHoc` dạng `2024-2028` hoặc rỗng; `ky` 1 hoặc 2; `seed` | `start` < `end`; có tiết thì có đủ cả hai, khối tiết nằm trong một buổi (sáng 1–6, chiều 7–12, tối 13–16) và giờ khớp bảng tiết; `endDate` ≥ `startDate` |
| Điểm nhập tay | khóa `uid` là tài khoản sinh viên đang có; khóa môn là mã một môn đang có | Ô điểm chỉ gồm `att`, `gk`, `ck`, `th` (số 0–10), `quiz`, `hw` (`{mã: số 0–10}`, mã 1–100 ký tự), `attData` (`score` 0–10; `present`, `unexcused`, `excused`, `late` là số nguyên ≥ 0). Không nhận chuỗi, `true`, `null`, `NaN` | – |

## Các thay đổi

| Tệp | Thay đổi |
|---|---|
| `server/studytask_api.py` | Thêm `guard_shared_data()` gồm `guard_shared_items()` (4 danh sách) và `guard_grades()`; gọi ở cả hai tuyến ghi, **sau** `can()` và trước `check_subject_removal()`. Không đổi `can()` |
| `tests/server/test_shared_validation.py` | Bộ kiểm thử mới (dạng `unittest`) |
| `tests/server/test_shared_scope.py`, `test_teacher_shared.py`, `test_subject_removal.py` | Dữ liệu mẫu ghi qua API được bổ sung trường bắt buộc (tên, ngày, giờ học). Không đổi ca kiểm thử, mã mục, môn, lớp |
| `.github/workflows/ci.yml` | Thêm bước chạy `test_shared_validation.py` trong job `server-tests` |

Cách xử lý:

1. **Chỉ kiểm tra mục mới hoặc mục đã đổi** so với bản đang lưu (so theo `id`; điểm so theo sinh viên và môn), giống `guard_exams`. Giao diện luôn gửi lại cả danh sách, nên mục cũ không đụng tới vẫn được ghi lại nguyên vẹn, kể cả mục cũ thiếu trường. Sửa một mục cũ thì mục đó phải hợp lệ.
2. **Kiểm tra sau `can()`**: người không có quyền vẫn nhận 403 `permission-denied` như trước, không nhận 400. Quyền của sinh viên, giáo viên, Phòng Đào tạo, Phòng Tài chính, Admin không đổi.
3. Sai thì trả **400** theo cùng dạng lỗi của API: `{"error": {"code": "bad-deadline" | "bad-homework" | "bad-material" | "bad-schedule" | "bad-grades", "message": "…"}}`. Thông báo nêu mã mục và trường sai, ví dụ `Lịch học không hợp lệ (id 451): thứ (2–8) không hợp lệ.` Lỗi xảy ra trước khi ghi nên CSDL không đổi.

## Kiểm chứng trên dữ liệu thật

Chạy các quy tắc trên bản sao CSDL từ bản sao lưu máy chủ ngày 10/12/2026 (chỉ đọc trên máy, không đưa lên repo), coi mọi mục là mục mới:

| Nhóm | Số mục | Bị chặn |
|---|---|---|
| Deadline | 58 | 0 |
| Bài tập | 89 | 0 |
| Tài liệu | 398 | 0 |
| Lịch học | 1.360 | 0 |
| Điểm nhập tay | 1.182 sinh viên, 27.010 ô điểm | 0 |

Ghi lại nguyên vẹn toàn bộ dữ liệu cũng được nhận. Vậy dữ liệu hợp lệ đang dùng không bị ảnh hưởng.

## Kiểm thử

`tests/server/test_shared_validation.py`: 29 bài kiểm thử, **146 ca con**. Mỗi ca kiểm tra mã HTTP, mã lỗi, rồi đọc thẳng SQLite: ca bị từ chối thì CSDL giữ nguyên, ca được nhận thì mục có trong CSDL đúng như gửi.

| Nhóm | Số ca con | Nội dung |
|---|---|---|
| Deadline | 28 | Hợp lệ và biên (tên 200 ký tự, ghi chú 5000 ký tự, 29/02 năm nhuận, mã chuỗi, mục chung); thiếu tên, ngày, mã; sai kiểu (tên là số, môn `"1"`, ngày là số, mã `true`…); giá trị sai (tên toàn khoảng trắng, 201 ký tự, 30/02, dd-mm-yyyy, ưu tiên/trạng thái lạ, môn không tồn tại, trường lạ, trùng mã, danh sách không phải mảng); sửa mục có sẵn |
| Bài tập | 27 | Hợp lệ và biên (không cho nộp và chưa chọn định dạng, link https, điểm null/0/10, mọi định dạng nộp, mục chung); thiếu tiêu đề, hạn nộp, mã; sai kiểu; giá trị sai (`.exe`, định dạng trùng, cho nộp mà không chọn định dạng, `javascript:`, `/uploads/../studytask.db`, điểm 10,5 và âm, 31/04) |
| Tài liệu | 22 | Hợp lệ và biên (link ngoài, link rỗng, đúng 25 MB, mục chung); thiếu tên, tên rỗng, thiếu mã; sai kiểu; giá trị sai (loại lạ, `javascript:`, `data:`, dung lượng âm và vượt 25 MB, tháng 13, người đăng 101 ký tự, môn không tồn tại) |
| Lịch học | 30 | Hợp lệ và biên (tiết 13–16 Chủ nhật, một tiết, giờ cũ không theo tiết, ngày để trống, học đúng một ngày, có lớp/khóa/năm học/học kỳ); thiếu thứ, giờ, mã; sai kiểu; giá trị sai (thứ 1 và 9, 25:00, giờ ngược, tiết 5–8 bắc qua hai buổi, tiết ngược, giờ không khớp tiết, thiếu một đầu tiết, tiết 17, ngày ngược, hình thức lạ, link `javascript:`, học kỳ 3, năm học sai dạng) |
| Điểm nhập tay | 31 | Hợp lệ và biên (đủ thành phần, 0 và 10, số lẻ, điểm danh theo tỉ lệ và trừ điểm, ô trống); thiếu mã môn, mã sinh viên, mã bài tập; sai kiểu (chuỗi, danh sách, số thay bảng, `true`, `null`, số buổi 1,5); giá trị sai (10,5, âm, 11, điểm danh 12, số buổi âm, thành phần lạ, môn không tồn tại, uid là giáo viên, uid không tồn tại, `NaN`); sửa điểm có sẵn |
| Dữ liệu cũ, append, quyền | 8 (cộng 6 bài không chia ca con) | Mục cũ thiếu trường ghi lại nguyên vẹn được, sửa thì bị chặn; ghi lại toàn bộ như giao diện; append sai bị chặn, đúng được nhận; sinh viên và Phòng Tài chính vẫn 403 (cả khi dữ liệu sai); giáo viên môn mình đúng 200, sai 400, môn khác vẫn 403; Phòng Đào tạo đúng 200, sai 400 |

Thử ngược: tạm tắt `guard_shared_data` thì bộ này báo 103 ca sai và 1 lỗi, tức là các ca kiểm thử bắt được việc thiếu kiểm tra.

Kết quả chạy trên máy (Windows 11, Python 3.12.10, Node 24.24.0, `PYTHONUTF8=1`) ngày 14/12/2026:

| Lệnh | Kết quả |
|---|---|
| `python tests/server/test_shared_validation.py` | 29/29 đạt (146 ca con) |
| 31 bộ `tests/server/test_*.py` có sẵn, chạy từng bộ như CI | 31/31 bộ đạt, 1.159 ca, 0 ca sai (gồm 3 bộ đã bổ sung dữ liệu mẫu: `test_shared_scope` 16, `test_subject_removal` 23, `test_teacher_shared` 28) |
| `bash tests/server/test_submit.sh` | Đạt, 48 ca |
| `bash tests/server/test_backup_library.sh` | **Chưa chạy được trên máy:** cần `rsync`, Git Bash trên Windows không có. Bộ này kiểm thử script sao lưu, không liên quan thay đổi; chờ CI (Ubuntu) |
| `python -m unittest discover -s tests/server -v` | 29 bài của `test_shared_validation.py` đạt. 31 bộ cũ báo `error` vì là script tự chạy và gọi `sys.exit()` ngay khi import, không phải lớp `unittest`, nên lệnh này không dùng được cho chúng; chạy từng bộ thì đạt (dòng trên) |
| `npm run lint` | Đạt, 0 lỗi, 0 cảnh báo |
| `npm run test:logic` | 279/279 đạt |
| `npm run build` | Đạt (cảnh báo chunk lớn hơn 500 kB có từ trước) |

## Giới hạn còn tồn tại

- **Cần nhóm xác nhận một số quy tắc** do mã nguồn chưa quy định rõ:
  - giới hạn độ dài (tên 200, mô tả 5000, tên người/phòng/lớp 100, link 500 ký tự) lấy theo giới hạn đã có ở đề trắc nghiệm và hồ sơ, không có trong form;
  - `subjectId` để không bắt buộc vì máy chủ đã có khái niệm mục chung, dù form giao diện luôn gắn môn;
  - số buổi có mặt chưa so với số buổi trong quy chế điểm của môn (`gradingPolicies`); số buổi vắng, đi muộn chưa có giới hạn trên;
  - mã đề, mã bài tập trong điểm nhập tay chưa đối chiếu với đề, bài tập đang có (bài tập đã xóa vẫn có thể còn điểm).
- **Quyền ghi điểm nhập tay chưa thu hẹp:** giáo viên ghi được điểm của mọi sinh viên, mọi môn (`teacher_shared_ok` không xét `grades`). Đây là vấn đề phân quyền, ngoài phạm vi việc này, nên không sửa ở đây. **Đã sửa ở tuần 12 (việc 1):** xem [sửa lỗi 40](40-quyen-ghi-diem-giao-vien-theo-mon.md).
- Mục cũ không đổi không bị kiểm tra lại (có chủ đích, để không chặn dữ liệu đang dùng).
- Lịch thi (`exams`), danh sách môn (`subjects`) và trùng lịch phòng học, giáo viên chưa thuộc phạm vi.
- Link `/uploads/…` chỉ kiểm tra dạng đường dẫn, không kiểm tra tệp có tồn tại.
- Sửa ở API máy chủ: chỉ có hiệu lực trên web thật sau khi triển khai (`deploy/deploy.sh`).
