// pages/Directory.js – Hồ sơ sinh viên: thông tin liên hệ cho giáo viên và phòng ban
// (Admin đã có Bảng quản trị nên không hiện trang này; không còn tab giáo viên: không ai cần tra danh sách giáo viên ở đây)
import { ROLES } from '../utils/constants.js'

import { studentInScope } from '../utils/scope.js'
import { fetchStudentContacts } from '../utils/firebase.js'
import UserAvatar from '../components/UserAvatar.js'
import ClassImportModal from '../components/ClassImportModal.js'
import { openContact } from '../components/ContactButton.js'
import SortControl, { useSort } from '../components/SortControl.js'
import { personSorts, applySort } from '../utils/sortList.js'
import { downloadText } from '../utils/adminFilter.js'
import { toCSV, excelText } from '../utils/sanitize.js'

const { useState, useMemo, useEffect, createElement: h } = window.React

const today = () => new Date().toISOString().split('T')[0]
const fold = (s) => String(s || '').toLowerCase()
// MSSV nằm trong hồ sơ liên hệ (contacts), không nằm trong tài khoản
const sortsFor = (contacts) => personSorts({ studentId: u => (contacts[u.uid] || {}).studentId || '' }, ['name', 'given', 'studentId', 'class', 'cohort'])

export default function Directory({ allUsers = [], subjects = [], role = 'teacher', user }) {
  const [search, setSearch] = useState('')
  const [limit,  setLimit]  = useState(60)     // hàng nghìn tài khoản: hiện từng đợt, ảnh tải lười (lazy)
  // Email, số điện thoại, mã số… lấy riêng từ máy chủ (giáo viên không đọc được hồ sơ riêng của sinh viên qua danh sách chung)
  const [contacts, setContacts] = useState({})
  const [contactStatus, setContactStatus] = useState('loading')   // loading | ready | error
  useEffect(() => {
    let off = false
    fetchStudentContacts()
      .then(c => { if (!off) { setContacts(c || {}); setContactStatus('ready') } })
      .catch(e => { console.warn('[Hồ sơ SV] liên hệ:', e.message); if (!off) setContactStatus('error') })
    return () => { off = true }
  }, [])

  const sorts = useMemo(() => sortsFor(contacts), [contacts])
  const sort = useSort('ho-so-sv', sorts, 'name')
  const subName = (id) => (subjects.find(s => s.id === id) || {}).name
  const subColor = (id) => (subjects.find(s => s.id === id) || {}).color || '#858796'
  const isAdmin = role === 'admin' || role === 'training' || role === 'finance'   // phòng ban xem toàn bộ
  const canImport = role === 'admin' || role === 'training'   // [D3] mục 14: chỉ Admin và Phòng Đào tạo nhập; giáo viên chỉ xem
  const [importing, setImporting] = useState(false)
  // Giáo viên chỉ xem SV thuộc lớp học phần mình dạy (cùng môn nhưng lớp khác thì không); admin và phòng ban xem tất cả

  const students = useMemo(() => allUsers.filter(u => u.role === 'student' && (isAdmin || studentInScope(user, u))), [allUsers, isAdmin, user])

  const list = applySort(students
    .filter(u => {
      if (!search) return true
      const c = contacts[u.uid] || {}
      const q = fold(search)
      return [u.name, u.username, u.className, u.cohort, c.email, c.phone, c.studentId].some(v => fold(v).includes(q))
    })
  , sorts, sort.key, sort.dir)
  // Phòng ban/Admin xuất danh sách đang xem theo đúng thứ tự đang sắp; giáo viên chỉ xem
  const exportCSV = () => {
    const head = ['STT', 'MSSV', 'Họ tên', 'Tên đăng nhập', 'Lớp', 'Khóa', 'Khoa', 'Ngành', 'Email', 'Số điện thoại']
    const rows = list.map((u, i) => { const c = contacts[u.uid] || {}
      return [i + 1, c.studentId || '', u.name || '', u.username || '', u.className || '', u.cohort || '', c.faculty || '', c.major || '', c.email || '', excelText(c.phone || u.phone)] })
    downloadText(`ho-so-sinh-vien-${new Date().toISOString().slice(0, 10)}.csv`, toCSV([head, ...rows]))
  }

  const card = (u) => {
    const r = ROLES[u.role] || ROLES.student
    const c = contacts[u.uid] || {}
    const phone = c.phone || u.phone
    const expired = u.expiresAt && u.expiresAt < today()
    const subs = (u.subjectIds || []).map(subName).filter(Boolean)
    const none = h('span', { className: 'text-muted fst-italic' }, 'Chưa cập nhật')
    const row = (icon, content) => h('div', { className: 'd-flex gap-2 text-break' },
      h('i', { className: `bi bi-${icon} text-muted flex-shrink-0` }), h('div', { className: 'min-w-0' }, content))
    return h('div', { key: u.uid, className: 'col-12 col-md-6 col-xl-4' },
      h('div', { className: 'card border-0 shadow-sm h-100' },
        h('div', { className: 'card-body' },
          h('div', { className: 'd-flex align-items-center gap-3 mb-3' },
            h(UserAvatar, { name: u.name || u.username, src: u.avatar, size: 52, color: r.color }),
            h('div', { className: 'min-w-0 flex-grow-1' },
              h('div', { className: 'fw-bold text-truncate' }, u.name || '(Chưa đặt tên)'),
              h('div', { className: 'small text-muted text-truncate' }, u.username),
              h('span', { className: `role-badge role-badge-${u.role} mt-1` }, h('i', { className: `bi bi-${r.icon} me-1` }), r.label)
            )
          ),
          h('div', { className: 'dir-info small d-grid gap-1' },
            c.studentId && row('person-badge', `MSSV ${c.studentId}`),
            (u.cohort || u.className) && row('mortarboard', [u.cohort && `Khóa ${u.cohort}`, u.className && `lớp ${u.className}`].filter(Boolean).join(' · ')),
            (c.faculty || c.major) && row('building', [c.faculty, c.major].filter(Boolean).join(' · ')),
            row('telephone', phone || none),
            row('envelope', c.email ? h('a', { href: `mailto:${c.email}`, className: 'text-decoration-none' }, c.email) : none),
            row('book', subs.length ? `${subs.length} môn: ${subs.join(', ')}` : 'Chưa gán môn'),
            u.expiresAt && h('div', { className: expired ? 'text-danger' : 'text-muted' },
              h('i', { className: `bi bi-${expired ? 'exclamation-circle' : 'calendar-check'} me-2` }),
              expired ? `Hết hạn ${new Date(u.expiresAt).toLocaleDateString('vi-VN')}` : `Hiệu lực đến ${new Date(u.expiresAt).toLocaleDateString('vi-VN')}`)
          ),
          role === 'teacher' && h('button', { type: 'button', className: 'btn btn-sm btn-outline-primary mt-2', onClick: () => openContact({ thread: u.uid }) },
            h('i', { className: 'bi bi-chat-dots me-1' }), 'Nhắn riêng'),
          // Chip màu môn học
          subs.length > 0 && h('div', { className: 'd-flex flex-wrap gap-1 mt-2' },
            (u.subjectIds || []).map(id => subName(id) && h('span', { key: id, className: 'dir-sub-chip', style: { backgroundColor: subColor(id) + '22', color: subColor(id) } }, subName(id)))
          )
        )
      )
    )
  }

  return h('div', { className: 'container-fluid py-4' },
    h('div', { className: 'd-flex flex-wrap justify-content-between align-items-center gap-3 mb-4' },
      h('div', null,
        h('h4', { className: 'fw-bold mb-1' }, h('i', { className: 'bi bi-person-vcard me-2', style: { color: 'var(--primary)' } }), 'Hồ sơ sinh viên'),
        h('small', { className: 'text-muted' }, isAdmin ? 'Thông tin liên hệ của sinh viên theo phân quyền' : 'Thông tin liên hệ sinh viên các lớp học phần bạn phụ trách')
      ),
      h('div', { className: 'd-flex flex-wrap align-items-center gap-2' },
        h('div', { className: 'input-group input-group-sm', style: { width: 260 } },
          h('span', { className: 'input-group-text bg-light border-end-0 text-muted' }, h('i', { className: 'bi bi-search' })),
          h('input', { className: 'form-control border-start-0', placeholder: 'Tìm tên, lớp, email, SĐT, MSSV...', value: search, onChange: e => { setSearch(e.target.value); setLimit(60) } })
        ),
        h(SortControl, { options: sorts, value: sort.key, dir: sort.dir, onChange: k => sort.set(k), onToggle: () => sort.toggle() }),
        isAdmin && h('button', { className: 'btn btn-sm btn-outline-success', disabled: !list.length, onClick: exportCSV },
          h('i', { className: 'bi bi-download me-1' }), 'Xuất CSV'),
        // [D3] mục 14: nút nhập danh sách lớp – chỉ Admin và Phòng Đào tạo thấy
        canImport && h('button', { className: 'btn btn-sm btn-outline-secondary', onClick: () => setImporting(true) },
          h('i', { className: 'bi bi-file-earmark-arrow-up me-1' }), 'Nhập danh sách lớp')
      )
    ),
    h('div', { className: 'small text-muted mb-3' }, `${students.length.toLocaleString('vi-VN')} sinh viên`),
    contactStatus === 'error' && h('div', { className: 'alert alert-warning py-2 small' },
      'Chưa tải được email và số điện thoại. Hãy tải lại trang; nếu vẫn lỗi, báo quản trị viên.'),
    importing && h(ClassImportModal, { onClose: () => setImporting(false) }),

    list.length === 0
      ? h('div', { className: 'text-center text-muted py-5' },
          h('i', { className: 'bi bi-people fs-1 d-block mb-2 opacity-25' }),
          h('p', null, search ? 'Không tìm thấy.' : 'Chưa có dữ liệu.'))
      : h(window.React.Fragment, null,
          h('div', { className: 'row g-3' }, list.slice(0, limit).map(card)),
          list.length > limit && h('div', { className: 'text-center mt-3' },
            h('button', { className: 'btn btn-outline-primary btn-sm', onClick: () => setLimit(l => l + 60) },
              `Hiện thêm (còn ${(list.length - limit).toLocaleString('vi-VN')})`)))
  )
}
