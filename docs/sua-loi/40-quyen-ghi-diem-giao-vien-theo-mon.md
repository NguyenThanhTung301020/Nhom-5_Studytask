# 40. Giáo viên ghi được điểm nhập tay của môn, lớp mình không dạy

Việc 1 tuần 12. Nhánh `fix/tuan12-viec1-quyen-ghi-diem-giao-vien`, cắt từ `origin/master` b55d9c7 (sau PR #186). Phần còn lại của [Bảng 2](../phan-tich/01-nhan-xet-gvhd-gvpb.md) mục 8, [D3](../phan-tich/03-giu-bo-sua-them.md) mục 5; đã ghi ở [sửa lỗi 22](22-kiem-tra-cau-truc-du-lieu-ghi.md) mục "Giới hạn còn tồn tại".

## Hiện tượng

Điểm nhập tay nằm ở `sharedData/global.grades`, dạng `{ uid sinh viên: { mã môn: ô điểm } }`. Một tài khoản giáo viên gửi thẳng yêu cầu ghi tới API (không qua giao diện) thì sửa, thêm hoặc xóa được điểm của **mọi sinh viên, mọi môn**, kể cả môn mình không được phân công và lớp học phần của giáo viên khác.

Giao diện không bị ảnh hưởng: Sổ điểm chỉ hiện môn của giáo viên. Lỗi nằm ở phân quyền phía máy chủ.

## Nguyên nhân

`teacher_shared_ok()` (`server/studytask_api.py`) giữ nguyên phần dữ liệu không thuộc giáo viên ở `subjects`, deadline, bài tập, tài liệu, lịch học, lịch thi, nhưng **không xét `grades`**. Kiểm tra cấu trúc ở việc 1 tuần 11 (`guard_grades`) chỉ kiểm tra dữ liệu có đúng dạng không, không kiểm tra ai được ghi.

## Cách sửa

- Thêm `foreign_grade_cells(grades, ids, secs)`: lấy ra các ô điểm **không thuộc** giáo viên. Một ô thuộc giáo viên khi mã môn nằm trong `subjectIds`; nếu giáo viên đã phân theo lớp (`sections`) và sinh viên có `classId` thì cặp (lớp, môn) phải là lớp học phần giáo viên dạy (cùng quy tắc với lịch học, lịch thi và `teaches_student`).
- Cuối `teacher_shared_ok()`: phần không thuộc giáo viên trước và sau khi ghi phải giống hệt nhau. Thêm, sửa hay xóa ô của môn/lớp khác đều bị từ chối (**403**), CSDL không đổi.
- Không đổi:
  - Admin, Phòng Đào tạo ghi mọi ô như cũ.
  - Giáo viên hồ sơ cũ chưa có `subjectIds` vẫn được coi là dạy mọi môn (giống giao diện `app.js`).
  - Giao diện không sửa: Sổ điểm tải cả bảng rồi ghi lại, phần của người khác giữ nguyên nên vẫn lưu được.
  - Kiểm tra cấu trúc (`guard_grades`) vẫn chạy sau kiểm tra quyền: ô sai kiểu ở môn mình dạy vẫn bị 400.

| Tệp | Thay đổi |
|---|---|
| `server/studytask_api.py` | Thêm `foreign_grade_cells()`; `teacher_shared_ok()` xét thêm `grades` |
| `tests/server/test_teacher_grades.py` | Mới, 16 ca |
| `.github/workflows/ci.yml` | Thêm bước chạy `test_teacher_grades.py` |

## Kiểm thử

`tests/server/test_teacher_grades.py` (API tạm cổng 8851, dữ liệu tạm), chạy trong CI. Mỗi ca bị chặn đều kiểm tra thêm điểm trong CSDL không đổi.

| Nhóm | Ca | Kết quả |
|---|---|---|
| Giáo viên theo môn | Sửa điểm môn mình dạy (ghi cả bảng như Sổ điểm); tải về rồi ghi lại nguyên văn; xóa ô môn mình dạy | 200 |
| | Sửa ô môn không dạy (cả bảng hoặc một ô); thêm ô môn không dạy; xóa ô môn không dạy; bỏ hẳn sinh viên còn ô môn không dạy; ghi đè cả tài liệu không kèm `grades` | 403 |
| Phân theo lớp | Giáo viên dạy môn 1 ở lớp A: sửa điểm sinh viên lớp A | 200 |
| | Cùng giáo viên, sinh viên lớp B cùng môn | 403 |
| Vai trò khác | Giáo viên hồ sơ cũ chưa có `subjectIds`, Phòng Đào tạo, Admin | 200 |
| Kiểm tra cấu trúc | Ô sai kiểu ở môn mình dạy | 400 |
| | `grades` không phải bảng | Bị chặn, không lỗi 500 |

Kết quả trên máy: 16/16 đạt. Chạy cùng tệp kiểm thử trên mã trước khi sửa: 7 ca không đạt (đúng các ca giáo viên ghi được điểm môn/lớp khác). Toàn bộ `tests/server/test_*.py` vẫn đạt.

## Giới hạn

- Sửa ở API máy chủ: chỉ có hiệu lực trên web thật sau khi cài lên máy chủ (`deploy/deploy.sh`).
- Sinh viên chưa có `classId` thì chỉ xét theo môn (giáo viên dạy môn đó ở bất kỳ lớp nào đều ghi được), giống cách `teaches_student` đang làm.
- Mã đề, mã bài tập bên trong ô điểm vẫn chưa đối chiếu với đề, bài tập đang có ([sửa lỗi 22](22-kiem-tra-cau-truc-du-lieu-ghi.md), mục giới hạn).
