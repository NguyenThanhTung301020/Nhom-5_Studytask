// utils/contact.js – Quy tắc trang Liên hệ (thuần logic). Máy chủ (studytask_api.py: can_contact, own_box) áp cùng quy tắc
// và là nơi quyết định quyền; ở đây chỉ để ẩn/hiện nút và chọn sẵn nơi nhận.

export const UNIT_BOXES = ['admin', 'training', 'finance']
export const BOX_INFO = {
  admin:    { hint: 'Tài khoản, hồ sơ, lỗi hệ thống',      color: '#e74a3b' },
  training: { hint: 'Điểm, học phần, tốt nghiệp, quy chế', color: '#6f42c1' },
  finance:  { hint: 'Học phí, công nợ',                    color: '#e67e22' },
}

export const ATTACH_EXTS = ['jpg', 'jpeg', 'png', 'gif', 'webp', 'pdf', 'doc', 'docx', 'xls', 'xlsx', 'txt', 'zip']
export const ATTACH_MAX_BYTES = 10 * 1024 * 1024
export const ATTACH_MAX_FILES = 5
export const isImage = (name) => /\.(jpe?g|png|gif|webp)$/i.test(name || '')

// Hộp thư người này đọc và trả lời với tư cách bên nhận; sinh viên không có
export const ownBox = (user) => (UNIT_BOXES.includes(user?.role) ? user.role : user?.role === 'teacher' ? user.uid : null)

// Có hiện nút liên hệ tới loại nơi nhận này không
export function canContactKind(role, to) {
  if (to === 'teacher') return role === 'student'
  if (to === 'admin') return ['student', 'teacher', 'training', 'finance'].includes(role)
  return (to === 'training' || to === 'finance') && (role === 'student' || role === 'teacher')
}

// Chọn thêm tệp: trả về danh sách mới và lý do loại tệp (nếu có)
export function addFiles(current, picked) {
  const files = [...current]
  let error = ''
  for (const f of picked) {
    const ext = f.name.split('.').pop().toLowerCase()
    if (!ATTACH_EXTS.includes(ext)) error = `“${f.name}”: định dạng không được hỗ trợ.`
    else if (!f.size || f.size > ATTACH_MAX_BYTES) error = `“${f.name}”: tệp rỗng hoặc quá 10MB.`
    else if (files.length >= ATTACH_MAX_FILES) error = `Mỗi tin kèm tối đa ${ATTACH_MAX_FILES} tệp.`
    else files.push(f)
  }
  return { files, error }
}

// Nút liên hệ ở trang khác → nơi nhận cần mở. boxes: danh sách máy chủ trả (GET /api/chat/boxes)
export function resolveIntent(intent, boxes) {
  if (!intent || !(intent.box || intent.to)) return { box: null, notice: '' }
  let found
  if (intent.box) found = boxes.find(b => b.box === intent.box)
  else if (intent.to === 'teacher') {
    found = boxes.find(b => b.kind === 'teacher' && b.canSend && b.subjectIds.some(s => String(s) === String(intent.subjectId)))
  } else found = boxes.find(b => b.box === intent.to)
  if (found) return { box: found.box, notice: '' }
  return { box: null, notice: intent.to === 'teacher'
    ? 'Môn này chưa có giảng viên được phân công cho bạn. Bạn có thể gửi cho Phòng Đào tạo.'
    : 'Không tìm thấy nơi nhận này.' }
}
