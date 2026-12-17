// utils/notices.js – Quyền đăng, loại thông báo và kho tệp đính kèm của Tin tức/Biểu mẫu (thuần logic).
// Máy chủ (studytask_api.py: post_scopes, notice_write_ok) áp cùng quy tắc; ở đây chỉ để ẩn/hiện giao diện.
import { matchesText } from './adminFilter.js'

export const SCOPES = { school: 'Thông báo chung', training: 'Đào tạo', finance: 'Tài chính' }
export const UNIT_NAMES = { training: 'Phòng Đào tạo', finance: 'Phòng Tài chính' }

// Loại thông báo trong chuyên mục "Thông báo"
export const NOTICE_TOPICS = {
  khaoSat:  'Khảo sát tổng kết cuối kỳ',
  lamThe:   'Đăng ký làm lại thẻ (sinh viên, thư viện)',
  tamNgung: 'Tạm ngưng phòng thực hành, trung tâm',
}

export const ATTACH_EXTS = ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'jpg', 'jpeg', 'png']
export const ATTACH_MAX_BYTES = 10 * 1024 * 1024
export const ATTACH_MAX_FILES = 5

// Tin, biểu mẫu cũ chưa gắn lĩnh vực được coi là thông báo chung
export const scopeOf = (item) => (Object.prototype.hasOwnProperty.call(SCOPES, item?.scope) ? item.scope : 'school')

// Lĩnh vực người này được đăng. Giáo viên chỉ có khi Admin phân công (user.postScopes).
export function postScopes(user) {
  const role = user?.role
  if (role === 'admin') return Object.keys(SCOPES)
  if (role === 'training' || role === 'finance') return [role]
  if (role === 'teacher') return Object.keys(SCOPES).filter(s => (user.postScopes || []).includes(s))
  return []
}

// Sửa/xóa: Admin mọi mục; phòng mọi mục thuộc lĩnh vực mình; giáo viên được phân công chỉ bài do mình đăng
export function canEditItem(user, item) {
  if (user?.role === 'admin') return true
  if (!postScopes(user).includes(scopeOf(item))) return false
  return user.role !== 'teacher' || item.authorUid === user.uid
}

// Tên đơn vị đăng mà người không phải Admin được ghi (máy chủ bắt buộc đúng tên này)
export const authorLabel = (user) => UNIT_NAMES[user?.role] || user?.name || ''

export function attachmentError(file, count = 0) {
  const ext = String(file?.name || '').split('.').pop().toLowerCase()
  if (count >= ATTACH_MAX_FILES) return `Mỗi tin đính kèm tối đa ${ATTACH_MAX_FILES} tệp.`
  if (!ATTACH_EXTS.includes(ext)) return 'Chỉ nhận tệp PDF, Word, Excel, JPG, PNG.'
  if (file.size > ATTACH_MAX_BYTES) return 'Mỗi tệp tối đa 10 MB.'
  return ''
}

// Ô tìm ở trang Tin tức: tìm theo tiêu đề, nội dung, đơn vị đăng, loại thông báo, tên tệp đính kèm, ngày (dd/mm/yyyy).
// Không phân biệt dấu, hoa thường; nhiều từ thì tin phải chứa đủ các từ.
export function searchNews(news = [], q = '') {
  if (!String(q).trim()) return news
  return news.filter(n => matchesText([n.title, n.content, n.author, NOTICE_TOPICS[n.topic],
    ...(Array.isArray(n.attachments) ? n.attachments.map(a => a?.name) : []),
    n.date ? String(n.date).slice(0, 10).split('-').reverse().join('/') : ''], q))
}

// Kho lưu trữ: mọi tệp đính kèm của các tin, mới nhất trước
export function archiveList(news = [], { q = '', year = '', scope = '' } = {}) {
  const needle = q.trim().toLowerCase()
  return news.flatMap(n => (Array.isArray(n.attachments) ? n.attachments : []).map(a => ({
    url: a.url, name: a.name, newsId: n.id, title: n.title || '', date: String(n.date || ''), scope: scopeOf(n),
  })))
    .filter(x => (!year || x.date.startsWith(year)) && (!scope || x.scope === scope)
      && (!needle || `${x.name} ${x.title}`.toLowerCase().includes(needle)))
    .sort((a, b) => b.date.localeCompare(a.date))
}
