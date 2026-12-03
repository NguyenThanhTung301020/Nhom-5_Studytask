// utils/dashboard.js – Tính số liệu cho trang Tổng quan theo vai trò (thuần logic, có test trong tests/logic.test.mjs)
import { classOnDate, addDays } from './periods.js'
import { tuitionSummary } from './tuition.js'
import { checkCurriculum } from './curriculum.js'
import { quizDuePassed } from './quizScores.js'

// Các khối hiển thị của từng vai trò (thứ tự = thứ tự trên trang). Khối nào cần dữ liệu ngoài thì Dashboard tự tải,
// và chỉ tải khi vai trò được đọc collection đó (khớp server/studytask_api.py, mục /api/doc).
export const DASH_BLOCKS = {
  student:  ['studyCards', 'todayClasses', 'exams', 'quizTodo', 'tuitionMine', 'graduationMine', 'news', 'shortcuts'],
  teacher:  ['teachCards', 'todayClasses', 'exams', 'openWork', 'subjectNotes', 'news', 'shortcuts'],
  training: ['trainingCards', 'graduationQueue', 'exams', 'curriculumGaps', 'theses', 'news', 'shortcuts'],
  finance:  ['financeCards', 'debtors', 'theses', 'news', 'shortcuts'],
  admin:    ['adminCards', 'graduationQueue', 'financeCards', 'theses', 'news', 'shortcuts'],
}
export const blocksFor = (role) => DASH_BLOCKS[role] || DASH_BLOCKS.student

// Collection mà Dashboard của vai trò này cần đọc thêm
export const collectionsFor = (role) => ({
  student:  ['tuition', 'financeConfig', 'graduationApps'],
  teacher:  [],
  training: ['graduationApps', 'theses', 'curriculum'],
  finance:  ['tuition', 'financeConfig', 'theses'],
  admin:    ['tuition', 'financeConfig', 'graduationApps', 'theses'],
}[role] || [])

const byStart = (a, b) => String(a.start || '').localeCompare(String(b.start || ''))

// Buổi học của một ngày (đúng thứ, trong khoảng học kỳ), xếp theo giờ bắt đầu
export const classesOn = (schedule = [], iso) => schedule.filter(c => classOnDate(c, iso)).sort(byStart)

// Các ngày từ `today` trở đi (n ngày) có buổi học: [{ iso, items }]
export function classesAhead(schedule = [], today, n = 7) {
  return Array.from({ length: n }, (_, i) => addDays(today, i))
    .map(iso => ({ iso, items: classesOn(schedule, iso) })).filter(d => d.items.length)
}

// Lịch thi từ hôm nay đến hôm nay + days ngày, theo thứ tự thời gian
export function examsAhead(exams = [], today, days = 14) {
  const end = addDays(today, days)
  return exams.filter(e => e && e.date && e.date >= today && e.date <= end)
    .sort((a, b) => (a.date + (a.start || '')).localeCompare(b.date + (b.start || '')))
}

const quizState = (q) => q.status || 'active'

// Đề trắc nghiệm đang mở, chưa hết hạn
export const openQuizzes = (quizzes = [], now = new Date()) =>
  quizzes.filter(q => quizState(q) === 'active' && !quizDuePassed(q.dueDate, now))

// Sinh viên: đề đang mở mà mình chưa nộp
export function quizzesToDo(quizzes = [], submissions = [], uid, now = new Date()) {
  const done = new Set(submissions.filter(s => !uid || s.userId === uid).map(s => String(s.quizId)))
  return openQuizzes(quizzes, now).filter(q => !done.has(String(q.id)))
    .sort((a, b) => String(a.dueDate || '9999').localeCompare(String(b.dueDate || '9999')))
}

// Tin: ghim lên trước, rồi mới nhất
export const topNews = (news = [], n = 4) =>
  news.slice().sort((a, b) => (b.pinned ? 1 : 0) - (a.pinned ? 1 : 0) || String(b.date || '').localeCompare(String(a.date || ''))).slice(0, n)

// Phiếu xét tốt nghiệp: đếm theo trạng thái, và danh sách phiếu cần xử lý (mới nộp nhất trước)
export function graduationQueue(apps = []) {
  const count = { submitted: 0, needsFix: 0, approved: 0, rejected: 0 }
  apps.forEach(a => { if (a.status in count) count[a.status]++ })
  const pending = apps.filter(a => a.status === 'submitted')
    .sort((a, b) => String(b.submittedAt || '').localeCompare(String(a.submittedAt || '')))
  return { total: apps.length, count, pending }
}

// Khóa luận mới công bố trước, rồi theo năm
export const latestTheses = (theses = [], n = 4) =>
  theses.slice().sort((a, b) => String(b.publishedAt || '').localeCompare(String(a.publishedAt || '')) || (b.year || 0) - (a.year || 0)).slice(0, n)

// Chương trình đào tạo còn thiếu: mỗi chương trình → số module chưa đạt, số môn bắt buộc chưa mở
export function curriculumGaps(programs = [], subjects = []) {
  return programs.map(p => {
    const r = checkCurriculum(p, subjects)
    const bad = r.modules.filter(m => !m.ok)
    return { id: p.id, name: p.name || p.id, ok: r.ok, badModules: bad.length, missingCourses: bad.reduce((s, m) => s + m.missing.length, 0), shortageCredits: bad.reduce((s, m) => s + (m.kind === 'required' ? 0 : m.shortage), 0) }
  })
}

// Học phí toàn trường (Tài chính, Admin): tổng phải thu / đã thu / còn nợ, số sinh viên nợ, quá hạn, danh sách nợ nhiều nhất
export function financeOverview(users = [], subjects = [], cfg = {}, accounts = {}, top = 5, today) {
  const rows = users.filter(u => u.role === 'student').map(s => ({ s, sum: tuitionSummary(s, subjects, cfg, accounts[s.uid] || {}, today) }))
  const t = rows.reduce((a, r) => ({ total: a.total + r.sum.total, paid: a.paid + Math.min(r.sum.paid, r.sum.total), debt: a.debt + r.sum.debt }), { total: 0, paid: 0, debt: 0 })
  return {
    students: rows.length, ...t,
    debtors: rows.filter(r => r.sum.debt > 0).length,
    overdue: rows.filter(r => r.sum.status === 'overdue').length,
    configured: !!(cfg.pricePerCredit > 0 && cfg.dueDate),
    top: rows.filter(r => r.sum.debt > 0).sort((a, b) => b.sum.debt - a.sum.debt).slice(0, top),
  }
}

// Số tiền gọn cho ô thống kê hẹp: 7,49 tỷ · 12,5 triệu · 850.000 đ (số đầy đủ để ở chú thích)
export function moneyShort(n) {
  const v = Math.round(Number(n) || 0), a = Math.abs(v)
  const f = (x) => (Math.round(x * 100) / 100).toLocaleString('vi-VN')
  if (a >= 1e9) return f(v / 1e9) + ' tỷ'
  if (a >= 1e6) return f(v / 1e6) + ' triệu'
  return v.toLocaleString('vi-VN') + ' đ'
}
