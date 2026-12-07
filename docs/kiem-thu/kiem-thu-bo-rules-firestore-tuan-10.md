# Bỏ kiểm thử rules Firestore, thay bằng kiểm thử máy chủ ([D3] mục 5, 13, 21; việc 2 tuần 10)

Người thực hiện: Trần Đức Tùng. PR: [PR137].

## 1. Căn cứ

- Kế hoạch tuần 10, việc 2: dọn phần kiểm thử Firestore còn sót sau khi chuyển sang máy chủ riêng ([Bảng 2] mục 7, 8; [D3] mục 5, 21).
- GVHD đồng ý khi duyệt báo cáo tuần 9: bỏ kiểm thử rules Firestore, thay bằng bộ test máy chủ trong CI cùng vài ca Playwright luồng chính.
- Lý do: máy chủ riêng không dùng `firestore.rules`; phân quyền nằm ở hàm `can()` trong `server/studytask_api.py`. Project Firebase đã gỡ ngày 06/11/2026 ([biên bản](../van-hanh/02-bien-ban-go-firebase-sutdytask.md)). Rules test chỉ chạy trên Firestore Emulator với `firestore.rules`, không kiểm tra hệ thống đang chạy.

## 2. Thay đổi

| Tệp | Nội dung |
|---|---|
| `firestore.rules`, `firebase.json` | Xóa |
| `tests/firestore.rules.test.mjs` (53 ca), `tests/firestore.rules.deep.test.mjs` (78 ca) | Xóa |
| `scripts/mutate.mjs`, `scripts/seed-emulator.mjs` | Xóa (chỉ dùng với Emulator) |
| `package.json`, `package-lock.json` | Bỏ lệnh `test:rules`, `test:rules:deep`, `emulators`, `seed`; gỡ `@firebase/rules-unit-testing`, `firebase`, `firebase-tools` |
| `.github/workflows/ci.yml` | Job `test`: bỏ bước cài Java, cache Emulator, `npm run test:rules`. Job `server-tests`: thêm `test_notices.py`, `test_library_books.py` (đã có nhưng chưa chạy trong CI) và `test_module_roles.py` (mới) |
| `tests/server/test_module_roles.py` (mới) | 37 ca kiểm tra quyền quy chế điểm, học phí, chương trình đào tạo, khóa luận trên API máy chủ (mục 3) |
| `.gitignore` | Bỏ các dòng của Firebase CLI và `mutate.mjs` |
| `README.md` | Bỏ hướng dẫn Emulator, Java; thêm cách chạy API + `npm run dev`; mục "Phân quyền" thay mục "Security Rules" |
| [D3] mục 5, 13, 21; [Bảng 2] mục 7 | Ghi đã bỏ rules test, thay bằng `tests/server/` trong CI và Playwright luồng chính |

Không đổi `utils/firebase.js`.

## 3. Đối chiếu: rules test cũ → kiểm thử trên máy chủ

| Nhóm ca trong rules test cũ | Kiểm thử thay thế |
|---|---|
| Chặn tự nâng quyền (role, subjectIds, hạn tài khoản); chỉ sửa tên, số điện thoại | `test_profile_lock.py`, `test_users.py` |
| Mật khẩu (`userSecrets`) | `test_account.py`, `test_admin_reset.py`. Máy chủ lưu mật khẩu đã băm trong bảng `accounts`, không còn `userSecrets` |
| `userData`: chỉ chủ tài khoản đọc, ghi | `test_profile_lock.py` |
| `sharedData`: sinh viên chỉ đọc, giáo viên chỉ sửa môn của mình | `test_shared_scope.py`, `test_teacher_shared.py`, `test_class_scope.py`, `test_subject_removal.py` |
| Tin tức, biểu mẫu | `test_notices.py` |
| `activities`: giới hạn đọc, kiểm tra khi ghi | `test_activities.py` |
| Phiếu xét tốt nghiệp | `test_graduation.py` |
| Quy chế điểm, học phí, chương trình đào tạo, khóa luận | `test_module_roles.py` (mới, 37 ca) |
| Ca chỉ có ở Firestore: token tự khai vai trò, collection không khai báo | Không còn áp dụng: máy chủ lấy vai trò từ hồ sơ trong SQLite, không dùng token Firebase |

### Các ca của `test_module_roles.py`

| Nhóm | Số ca | Nội dung |
|---|---|---|
| Tỉ lệ điểm (`gradingPolicies`) | 7 | Đào tạo, Admin được sửa; giáo viên, sinh viên, Tài chính bị chặn; sinh viên đọc được; chưa đăng nhập bị chặn |
| Cột bài tập tính điểm (`gradingColumns`) | 5 | Giáo viên chỉ chọn cột môn mình dạy; Đào tạo, sinh viên bị chặn; Admin được |
| Chương trình đào tạo, khóa luận (`curriculum`, `theses`) | 13 | Chỉ Đào tạo, Admin ghi; giáo viên, sinh viên, Tài chính bị chặn; sinh viên đọc được, không xóa được |
| Đơn giá (`financeConfig`) | 4 | Chỉ Tài chính, Admin sửa; sinh viên đọc được |
| Công nợ (`tuition`) | 7 | Tài chính ghi nhận thanh toán; sinh viên không tự ghi đã nộp, không xem công nợ người khác; giáo viên, Đào tạo không xem được; lần ghi bị chặn không đổi số tiền |
| Tạo tài khoản thử | 1 | |

Thử làm hỏng quyền để chắc test bắt được lỗi: tạm sửa `can()` cho sinh viên ghi được tỉ lệ điểm, chương trình đào tạo, khóa luận thì test báo 5 ca FAIL đúng chỗ; khôi phục lại thì đạt.

## 4. Kết quả chạy trên máy (Windows, Node 24.22.1, Python 3.13.1)

| Lệnh | Kết quả |
|---|---|
| `npm run lint` | 0 lỗi, 0 cảnh báo |
| `npm run test:logic` | 270/270 đạt |
| `npm run build` | Đạt |
| `python tests/server/test_module_roles.py` | 37/37 đạt |
| `python tests/server/test_notices.py`, `test_library_books.py` | Đạt |
| `test_shared_scope.py`, `test_profile_lock.py`, `test_activities.py` | Đạt |
| `npm run test:e2e` | 3/3 đạt |

Minh chứng: [test_module_roles.py 37/37 đạt](anh/bo-rules-firestore/1-test-module-roles-dat.png).

## 5. Kết quả trên CI

| Job | Kết quả |
|---|---|
| `test` (lint, test:logic, build; không còn Java, Emulator) | (điền sau khi CI chạy) |
| `server-tests` (đủ 31 tệp `tests/server/test_*`) | (điền sau khi CI chạy) |
| `e2e` (3 ca Playwright luồng chính, [PR135]) | (điền sau khi CI chạy) |

Minh chứng: [4 check của PR137 đạt](anh/bo-rules-firestore/2-ci-pr137-dat.png); [3 bước mới của job `server-tests` đạt](anh/bo-rules-firestore/3-server-tests-buoc-moi.png).

## 6. Cách chạy

```bash
npm run test:logic
python tests/server/test_module_roles.py      # Linux/CI: python3
npm run build && npm run test:e2e
```

## 7. Chưa kiểm chứng

| Mục | Ghi chú |
|---|---|
| Ca riêng của Firestore (token tự khai vai trò, collection không khai báo, `userSecrets`) | Không chuyển sang máy chủ vì máy chủ không có các cơ chế này |

[PR135]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/135
[PR137]: https://github.com/NguyenThanhTung301020/Nhom-5_Studytask/pull/137
Minh chứng: [test_module_roles.py 37/37 đạt](anh/bo-rules-firestore/1-test-module-roles-dat.png).
