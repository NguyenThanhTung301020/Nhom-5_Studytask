# 41. Máy chủ chưa kiểm tra phần chia cho từng bài và điểm trực tuyến của quy chế

Việc 2 tuần 12, người thực hiện: Trần Đức Tùng (24TX810026). Phần còn lại của [sửa lỗi 23](23-kiem-tra-ti-le-quy-che-diem-o-may-chu.md) (mục Giới hạn); [D3] mục 8 ([giữ, bỏ, sửa, thêm](../phan-tich/03-giu-bo-sua-them.md)), quy chế tính điểm ở [thiết kế 02](../thiet-ke/02-quy-che-tinh-diem.md).

Nhánh `fix/tuan12-viec2-quy-tac-cot-diem-may-chu`, cắt từ `origin/master` `b55d9c7` (sau PR #186).

## Vấn đề ban đầu

Sau [sửa lỗi 23](23-kiem-tra-ti-le-quy-che-diem-o-may-chu.md), máy chủ đã kiểm tra tỉ lệ của quy chế (tổng 100%, giới hạn theo nhóm môn…). Còn hai quy tắc phụ thuộc cột tính điểm của giáo viên (`gradingColumns`) vẫn chỉ kiểm tra ở giao diện (`utils/grading.js`, `validatePolicy`):

| Quy tắc | Cách tính |
|---|---|
| Phần chia cho từng bài: mỗi bài tập chiếm **2–10%** điểm môn | tỉ lệ bài tập ÷ (số cột tính điểm − số bài điểm thấp nhất được bỏ) |
| Đánh giá trực tuyến **không quá 50%** điểm học phần | tỉ lệ bài tập × số cột trực tuyến ÷ số cột, cộng tỉ lệ cuối kỳ nếu thi cuối kỳ trực tuyến |

Gọi thẳng API vẫn lưu được:

- quy chế (Phòng Đào tạo) mà mỗi bài tập chiếm 15% điểm môn, hoặc đánh giá trực tuyến chiếm 58,6%;
- cột tính điểm (giáo viên) chỉ chọn 2 cột cho tỉ lệ bài tập 30%, tức mỗi bài 15%.

Điểm tổng kết của sinh viên tính theo quy chế và các cột này.

## Nguyên nhân

`check_grading_policy()` (`server/studytask_api.py`) chỉ đọc tỉ lệ trong quy chế, không đọc các cột của môn. Khi giáo viên ghi `gradingColumns`, máy chủ chỉ kiểm tra quyền (giáo viên dạy môn đó), không kiểm tra quy chế còn đúng hay không.

## Cách sửa

Thêm vào `server/studytask_api.py`:

| Hàm | Việc làm | Tương ứng giao diện (`utils/grading.js`) |
|---|---|---|
| `subject_columns(sid)` | Các cột của môn: đề trắc nghiệm đã mở (trực tuyến; đề nháp không thành cột), bài tập (trực tuyến khi `type = 'quiz'`) | `subjectColumns` |
| `suggest_drop_lowest`, `suggest_bt_weight`, `auto_weights` | Tỉ lệ và số bài bỏ khi quy chế để tự động | `suggestDropLowest`, `suggestBtWeight`, `autoWeights` |
| `column_rule_errors(sid, pol, columns_doc)` | Kiểm tra hai quy tắc. Chưa chọn cột thì mọi cột đều tính; cột của bài đã xóa không tính | phần tương ứng trong `validatePolicy`, `countedColumns` |
| `check_grading_columns(id_, doc)` | Giáo viên ghi cột: `counted` phải là bảng; quy chế của môn phải vẫn đúng hai quy tắc. Môn chưa có quy chế thì dùng mặc định (L1, tự động); môn hướng dẫn bỏ qua | `defaultPolicy`, `isGuidedSubject` |

Gọi ở đâu:

- `check_grading_policy()` gọi thêm `column_rule_errors`; sai trả **400 `bad-policy`** như các quy tắc tỉ lệ khác.
- Ghi `gradingColumns` qua cả hai đường `PUT /api/doc/gradingColumns/{id}` và `POST …/append` gọi `check_grading_columns` sau `can()`; sai trả **400 `bad-columns`**, không ghi gì. Người không có quyền vẫn nhận 403 như trước.

`auto_weights` bản Python đã so với `autoWeights` của giao diện: khớp cả 186 trường hợp (6 loại môn × 0–30 cột).

## Kiểm thử

`tests/server/test_policy_columns.py` (mới, có bước trong CI), 18 ca trên API tạm cổng 8852, dữ liệu tạm:

| Nhóm | Ca | Kết quả |
|---|---|---|
| Phòng Đào tạo ghi quy chế | 10 cột, mỗi bài 3%; bỏ 7 bài, mỗi bài 10% (đúng biên); 3 cột với bài tập 30%; cuối kỳ không trực tuyến; môn chưa có cột; quy chế tự động | 200 |
| | Bỏ 8 bài, mỗi bài 15% (quy chế cũ còn nguyên); 3 cột với bài tập 35%, mỗi bài 11,7%; cuối kỳ trực tuyến, đánh giá trực tuyến 58,6% | 400 |
| Giáo viên ghi cột | Chọn 3 cột; chọn 5 cột trong đó 2 cột trực tuyến; đề nháp và bài đã xóa không tính là cột; môn chưa có quy chế, chưa có cột | 200 |
| | Chỉ chọn 2 cột, mỗi bài 15% (cột cũ còn nguyên); `counted` không phải bảng | 400 |
| Quyền | Phòng Đào tạo ghi cột | 403 (quyền, không phải 400) |

| Lệnh | Kết quả |
|---|---|
| `python tests/server/test_policy_columns.py` | Tất cả đạt (18/18) |
| Cùng tệp kiểm thử chạy trên mã trước khi sửa | 5 ca không đạt (đúng các ca dữ liệu sai vẫn lưu được) |
| `test_policy_limits`, `test_module_roles`, `test_old_data` và các tệp `tests/server/test_*.py` khác | Đạt |

## Giới hạn

- Thêm, xóa bài tập hoặc đề trắc nghiệm làm đổi số cột nhưng không kiểm tra lại quy chế; giao diện Quy chế điểm vẫn báo môn chưa hợp lệ.
- Quy tắc "có tỉ lệ bài tập nhưng giáo viên chưa chọn cột nào" vẫn chỉ kiểm tra ở giao diện.
- Quy chế, cột đã lưu sai trước khi sửa không bị sửa tự động; chỉ bị chặn khi ghi lại.
- Sửa ở API máy chủ: chỉ có hiệu lực trên web thật sau khi cài lên máy chủ (`deploy/deploy.sh`).
