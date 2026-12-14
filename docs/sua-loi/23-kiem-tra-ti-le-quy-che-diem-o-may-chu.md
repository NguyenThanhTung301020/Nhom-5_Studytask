# 23. Máy chủ chưa kiểm tra tỉ lệ điểm của quy chế

Việc 2 tuần 11, người thực hiện: Trần Đức Tùng (24TX810026). [D3] mục 8 ([giữ, bỏ, sửa, thêm](../phan-tich/03-giu-bo-sua-them.md)), quy chế tính điểm ở [thiết kế 02](../thiet-ke/02-quy-che-tinh-diem.md).

Nhánh `fix/tuan11-viec2-kiem-tra-ti-le-quy-che`, cắt từ `origin/master` `dfed7fe`, commit `389efc5`.

## Vấn đề ban đầu

Tỉ lệ điểm của từng môn (chuyên cần, bài tập, giữa kỳ, cuối kỳ) lưu ở `gradingPolicies/{mã môn}`. Trang Quy chế điểm (`pages/GradingPolicy.js`, `utils/grading.js` – `validatePolicy`) đã chặn tỉ lệ sai, nhưng máy chủ chỉ kiểm tra **quyền** ghi. Gọi thẳng API bằng tài khoản Phòng Đào tạo vẫn lưu được:

- tổng 90% hoặc 120%;
- cuối kỳ 80% ở môn lý thuyết (quy chế 50–70%), chuyên cần 25% (tối đa 20%);
- không có cuối kỳ; tỉ lệ là chữ (`"abc"`);
- loại môn không có trong quy chế.

Điểm tổng kết của sinh viên tính từ các tỉ lệ này, nên một lần ghi sai làm sai điểm cả lớp.

## Nguyên nhân

`can()` trong `server/studytask_api.py` chỉ xét vai trò người ghi, không đọc nội dung `gradingPolicies`.

## Cách sửa

Thêm `check_grading_policy(id_, pol)`, gọi sau `can()` ở cả hai đường ghi: `PUT /api/doc/gradingPolicies/{id}` và `POST /api/doc/gradingPolicies/{id}/append` (khóa `set`). Sai thì trả **400 `bad-policy`**, không ghi gì.

| Điều kiện | Giống giao diện (`utils/grading.js`) |
|---|---|
| Loại môn phải có trong quy chế | `PRESETS` |
| Tổng 4 tỉ lệ = 100% | có |
| Từng tỉ lệ trong giới hạn của nhóm môn | `LIMITS` |
| Chuyên cần ≤ 20% | `CC_MAX_GLOBAL` |
| Cuối kỳ > 0 | có |
| Môn từ 2 tín chỉ cần ít nhất 2 thành phần | có (tín chỉ lấy từ `sharedData`, mặc định 3) |
| Môn có thực hành cần số tín chỉ lý thuyết và thực hành đều > 0 | có |

Không xét: môn hướng dẫn (`guided`), bản ghi chưa đặt tỉ lệ (chỉ chọn loại môn). Ô để trống (`""`) tính là 0% như giao diện.

## Kiểm thử

`tests/server/test_policy_limits.py` (mới, có bước trong CI, job `server-tests`), 17 ca: tỉ lệ đúng quy chế lưu được (L1 10/15/20/55, H1 thực hành 10/50/0/40); ô để trống tính 0%; chỉ chọn loại môn chưa đặt tỉ lệ vẫn lưu được; môn hướng dẫn không xét tỉ lệ; tổng 90% bị từ chối và tỉ lệ cũ vẫn còn; cuối kỳ 80% ở môn lý thuyết, chuyên cần 25%, không có cuối kỳ, tỉ lệ không phải số, loại môn lạ, môn thực hành thiếu số tín chỉ đều bị từ chối; ghi qua append cũng bị chặn và tỉ lệ cũ vẫn còn; giáo viên ghi tỉ lệ sai vẫn nhận 403 (quyền), không phải 400

| Lệnh | Kết quả |
|---|---|
| `python tests/server/test_policy_limits.py` | ĐẠT (17/17) |
| Các tệp kiểm thử máy chủ liên quan (`test_teacher_limit`, `test_module_roles`, `test_old_data`, …) | ĐẠT |
| `npm run test:logic` | 279/279 |
| CI của [PR152] (`server-tests`, `test`, `e2e`, `pr-guard`) | Xanh |

## Giới hạn

- Hai quy tắc phụ thuộc cột tính điểm của giáo viên (`gradingColumns`), là phần chia cho từng bài và điểm tối đa của đề trực tuyến, chưa đưa lên máy chủ; vẫn chỉ kiểm tra ở giao diện.
- Quy chế cũ đã lưu sai trước khi sửa không bị sửa tự động; chỉ bị chặn khi ghi lại.
- Sửa ở API máy chủ: chỉ có hiệu lực trên web thật sau khi triển khai.

[PR152]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/152