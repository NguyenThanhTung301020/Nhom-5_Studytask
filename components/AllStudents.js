// components/AllStudents.js – Quản lý lớp học: mặc định hiện toàn bộ sinh viên; lọc theo lớp/khóa khi cần
import { studentInScope } from '../utils/scope.js'
import { matchesText, downloadText } from '../utils/adminFilter.js'
import { personSorts, applySort } from '../utils/sortList.js'
import { toCSV, excelText } from '../utils/sanitize.js'
import SortControl, { useSort } from './SortControl.js'
import { fetchStudentContacts } from '../utils/firebase.js'
import UserAvatar from './UserAvatar.js'

const { useState, useEffect, useMemo, createElement: h } = window.React

const classOf = (u) => u.classId || u.className || ''
const SORT_KEYS = ['class', 'studentId', 'given', 'name', 'cohort', 'subjects']
// MSSV nằm trong hồ sơ liên hệ (contacts), không nằm trong tài khoản
const sortsFor = (contacts) => personSorts({ className: classOf, studentId: u => (contacts[u.uid] || {}).studentId || '' }, SORT_KEYS)

export default function AllStudents({ user, allUsers = [], subjects = [] }) {
  const [q, setQ] = useState('')
  const [cls, setCls] = useState('')        // '' = tất cả lớp
  const [cohort, setCohort] = useState('')  // '' = tất cả khóa
  const [limit, setLimit] = useState(60)
  const [openUid, setOpenUid] = useState(null)
  const [contacts, setContacts] = useState({})
  const sorts = useMemo(() => sortsFor(contacts), [contacts])
  const sort = useSort('quan-ly-lop', sorts, 'class')
  useEffect(() => {
    let off = false
    fetchStudentContacts().then(c => { if (!off) setContacts(c || {}) }).catch(e => console.warn('[Quản lý lớp] liên hệ:', e.message))
    return () => { off = true }
  }, [])

  const students = useMemo(() => allUsers.filter(u => u.role === 'student' && studentInScope(user, u)), [allUsers, user])
  const classes = useMemo(() => [...new Set(students.map(classOf).filter(Boolean))].sort(), [students])
  const cohorts = useMemo(() => [...new Set(students.map(u => u.cohort).filter(Boolean))].sort(), [students])
  const found = useMemo(() => students
    .filter(u => (!cls || classOf(u) === cls) && (!cohort || u.cohort === cohort))
    .filter(u => { const c = contacts[u.uid] || {}; return matchesText([u.name, u.username, classOf(u), u.cohort, c.studentId, c.email, c.phone, c.faculty, c.major], q) }),
  [students, cls, cohort, q, contacts])
  const shown = useMemo(() => applySort(found, sorts, sort.key, sort.dir), [found, sorts, sort.key, sort.dir])
  const subName = (id) => (subjects.find(x => x.id === id) || {}).name
  const filtered = !!(q || cls || cohort)
  // Xuất đúng danh sách đang xem, theo thứ tự đang sắp (ví dụ một lớp theo MSSV)
  const exportCSV = () => {
    const head = ['STT', 'MSSV', 'Họ tên', 'Tên đăng nhập', 'Lớp', 'Khóa', 'Khoa', 'Ngành', 'Email', 'Số điện thoại', 'Số học phần']
    const rows = shown.map((u, i) => { const c = contacts[u.uid] || {}
      return [i + 1, c.studentId || '', u.name || '', u.username || '', classOf(u), u.cohort || '', c.faculty || '', c.major || '', c.email || '', excelText(c.phone || u.phone), (u.subjectIds || []).length] })
    const tag = [cls && 'lop-' + cls, cohort && 'khoa-' + cohort].filter(Boolean).join('-').replace(/[^\w.-]+/g, '_')
    downloadText(`sinh-vien${tag ? '-' + tag : ''}-${new Date().toISOString().slice(0, 10)}.csv`, toCSV([head, ...rows]))
  }

  return h('div', { className: 'card border-0 shadow-sm' },
    h('div', { className: 'd-flex flex-wrap align-items-center gap-2 p-3 pb-2' },
      h('div', { className: 'input-group input-group-sm', style: { maxWidth: 320 } },
        h('span', { className: 'input-group-text bg-light border-end-0 text-muted' }, h('i', { className: 'bi bi-search' })),
        h('input', { className: 'form-control border-start-0', type: 'search', 'aria-label': 'Tìm sinh viên', placeholder: 'Tìm tên, MSSV, lớp, email, SĐT…', value: q, onChange: e => { setQ(e.target.value); setLimit(60) } })),
      h('select', { className: 'form-select form-select-sm', style: { width: 'auto' }, 'aria-label': 'Lọc theo lớp', value: cls, onChange: e => { setCls(e.target.value); setLimit(60) } },
        h('option', { value: '' }, `Tất cả lớp (${classes.length})`), classes.map(c => h('option', { key: c, value: c }, c))),
      h('select', { className: 'form-select form-select-sm', style: { width: 'auto' }, 'aria-label': 'Lọc theo khóa', value: cohort, onChange: e => { setCohort(e.target.value); setLimit(60) } },
        h('option', { value: '' }, `Tất cả khóa (${cohorts.length})`), cohorts.map(c => h('option', { key: c, value: c }, `Khóa ${c}`))),
      filtered && h('button', { className: 'btn btn-sm btn-link', onClick: () => { setQ(''); setCls(''); setCohort(''); setLimit(60) } }, 'Xóa lọc'),
      h(SortControl, { options: sorts, value: sort.key, dir: sort.dir, onChange: k => sort.set(k), onToggle: () => sort.toggle() }),
      h('span', { className: 'small text-muted ms-auto' }, `${found.length.toLocaleString('vi-VN')}/${students.length.toLocaleString('vi-VN')} sinh viên`),
      h('button', { className: 'btn btn-sm btn-outline-success', disabled: !shown.length, onClick: exportCSV },
        h('i', { className: 'bi bi-download me-1' }), 'Xuất CSV (đã lọc)')),
    h('div', { className: 'table-responsive' },
      h('table', { className: 'table table-hover align-middle mb-0 report-table' },
        h('thead', null, h('tr', null, h('th', null, 'Sinh viên'), h('th', null, 'Lớp'), h('th', null, 'Khóa'), h('th', { className: 'text-center' }, 'Số môn'))),
        h('tbody', null,
          found.length === 0 && h('tr', null, h('td', { colSpan: 4, className: 'text-center text-muted py-4' }, 'Không tìm thấy sinh viên phù hợp.')),
          shown.slice(0, limit).flatMap(u => {
            const c = contacts[u.uid] || {}
            const open = openUid === u.uid
            const phone = c.phone || u.phone
            const main = h('tr', { key: u.uid, className: 'cursor-pointer', onClick: () => setOpenUid(open ? null : u.uid) },
              h('td', null, h('div', { className: 'd-flex align-items-center gap-2' },
                h('i', { className: `bi bi-chevron-${open ? 'down' : 'right'} text-muted flex-shrink-0` }),
                h(UserAvatar, { name: u.name, src: u.avatar, size: 34 }),
                h('div', { className: 'min-w-0' },
                  h('div', { className: 'fw-semibold text-truncate' }, u.name || u.username),
                  h('div', { className: 'small text-muted text-truncate' }, c.studentId ? `MSSV ${c.studentId}` : u.username),
                  (phone || c.email) && h('div', { className: 'small text-muted text-truncate' }, [phone && `SĐT ${phone}`, c.email].filter(Boolean).join(' · ')))) ),
              h('td', null, classOf(u) || '—'),
              h('td', null, u.cohort || '—'),
              h('td', { className: 'text-center' }, (u.subjectIds || []).length))
            if (!open) return [main]
            const detail = h('tr', { key: u.uid + ':detail', className: 'table-light' }, h('td', { colSpan: 4, className: 'small' },
              h('div', { className: 'row g-3 py-1' },
                h('div', { className: 'col-12 col-md-5' },
                  h('div', { className: 'fw-semibold mb-1' }, 'Thông tin'),
                  h('div', null, h('i', { className: 'bi bi-person-badge me-1 text-muted' }), c.studentId ? `MSSV ${c.studentId}` : 'MSSV: chưa cập nhật'),
                  (c.faculty || c.major) && h('div', null, h('i', { className: 'bi bi-building me-1 text-muted' }), [...new Set([c.faculty, c.major].filter(Boolean))].join(' · ')),
                  h('div', null, h('i', { className: 'bi bi-telephone me-1 text-muted' }), phone || 'Chưa cập nhật'),
                  h('div', { className: 'text-break' }, h('i', { className: 'bi bi-envelope me-1 text-muted' }), c.email ? h('a', { href: `mailto:${c.email}` }, c.email) : 'Chưa cập nhật')),
                h('div', { className: 'col-12 col-md-7' },
                  h('div', { className: 'fw-semibold mb-1' }, `Học phần được gán (${(u.subjectIds || []).length})`),
                  (u.subjectIds || []).length === 0 ? h('div', { className: 'text-muted' }, 'Chưa gán môn')
                    : h('div', { className: 'd-flex flex-wrap gap-1' }, (u.subjectIds || []).map(id => subName(id) && h('span', { key: id, className: 'badge bg-light text-dark border' }, subName(id))))))))
            return [main, detail]
          })))),
    found.length > limit && h('div', { className: 'text-center p-2' },
      h('button', { className: 'btn btn-outline-primary btn-sm', onClick: () => setLimit(l => l + 60) }, `Hiện thêm (còn ${(found.length - limit).toLocaleString('vi-VN')})`)))
}
