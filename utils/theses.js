// utils/theses.js – Thành viên của một khóa luận (một đề tài có 1–3 sinh viên)
export const MAX_MEMBERS = 3                                  // khớp THESIS_MEMBERS_MAX của máy chủ

// Khóa luận cũ chỉ có studentUid/studentName/studentId thì coi là nhóm một người
export const thesisMembers = (t = {}) =>
  (Array.isArray(t.members) && t.members.length ? t.members
    : t.studentName || t.studentUid ? [{ uid: t.studentUid || '', studentId: t.studentId || '', name: t.studentName || '' }] : [])

export const thesisNames = (t) => thesisMembers(t).map(m => m.name).join(', ')

export const isThesisMember = (t, uid) => !!uid && thesisMembers(t).some(m => m.uid === uid)

// Đã hoàn thành (đã bảo vệ): có ngày bảo vệ không sau hôm nay; không ghi ngày thì tính theo năm đã qua. Khớp thesis_completed ở máy chủ.
export const isThesisCompleted = (t = {}, today) =>
  t.defenseDate ? String(t.defenseDate) <= today : Number(t.year) > 0 && Number(t.year) < Number(today.slice(0, 4))

// Các trường lưu xuống: người đầu tiên đồng thời là studentUid/studentName/studentId (dữ liệu và mã cũ vẫn đọc được)
export const memberFields = (members) => ({
  members, studentUid: members[0]?.uid || '', studentName: members[0]?.name || '', studentId: members[0]?.studentId || '',
})
