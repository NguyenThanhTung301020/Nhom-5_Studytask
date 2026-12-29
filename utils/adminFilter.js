// utils/adminFilter.js – Tìm kiếm, lọc và trích xuất CSV cho các mục của trang quản trị (thuần logic)
import { foldText } from './library.js'
import { ROLES } from './constants.js'
import { toCSV, excelText } from './sanitize.js'

const today = (d = new Date()) => d.toISOString().split('T')[0]
export const isExpiredUser = (u, now = today()) => !!u.expiresAt && u.expiresAt < now

// Mọi từ khóa (cách nhau bằng dấu cách) phải xuất hiện trong chuỗi; không phân biệt hoa thường, bỏ dấu tiếng Việt
export function matchesText(fields, q) {
  const words = foldText(q).split(/\s+/).filter(Boolean)
  if (!words.length) return true
  const hay = foldText(fields.filter(v => v != null).join(' '))
  return words.every(w => hay.includes(w))
}

export const ROLE_FILTERS = [['all', 'Tất cả'], ['student', 'Sinh viên'], ['teacher', 'Giáo viên'], ['staff', 'Phòng ban'], ['admin', 'Quản trị']]
export const STATUS_FILTERS = [['all', 'Mọi trạng thái'], ['active', 'Còn hạn'], ['expired', 'Quá hạn'], ['unassigned', 'Chưa phân môn']]

const roleOk = (u, role) => role === 'all' || !role || (role === 'staff' ? ['training', 'finance'].includes(u.role) : u.role === role)
const statusOk = (u, st, now) => st === 'all' || !st
  || (st === 'expired' ? isExpiredUser(u, now) : st === 'active' ? !isExpiredUser(u, now) : !(u.subjectIds || []).length)

// Lớp của tài khoản (một số tài khoản nhập từ danh sách lớp chỉ có classId)
export const classOf = (u) => String(u.className || u.classId || '').trim()
export const NO_CLASS = '__none'
const sameText = (a, b) => a.localeCompare(b, 'vi', { numeric: true, sensitivity: 'base' })

// Các lớp đang có trong danh sách tài khoản kèm số tài khoản mỗi lớp: [[tên lớp, số lượng], ...], sắp theo tên lớp
export function classOptions(users) {
  const count = new Map()     // khóa không phân biệt hoa thường → [tên hiển thị (gặp đầu tiên), số lượng]
  for (const u of users) {
    const c = classOf(u); if (!c) continue
    const k = c.toLocaleUpperCase('vi'), e = count.get(k)
    count.set(k, e ? [e[0], e[1] + 1] : [c, 1])
  }
  return [...count.values()].sort((a, b) => sameText(a[0], b[0]))
}

const classOk = (u, cls) => cls === 'all' || !cls || (cls === NO_CLASS ? !classOf(u) : sameText(classOf(u), cls) === 0)

// users: danh sách tài khoản; filter: { q, role: all|student|teacher|staff|admin, status: all|active|expired|unassigned, cls: all|__none|tên lớp }
export function filterUsers(users, { q = '', role = 'all', status = 'all', cls = 'all' } = {}, now = today()) {
  return users.filter(u => roleOk(u, role) && statusOk(u, status, now) && classOk(u, cls)
    && matchesText([u.name, u.username, u.email, u.phone, classOf(u), u.studentId, ROLES[u.role]?.label], q))
}

// Danh sách một lớp: sắp theo MSSV (không có MSSV thì theo tên đăng nhập) như danh sách lớp in ra
export const sortByStudentId = (users) => [...users].sort((a, b) =>
  String(a.studentId || a.username || '').localeCompare(String(b.studentId || b.username || ''), 'vi', { numeric: true }))

const subjectName = (subjects, id) => subjects.find(s => s.id === id)?.name || String(id)

// CSV người dùng đã lọc (không có mật khẩu hay mã nhạy cảm). Cột "Học phần" liệt kê tên các học phần được phân.
export function usersToCSV(users, subjects = [], now = today()) {
  const head = ['Họ tên', 'Tên đăng nhập', 'Vai trò', 'MSSV', 'Lớp', 'Khóa', 'Email', 'Số điện thoại', 'Số học phần', 'Học phần', 'Hết hạn', 'Trạng thái']
  const rows = users.map(u => [u.name || '', u.username || '', ROLES[u.role]?.label || u.role || '', u.studentId || '', classOf(u), u.cohort || '', u.email || '', excelText(u.phone),
    (u.subjectIds || []).length, (u.subjectIds || []).map(id => subjectName(subjects, id)).join('; '),
    u.expiresAt || '', isExpiredUser(u, now) ? 'Quá hạn' : 'Còn hạn'])
  return toCSV([head, ...rows])
}

// subjects: học phần; filter: { q, khoa: 'all' | tên khoa, term: 'all' | `${namHoc}|${ky}` }
export function filterSubjects(subjects, { q = '', khoa = 'all', term = 'all' } = {}) {
  return subjects.filter(s => (khoa === 'all' || !khoa || s.khoa === khoa)
    && (term === 'all' || !term || `${s.namHoc || ''}|${s.ky || ''}` === term)
    && matchesText([s.code, s.name, s.khoa, s.namHoc, s.ky], q))
}

// teachers: số giáo viên mỗi học phần → { [subjectId]: n } (do giao diện tính từ danh sách tài khoản)
export function subjectsToCSV(subjects, teachersOf = {}) {
  const head = ['Mã học phần', 'Tên học phần', 'Số tín chỉ', 'Khoa', 'Năm học', 'Học kỳ', 'Trạng thái', 'Số giáo viên']
  return toCSV([head, ...subjects.map(s => [s.code || '', s.name || '', s.credits ?? '', s.khoa || '', s.namHoc || '', s.ky || '', s.trangThai || '', teachersOf[s.id] || 0])])
}

// Tải CSV (có BOM để Excel đọc đúng tiếng Việt) – chỉ chạy trong trình duyệt
export function downloadText(filename, csv) {
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' }))
  a.download = filename; a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}
