// utils/sessionUser.js – Dựng đối tượng người dùng của phiên từ tài khoản (/api/auth/me, /api/auth/login) và hồ sơ user/{uid}.
// Dùng chung cho app.js (mở lại trang) và components/Login.js (vừa đăng nhập). Trước đây mỗi nơi tự dựng: bản ở Login.js thiếu
// postScopes và ghi đè lên bản đủ, nên giáo viên được phân công đăng tin phải tải lại trang mới thấy nút (biên bản 45).
export function sessionUser(account, profile) {
  return {
    uid:        account.uid,
    username:   account.username,
    name:       profile?.name  || account.username,
    role:       profile?.role  || 'student',
    subjectIds: profile?.subjectIds !== undefined ? profile.subjectIds : null,   // null = xem tất cả môn
    sections:   profile?.sections,                 // giáo viên: lớp học phần đang dạy [{ classId, subjectId }]
    postScopes: profile?.postScopes,               // giáo viên được phân công đăng tin, biểu mẫu (utils/notices.js)
    classId:    profile?.classId,                  // sinh viên: lớp
    className:  profile?.className,
    avatar:     profile?.avatar || '',
  }
}
