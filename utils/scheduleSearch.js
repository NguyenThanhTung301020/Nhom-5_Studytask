// utils/scheduleSearch.js – Tìm theo từ khóa trong thời khóa biểu và lịch thi (thuần logic, có test)
import { foldText } from './library.js'
import { DAY_LABELS, CLASS_FORMATS, EXAM_FORMATS, weekdayLabel } from './constants.js'
import { semesterLabel } from './scope.js'

// Các chữ hiện trên thẻ của một tiết học / lịch thi mà người dùng có thể gõ để tìm:
// tên và mã học phần, lớp, phòng, giáo viên/giám thị, hình thức, học kỳ, thứ, ghi chú.
export function scheduleSearchText(item, subject = {}, kind = 'class') {
  const fmt = kind === 'exam' ? EXAM_FORMATS[item.format] : CLASS_FORMATS[item.format || 'offline']
  const day = kind === 'exam' ? (item.date ? weekdayLabel(item.date) : '') : DAY_LABELS[item.day]
  return [subject.name, subject.code, item.className, item.classId, item.room, item.teacher,
    fmt?.label, semesterLabel(subject), day, item.description]
    .filter(v => v != null && v !== '').join(' ')
}

// Mọi từ khóa (cách nhau bằng dấu cách) phải có mặt; không phân biệt hoa thường, bỏ dấu tiếng Việt.
// Từ khóa rỗng thì mọi mục đều khớp.
export function matchesSchedule(item, subject, q, kind = 'class') {
  const words = foldText(q).split(/\s+/).filter(Boolean)
  if (!words.length) return true
  const hay = foldText(scheduleSearchText(item, subject, kind))
  return words.every(w => hay.includes(w))
}
