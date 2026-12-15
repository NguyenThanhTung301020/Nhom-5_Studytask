// pages/Dashboard.js – Trang tổng quan theo vai trò (sinh viên, giáo viên, Đào tạo, Tài chính, Admin)
//   Mỗi vai trò chỉ thấy khối mà vai trò đó được đọc (xem DASH_BLOCKS trong utils/dashboard.js).
//   Dữ liệu chung (môn, lịch, deadline, tin tức…) do app.js truyền vào; học phí, phiếu tốt nghiệp, khóa luận, CTĐT
//   được tải thêm qua /api/doc và lỗi của collection nào chỉ báo trong khối dùng collection đó.
import { HW_TYPES, PRIORITY_CLASS, PRIORITY_LABEL, ROLES, DAY_LABELS, NEWS_CATEGORIES, GRAD_STATUS } from '../utils/constants.js'
import { isOverdue, getDaysUntil, formatDate, compareTodo } from '../utils/helpers.js'
import { getDocument, listDocuments, errorText } from '../utils/store.js'
import { DEFAULT_FINANCE_CONFIG, tuitionSummary, tuitionReminder, formatVND, STATUS_INFO } from '../utils/tuition.js'
import { todayIso, tkbDay } from '../utils/periods.js'
import { thesisNames } from '../utils/theses.js'
import {
  blocksFor, collectionsFor, classesOn, classesAhead, examsAhead, openQuizzes, quizzesToDo, topNews,
  graduationQueue, latestTheses, curriculumGaps, financeOverview, moneyShort,
} from '../utils/dashboard.js'

const { createElement: h, Fragment, useState, useEffect, useMemo } = window.React

// ── Thành phần nhỏ dùng chung ──
const Panel = ({ title, icon, color = 'var(--primary)', action, onAction, children, col = 'col-12 col-lg-6' }) =>
  h('div', { className: col, style: { minWidth: 0 } },
    h('div', { className: 'card border-0 shadow-sm h-100' },
      h('div', { className: 'card-header bg-transparent border-0 d-flex justify-content-between align-items-center gap-2 pt-3 pb-2' },
        h('h6', { className: 'fw-bold mb-0 text-truncate' }, h('i', { className: `bi bi-${icon} me-2`, style: { color } }), title),
        action && h('button', { className: 'btn btn-sm btn-outline-primary flex-shrink-0', onClick: onAction }, action)),
      h('div', { className: 'card-body p-0' }, children)))

const Empty = ({ icon = 'check-all', text }) =>
  h('div', { className: 'text-center text-muted py-4 px-3 small' }, h('i', { className: `bi bi-${icon} fs-3 d-block mb-1 text-success` }), text)

const Loading = () => h('div', { className: 'text-center py-4' }, h('div', { className: 'spinner-border spinner-border-sm text-primary' }))
const Problem = ({ text }) => h('div', { className: 'alert alert-warning small m-3 py-2' }, h('i', { className: 'bi bi-exclamation-triangle-fill me-2' }), text)

const Item = ({ icon, color, title, sub, right, rightClass = 'text-muted', onClick }) =>
  h('div', { className: 'list-group-item border-0 py-2 px-3 d-flex align-items-center gap-3', style: { cursor: onClick ? 'pointer' : 'default' }, onClick },
    icon && h('div', { className: 'hw-mini-icon flex-shrink-0', style: { backgroundColor: (color || '#4e73df') + '1f', color: color || '#4e73df', width: 32, height: 32 } }, h('i', { className: `bi bi-${icon}` })),
    h('div', { className: 'flex-grow-1 overflow-hidden' },
      h('div', { className: 'fw-semibold small text-truncate' }, title),
      sub && h('small', { className: 'text-muted d-block text-truncate' }, sub)),
    right && h('small', { className: `flex-shrink-0 text-end ${rightClass}` }, right))

const Tile = ({ label, value, full, color = 'primary', icon, hint, onClick }) =>
  h('div', { className: 'col-6 col-lg-3', style: { minWidth: 0 } },
    h('div', { className: 'stat-card card border-0 shadow-sm h-100', style: { cursor: 'pointer' }, onClick, title: hint, role: 'button', 'aria-label': `${label}: ${full || value}` },
      h('div', { className: 'card-body' },
        h('div', { className: 'd-flex align-items-center justify-content-between gap-2' },
          h('div', { style: { minWidth: 0 } },
            h('div', { className: 'stat-label' }, label),
            h('div', { className: `stat-value text-${color} text-truncate`, title: full, style: full ? { fontSize: 'clamp(1rem, 4.6vw, 1.5rem)' } : undefined }, value)),
          h('div', { className: `stat-icon bg-${color}-light flex-shrink-0` }, h('i', { className: `bi bi-${icon} text-${color}` }))),
        hint && h('div', { className: `stat-nav-hint text-${color}` }, h('i', { className: 'bi bi-arrow-right-circle me-1' }), hint))))

const dayText = (days) => days < 0 ? `Quá ${-days} ngày` : days === 0 ? 'Hôm nay' : days === 1 ? 'Ngày mai' : `${days} ngày nữa`
const dayClass = (days) => days <= 0 ? 'text-danger fw-bold' : days <= 2 ? 'text-warning fw-semibold' : 'text-muted'
const dayWord = (iso, today) => iso === today ? 'Hôm nay' : `${DAY_LABELS[tkbDay(iso)]} ${formatDate(iso).slice(0, 5)}`

// ── Tải thêm dữ liệu theo vai trò ──
// Học phí: sinh viên chỉ đọc tài liệu của chính mình; Tài chính / Admin đọc tất cả.
function useRemote(role, uid) {
  const [state, setState] = useState({ data: {}, err: {}, done: {} })
  useEffect(() => {
    let alive = true
    const cols = collectionsFor(role)
    const put = (col, key, v) => alive && setState(s => ({ ...s, [key]: { ...s[key], [col]: v } }))
    cols.forEach(col => {
      const job = col === 'financeConfig' ? getDocument(col, 'current')
        : (col === 'tuition' || col === 'graduationApps') && role === 'student' ? getDocument(col, uid)
        : listDocuments(col)
      job.then(v => { put(col, 'data', v); put(col, 'done', true) })
         .catch(e => { put(col, 'err', errorText(e)); put(col, 'done', true) })
    })
    return () => { alive = false }
  }, [role, uid])
  return state
}

export default function Dashboard({ user, subjects, allSubjects, deadlines, homeworks, schedule = [], exams = [], quizzes = [], submissions = [],
  news = [], allUsers = [], chatUnread = 0, onNavigate, hidden = [] }) {
  const role = user?.role || 'student'
  const uid = user?.uid || user?.id
  const today = todayIso()
  const go = (pg, p = {}) => () => onNavigate(pg, p)
  const remote = useRemote(role, uid)
  const blocks = blocksFor(role)
  const cfg = useMemo(() => ({ ...DEFAULT_FINANCE_CONFIG, ...(remote.data.financeConfig || {}) }), [remote.data.financeConfig])
  const subjectOf = (id) => (allSubjects || subjects).find(s => s.id === id) || {}
  const subjectName = (id) => subjectOf(id).name || '—'
  const ready = (cols) => cols.every(c => remote.done[c])
  const errOf = (cols) => cols.map(c => remote.err[c]).find(Boolean)
  // Khối cần dữ liệu tải thêm: đang tải → vòng quay; lỗi → báo; xong → vẽ nội dung
  const withData = (cols, render) => errOf(cols) ? h(Problem, { text: errOf(cols) }) : !ready(cols) ? h(Loading) : render()

  const isStudent = role === 'student', isTeacher = role === 'teacher'
  const showStudy = isStudent || isTeacher       // deadline và bài tập chỉ có ở sinh viên, giáo viên (Admin dùng trang Thống kê)

  // ── Số liệu dùng chung ──
  const classToday = useMemo(() => classesOn(schedule, today), [schedule, today])
  const classWeek  = useMemo(() => classesAhead(schedule, today, 7), [schedule, today])
  const examList   = useMemo(() => examsAhead(exams, today, 14), [exams, today])
  const openQz     = useMemo(() => openQuizzes(quizzes), [quizzes])
  const todoQz     = useMemo(() => quizzesToDo(quizzes, submissions, uid), [quizzes, submissions, uid])
  const newsTop    = useMemo(() => topNews(news, 4), [news])

  const completed   = deadlines.filter((d) => d.status === 'completed').length
  const overdueList = deadlines.filter(isOverdue)
  const inProgress  = deadlines.filter((d) => d.status === 'in_progress').length
  const total       = deadlines.length
  const completePct = total ? Math.round((completed / total) * 100) : 0
  const hwTotal     = homeworks.length
  const hwDone      = homeworks.filter((hw) => hw.status === 'completed').length
  const hwOverdue   = homeworks.filter((hw) => hw.status !== 'completed' && getDaysUntil(hw.dueDate) < 0)
  const hwPct       = hwTotal ? Math.round((hwDone / hwTotal) * 100) : 0
  // Câu tóm tắt đếm toàn bộ; các khối bên dưới chỉ hiện vài mục đầu
  const upcomingAll = deadlines.filter((d) => d.status !== 'completed' && !isOverdue(d)).sort(compareTodo)
  const upcoming    = upcomingAll.slice(0, 5)
  const hwTodo      = homeworks.filter((hw) => hw.status !== 'completed').sort(compareTodo)
  const urgentHw    = hwTodo.slice(0, 4)

  const grad  = useMemo(() => graduationQueue(Array.isArray(remote.data.graduationApps) ? remote.data.graduationApps : []), [remote.data.graduationApps])
  const fin   = useMemo(() => financeOverview(allUsers, allSubjects || subjects, cfg, Array.isArray(remote.data.tuition) ? Object.fromEntries(remote.data.tuition.map(d => [d.id, d])) : {}),
    [allUsers, allSubjects, subjects, cfg, remote.data.tuition])
  const gaps  = useMemo(() => curriculumGaps(Array.isArray(remote.data.curriculum) ? remote.data.curriculum : [], allSubjects || subjects), [remote.data.curriculum, allSubjects, subjects])
  const byRole = useMemo(() => allUsers.reduce((m, u) => ({ ...m, [u.role]: (m[u.role] || 0) + 1 }), {}), [allUsers])
  const gapCount = gaps.filter(g => !g.ok).length
  const myTuition = useMemo(() => isStudent && ready(['tuition', 'financeConfig']) && !errOf(['tuition', 'financeConfig'])
    ? tuitionSummary(user, allSubjects || subjects, cfg, remote.data.tuition || {}) : null,
  // eslint-disable-next-line react-hooks/exhaustive-deps
  [isStudent, user, allSubjects, subjects, cfg, remote.done, remote.err, remote.data.tuition])

  // ── Các khối ──
  const B = {}

  B.studyCards = () => h(Fragment, null,
    h('div', { className: 'row g-3 mb-4' },
      h(Panel, { col: 'col-12', title: 'Tiến độ bài tập và deadline', icon: 'journal-check' },
        h('div', { className: 'p-3 pt-0' },
          h('div', { className: 'row g-3' },
            h('div', { className: 'col-12 col-md-6' },
              h('div', { className: 'd-flex justify-content-between mb-1' }, h('small', { className: 'text-muted' }, `${hwDone}/${hwTotal} bài tập`), h('small', { className: 'fw-bold', style: { color: 'var(--primary)' } }, `${hwPct}%`)),
              h('div', { className: 'progress mb-2', style: { height: 10 } }, h('div', { className: 'progress-bar', style: { width: `${hwPct}%`, backgroundColor: 'var(--primary)' } })),
              h('div', { className: 'd-flex gap-3 flex-wrap' }, Object.entries(HW_TYPES).map(([k, v]) => h('div', { key: k, className: 'hw-mini-stat' },
                h('div', { className: 'hw-mini-icon', style: { backgroundColor: v.bg, color: v.color } }, h('i', { className: `bi bi-${v.icon}` })),
                h('div', null, h('div', { className: 'small fw-semibold' }, v.label),
                  h('div', { className: 'text-muted', style: { fontSize: '0.75rem' } }, `${homeworks.filter((x) => x.type === k && x.status === 'completed').length}/${homeworks.filter((x) => x.type === k).length}`))))),
              hwOverdue.length > 0 && h('div', { className: 'alert alert-danger py-2 px-3 mt-3 mb-0 small d-flex align-items-center gap-2' },
                h('i', { className: 'bi bi-exclamation-triangle-fill flex-shrink-0' }), `${hwOverdue.length} bài tập quá hạn!`,
                h('button', { className: 'btn btn-link btn-sm text-danger p-0 ms-auto', onClick: go('subjects') }, 'Xem ngay'))),
            h('div', { className: 'col-12 col-md-6' },
              h('div', { className: 'd-flex justify-content-between mb-1' }, h('small', { className: 'text-muted' }, 'Deadline'), h('small', { className: 'text-muted' }, `${completed}/${total} (${completePct}%)`)),
              h('div', { className: 'progress mb-2', style: { height: 10 } }, h('div', { className: 'progress-bar bg-success', style: { width: `${completePct}%` } })),
              h('div', { className: 'd-flex flex-wrap gap-3' },
                h('span', { className: 'small', style: { cursor: 'pointer' }, onClick: go('deadlines', { status: 'completed' }) }, h('span', { className: 'badge bg-success me-1' }, completed), 'Hoàn thành'),
                h('span', { className: 'small', style: { cursor: 'pointer' }, onClick: go('deadlines', { status: 'in_progress' }) }, h('span', { className: 'badge bg-primary me-1' }, inProgress), 'Đang làm'),
                h('span', { className: 'small', style: { cursor: 'pointer' }, onClick: go('deadlines', { overdue: true }) }, h('span', { className: 'badge bg-danger me-1' }, overdueList.length), 'Quá hạn'))))))))

  B.teachCards = () => h('div', { className: 'row g-3 mb-4' },
    h(Tile, { label: 'Môn phụ trách', value: subjects.length, color: 'primary', icon: 'book', hint: 'Xem môn học', onClick: go('subjects') }),
    h(Tile, { label: 'Buổi dạy hôm nay', value: classToday.length, color: 'info', icon: 'calendar-week', hint: 'Xem lịch', onClick: go('schedule') }),
    h(Tile, { label: 'Trắc nghiệm đang mở', value: openQz.length, color: 'warning', icon: 'patch-question', hint: 'Quản lý đề', onClick: go('quiz') }),
    h(Tile, { label: 'Deadline quá hạn', value: overdueList.length, color: 'danger', icon: 'exclamation-triangle', hint: 'Xem deadline', onClick: go('deadlines', { overdue: true }) }))

  B.trainingCards = () => h('div', { className: 'row g-3 mb-4' },
    h(Tile, { label: 'Môn đang mở', value: subjects.length, color: 'primary', icon: 'book', hint: 'Xem môn học', onClick: go('subjects') }),
    h(Tile, { label: 'Phiếu chờ duyệt', value: remote.err.graduationApps ? '—' : ready(['graduationApps']) ? grad.count.submitted : '…', color: 'warning', icon: 'mortarboard', hint: 'Xét tốt nghiệp', onClick: go('graduation') }),
    h(Tile, { label: 'Lịch thi 14 ngày', value: examList.length, color: 'info', icon: 'clipboard-check', hint: 'Xem lịch thi', onClick: go('schedule') }),
    h(Tile, { label: 'CTĐT chưa đạt', value: remote.err.curriculum ? '—' : ready(['curriculum']) ? gapCount : '…', color: 'danger', icon: 'diagram-3', hint: 'Chương trình ĐT', onClick: go('curriculum') }))

  B.adminCards = () => h('div', { className: 'row g-3 mb-4' },
    h(Tile, { label: 'Sinh viên', value: byRole.student || 0, color: 'success', icon: 'person-circle', hint: 'Quản trị tài khoản', onClick: go('admin') }),
    h(Tile, { label: 'Giáo viên', value: byRole.teacher || 0, color: 'primary', icon: 'person-workspace', hint: 'Quản trị tài khoản', onClick: go('admin') }),
    h(Tile, { label: 'Phòng ban', value: (byRole.training || 0) + (byRole.finance || 0) + (byRole.admin || 0), color: 'info', icon: 'building-gear', hint: 'Quản trị tài khoản', onClick: go('admin') }),
    h(Tile, { label: 'Môn học', value: (allSubjects || subjects).length, color: 'warning', icon: 'book', hint: 'Xem môn học', onClick: go('subjects') }))

  B.financeCards = () => h('div', { className: 'row g-3 mb-4' },
    !errOf(['tuition', 'financeConfig']) && ready(['tuition', 'financeConfig']) && !fin.configured &&
      h('div', { className: 'col-12' }, h('div', { className: 'alert alert-warning small py-2 mb-0' }, h('i', { className: 'bi bi-exclamation-triangle-fill me-2' }),
        'Chưa đặt đơn giá hoặc hạn nộp học phí nên số liệu bên dưới chưa chính xác.',
        role === 'finance' || role === 'admin' ? h('button', { className: 'btn btn-link btn-sm p-0 ms-2', onClick: go('tuition') }, 'Đặt ngay') : null)),
    errOf(['tuition', 'financeConfig']) && h('div', { className: 'col-12' }, h(Problem, { text: 'Không tải được học phí: ' + errOf(['tuition', 'financeConfig']) })),
    (() => { const ok = ready(['tuition', 'financeConfig']) && !errOf(['tuition', 'financeConfig']); const v = (x) => ok ? x : '…'
      return [
        h(Tile, { key: 'a', label: 'Phải thu', full: formatVND(fin.total), value: v(moneyShort(fin.total)), color: 'primary', icon: 'cash-coin', hint: 'Trang Học phí', onClick: go('tuition') }),
        h(Tile, { key: 'b', label: 'Đã thu', full: formatVND(fin.paid), value: v(moneyShort(fin.paid)), color: 'success', icon: 'check-circle', hint: 'Trang Học phí', onClick: go('tuition') }),
        h(Tile, { key: 'c', label: 'Còn nợ', full: formatVND(fin.debt), value: v(moneyShort(fin.debt)), color: 'danger', icon: 'wallet2', hint: `${v(fin.debtors)} sinh viên còn nợ`, onClick: go('tuition') }),
        h(Tile, { key: 'd', label: 'Quá hạn', value: v(fin.overdue), color: 'warning', icon: 'exclamation-triangle', hint: 'Sinh viên quá hạn', onClick: go('tuition') }),
      ] })())

  B.todayClasses = () => h(Panel, { title: isTeacher ? 'Lịch dạy 7 ngày tới' : 'Lịch học 7 ngày tới', icon: 'calendar-week', color: '#4e73df', action: 'Xem lịch', onAction: go('schedule') },
    classWeek.length === 0 ? h(Empty, { text: 'Không có buổi học nào trong 7 ngày tới.' })
      : h('div', { className: 'list-group list-group-flush' }, classWeek.slice(0, 2).flatMap(d => [
          h('div', { key: d.iso, className: 'px-3 pt-2 small fw-bold text-muted' }, dayWord(d.iso, today)),
          ...d.items.map(c => h(Item, { key: d.iso + c.id, icon: 'clock', color: subjectOf(c.subjectId).color, title: subjectName(c.subjectId),
            sub: [c.room, c.className || c.classId].filter(Boolean).join(' · '), right: `${c.start || ''}${c.end ? '–' + c.end : ''}`, onClick: go('schedule') })),
        ]).concat(classWeek.length > 2 ? [h('div', { key: 'more', className: 'px-3 py-2 small text-muted' }, `và ${classWeek.length - 2} ngày khác có lịch…`)] : [])))

  B.exams = () => h(Panel, { title: role === 'student' ? 'Lịch thi 14 ngày tới' : 'Lịch thi / coi thi 14 ngày tới', icon: 'clipboard-check', color: '#e67e22', action: 'Xem lịch thi', onAction: go('schedule') },
    examList.length === 0 ? h(Empty, { text: 'Không có kỳ thi nào trong 14 ngày tới.' })
      : h('div', { className: 'list-group list-group-flush' }, examList.slice(0, 5).map(e => {
          const days = getDaysUntil(e.date)
          return h(Item, { key: e.id, icon: 'clipboard-check', color: '#e67e22', title: subjectName(e.subjectId),
            sub: `${formatDate(e.date)}${e.start ? ' · ' + e.start : ''}${e.room ? ' · ' + e.room : ''}`, right: dayText(days), rightClass: dayClass(days), onClick: go('schedule') })
        })))

  B.quizTodo = () => h(Panel, { title: 'Trắc nghiệm cần làm', icon: 'patch-question', color: '#e67e22', action: 'Làm bài', onAction: go('quiz') },
    todoQz.length === 0 ? h(Empty, { text: 'Bạn đã làm hết các đề đang mở.' })
      : h('div', { className: 'list-group list-group-flush' }, todoQz.slice(0, 4).map(q => {
          const days = q.dueDate ? getDaysUntil(q.dueDate) : null
          return h(Item, { key: q.id, icon: 'patch-question', color: '#e67e22', title: q.title, sub: subjectName(q.subjectId),
            right: days == null ? 'Không hạn' : dayText(days), rightClass: days == null ? 'text-muted' : dayClass(days), onClick: go('quiz') })
        })))

  B.openWork = () => h(Panel, { title: 'Bài tập và trắc nghiệm đang mở', icon: 'journal-text', action: 'Môn học', onAction: go('subjects') },
    (() => {
      const hw = homeworks.filter(x => x.dueDate && getDaysUntil(x.dueDate) >= 0).sort((a, b) => a.dueDate.localeCompare(b.dueDate)).slice(0, 3)
      const qz = openQz.slice(0, 3)
      if (!hw.length && !qz.length) return h(Empty, { text: 'Không có bài tập hay đề trắc nghiệm nào đang mở.' })
      return h('div', { className: 'list-group list-group-flush' },
        hw.map(x => h(Item, { key: 'h' + x.id, icon: (HW_TYPES[x.type] || HW_TYPES.assign).icon, color: (HW_TYPES[x.type] || HW_TYPES.assign).color, title: x.title, sub: subjectName(x.subjectId), right: dayText(getDaysUntil(x.dueDate)), rightClass: dayClass(getDaysUntil(x.dueDate)), onClick: go('subjects') })),
        qz.map(q => h(Item, { key: 'q' + q.id, icon: 'patch-question', color: '#e67e22', title: q.title, sub: subjectName(q.subjectId), right: q.dueDate ? dayText(getDaysUntil(q.dueDate)) : 'Không hạn', onClick: go('quiz') })))
    })())

  B.subjectNotes = () => {
    const notes = subjects.filter(s => s.note && s.note.trim())
    return h(Panel, { title: 'Thông báo môn học', icon: 'megaphone-fill', color: '#1cc88a', action: 'Môn học', onAction: go('subjects') },
      notes.length === 0 ? h(Empty, { text: 'Chưa có thông báo nào ở các môn của bạn.' })
        : h('div', { className: 'list-group list-group-flush' }, notes.slice(0, 4).map(s => h(Item, { key: s.id, icon: 'megaphone-fill', color: '#1cc88a', title: s.name, sub: s.note, onClick: go('subjects') }))))
  }

  B.tuitionMine = () => h(Panel, { title: 'Học phí của bạn', icon: 'cash-coin', color: '#e67e22', action: 'Chi tiết', onAction: go('tuition') },
    withData(['tuition', 'financeConfig'], () => {
      if (!myTuition || myTuition.status === 'unset') return h(Empty, { icon: 'hourglass', text: 'Phòng Tài chính chưa công bố đơn giá học phí.' })
      const st = STATUS_INFO[myTuition.status], rem = tuitionReminder(myTuition, cfg)
      return h('div', { className: 'p-3 pt-0' },
        h('div', { className: 'd-flex justify-content-between align-items-center mb-2' },
          h('span', { className: 'badge', style: { backgroundColor: st.color } }, st.label), h('small', { className: 'text-muted' }, cfg.semester)),
        h('div', { className: 'row g-2 small' },
          h('div', { className: 'col-4' }, h('div', { className: 'text-muted' }, 'Phải nộp'), h('div', { className: 'fw-bold' }, formatVND(myTuition.total))),
          h('div', { className: 'col-4' }, h('div', { className: 'text-muted' }, 'Đã nộp'), h('div', { className: 'fw-bold text-success' }, formatVND(myTuition.paid))),
          h('div', { className: 'col-4' }, h('div', { className: 'text-muted' }, 'Còn nợ'), h('div', { className: 'fw-bold text-danger' }, formatVND(myTuition.debt)))),
        cfg.dueDate && h('div', { className: 'small text-muted mt-2' }, 'Hạn nộp: ', formatDate(cfg.dueDate)),
        rem && h('div', { className: `alert alert-${rem.level === 'overdue' ? 'danger' : 'warning'} py-2 px-3 small mt-2 mb-0` }, rem.text))
    }))

  B.graduationMine = () => h(Panel, { title: 'Xét tốt nghiệp', icon: 'mortarboard', color: '#4e73df', action: 'Mở', onAction: go('graduation') },
    withData(['graduationApps'], () => {
      const a = remote.data.graduationApps || null
      if (!a) return h(Empty, { icon: 'file-earmark-plus', text: 'Bạn chưa nộp phiếu xét tốt nghiệp.' })
      const st = GRAD_STATUS[a.status] || { label: a.status, color: '#858796', icon: 'question-circle' }
      return h('div', { className: 'p-3 pt-0' },
        h('span', { className: 'badge', style: { backgroundColor: st.color } }, h('i', { className: `bi bi-${st.icon} me-1` }), st.label),
        a.round && h('div', { className: 'small text-muted mt-2' }, 'Đợt xét: ', a.round),
        a.review && h('div', { className: 'small mt-2' }, h('strong', null, 'Ý kiến Phòng Đào tạo: '), a.review))
    }))

  B.graduationQueue = () => h(Panel, { title: 'Phiếu xét tốt nghiệp chờ duyệt', icon: 'mortarboard', color: '#4e73df', action: 'Duyệt', onAction: go('graduation') },
    withData(['graduationApps'], () => grad.total === 0 ? h(Empty, { icon: 'inbox', text: 'Chưa có phiếu nào.' }) : h(Fragment, null,
      h('div', { className: 'd-flex flex-wrap gap-2 px-3 pb-2' }, Object.entries(GRAD_STATUS).map(([k, v]) =>
        h('span', { key: k, className: 'badge', style: { backgroundColor: v.color } }, `${v.label}: ${grad.count[k]}`))),
      grad.pending.length === 0 ? h(Empty, { text: 'Không còn phiếu nào chờ duyệt.' }) : h('div', { className: 'list-group list-group-flush' }, grad.pending.slice(0, 4).map(a =>
        h(Item, { key: a.id, icon: 'person-badge', color: '#4e73df', title: a.name || a.studentId || a.id, sub: [a.studentId, a.major, a.round].filter(Boolean).join(' · '), onClick: go('graduation') }))))))

  B.curriculumGaps = () => h(Panel, { title: 'Chương trình đào tạo', icon: 'diagram-3', color: '#6f42c1', action: 'Kiểm tra', onAction: go('curriculum') },
    withData(['curriculum'], () => gaps.length === 0 ? h(Empty, { icon: 'inbox', text: 'Chưa có chương trình đào tạo nào.' })
      : h('div', { className: 'list-group list-group-flush' }, gaps.slice(0, 4).map(g => h(Item, { key: g.id, icon: g.ok ? 'check-circle-fill' : 'exclamation-triangle-fill', color: g.ok ? '#1cc88a' : '#e74a3b', title: g.name,
        sub: g.ok ? 'Đủ môn bắt buộc' : `${g.badModules} module chưa đạt · thiếu ${g.missingCourses} môn bắt buộc${g.shortageCredits ? ' · thiếu ' + g.shortageCredits + ' TC tự chọn' : ''}`, onClick: go('curriculum') })))))

  B.debtors = () => h(Panel, { title: 'Sinh viên còn nợ học phí', icon: 'wallet2', color: '#e74a3b', action: 'Học phí', onAction: go('tuition') },
    withData(['tuition', 'financeConfig'], () => fin.top.length === 0 ? h(Empty, { text: fin.configured ? 'Không có sinh viên nào còn nợ.' : 'Chưa có số liệu vì chưa đặt đơn giá hoặc hạn nộp.' })
      : h('div', { className: 'list-group list-group-flush' }, fin.top.map(({ s, sum }) => h(Item, { key: s.uid, icon: 'person', color: '#e74a3b', title: s.name || s.username,
        sub: STATUS_INFO[sum.status].label, right: formatVND(sum.debt), rightClass: 'text-danger fw-semibold', onClick: go('tuition') })))))

  B.theses = () => h(Panel, { title: 'Khóa luận mới công bố', icon: 'journal-richtext', color: '#6f42c1', action: 'Xem tất cả', onAction: go('theses') },
    withData(['theses'], () => {
      const list = latestTheses(Array.isArray(remote.data.theses) ? remote.data.theses : [], 3)
      return list.length === 0 ? h(Empty, { icon: 'inbox', text: 'Chưa có khóa luận nào được công bố.' })
        : h('div', { className: 'list-group list-group-flush' }, list.map(t => h(Item, { key: t.id, icon: 'journal-richtext', color: '#6f42c1', title: t.title, sub: [thesisNames(t), t.year].filter(Boolean).join(' · '), onClick: go('theses') })))
    }))

  B.news = () => h(Panel, { title: 'Tin tức và Thông báo', icon: 'newspaper', color: '#e74a3b', action: 'Xem tin', onAction: go('news') },
    newsTop.length === 0 ? h(Empty, { icon: 'inbox', text: 'Chưa có tin tức nào.' })
      : h('div', { className: 'list-group list-group-flush' }, newsTop.map(n => {
          const c = NEWS_CATEGORIES[n.category] || NEWS_CATEGORIES.khac
          return h(Item, { key: n.id, icon: n.pinned ? 'pin-angle-fill' : c.icon, color: c.color, title: n.title, sub: `${c.label}${n.date ? ' · ' + formatDate(n.date) : ''}`, onClick: go('news') })
        })))

  // Lối tắt: lấy từ các trang vai trò này được vào, kèm số tin nhắn chưa đọc
  const SHORTCUTS = {
    student:  [['quiz', 'patch-question', 'Trắc nghiệm'], ['grading', 'percent', 'Quy chế điểm'], ['library', 'journal-bookmark', 'Thư viện'], ['tools', 'tools', 'Tiện ích'], ['forms', 'file-earmark-ruled', 'Biểu mẫu'], ['theses', 'journal-richtext', 'Khóa luận'], ['profile', 'person-circle', 'Hồ sơ'], ['contact', 'envelope', 'Liên hệ']],
    teacher:  [['reports', 'clipboard-data', 'Quản lý lớp'], ['quiz', 'patch-question', 'Trắc nghiệm'], ['grading', 'percent', 'Quy chế điểm'], ['library', 'journal-bookmark', 'Thư viện'], ['forms', 'file-earmark-ruled', 'Biểu mẫu'], ['directory', 'person-vcard', 'Hồ sơ SV'], ['profile', 'person-circle', 'Hồ sơ'], ['contact', 'envelope', 'Liên hệ']],
    training: [['subjects', 'book', 'Môn học'], ['calendar', 'calendar3', 'Lịch tháng'], ['grading', 'percent', 'Quy chế điểm'], ['curriculum', 'diagram-3', 'Chương trình ĐT'], ['forms', 'file-earmark-ruled', 'Biểu mẫu'], ['directory', 'person-vcard', 'Hồ sơ SV-GV'], ['profile', 'person-circle', 'Hồ sơ'], ['contact', 'envelope', 'Liên hệ']],
    finance:  [['tuition', 'cash-coin', 'Học phí'], ['forms', 'file-earmark-ruled', 'Biểu mẫu'], ['directory', 'person-vcard', 'Hồ sơ SV'], ['profile', 'person-circle', 'Hồ sơ'], ['contact', 'envelope', 'Liên hệ']],
    admin:    [['admin', 'gear-wide-connected', 'Quản trị'], ['reports', 'clipboard-data', 'Quản lý lớp'], ['curriculum', 'diagram-3', 'Chương trình ĐT'], ['tuition', 'cash-coin', 'Học phí'], ['statistics', 'bar-chart', 'Thống kê'], ['forms', 'file-earmark-ruled', 'Biểu mẫu'], ['contact', 'envelope', 'Liên hệ']],   // Admin không còn trang Hồ sơ SV-GV
  }
  B.shortcuts = () => h(Panel, { col: 'col-12', title: 'Lối tắt', icon: 'grid-3x3-gap-fill' },
    h('div', { className: 'd-flex flex-wrap gap-2 p-3 pt-0' }, (SHORTCUTS[role] || []).filter(([pg]) => !hidden.includes(pg)).map(([pg, ic, label]) =>
      h('button', { key: pg, className: 'btn btn-sm btn-outline-secondary', onClick: go(pg) },
        h('i', { className: `bi bi-${ic} me-1` }), label, pg === 'contact' && chatUnread > 0 && h('span', { className: 'badge bg-danger ms-1' }, chatUnread)))))

  const rs = ROLES[role] || ROLES.student
  const isCards = (k) => k.endsWith('Cards')
  const cards = blocks.filter(isCards), panels = blocks.filter(k => !isCards(k))

  return (
    h('div', { className: 'container-fluid py-4' },
      h('div', { className: 'card border-0 shadow-sm p-4 mb-4 dashboard-greeting' },
        h('div', { className: 'd-flex align-items-center justify-content-between flex-wrap gap-3' },
          h('div', { style: { minWidth: 0 } },
            h('h5', { className: 'fw-bold mb-1' }, h('i', { className: `bi bi-${rs.icon} me-2`, style: { color: rs.color } }), 'Tổng quan', user?.name ? ` – ${user.name}` : ''),
            h('div', { className: 'text-muted small' }, `${rs.label} · ${DAY_LABELS[tkbDay(today)]}, ${formatDate(today)}`,
              isStudent && ` · ${upcomingAll.length} deadline sắp tới, ${hwTodo.length} bài tập cần làm${hwOverdue.length ? ` (${hwOverdue.length} quá hạn)` : ''}`)),
          showStudy && isStudent && h('button', { className: 'btn btn-primary', onClick: go('deadlines') }, h('i', { className: 'bi bi-clock-history me-1' }), 'Xem deadline'))),
      cards.map(k => h(Fragment, { key: k }, B[k]())),
      h('div', { className: 'row g-3 mb-4' }, panels.map(k => h(Fragment, { key: k }, B[k]()))),
      showStudy && h('div', { className: 'row g-4' },
        h('div', { className: isTeacher ? 'col-12' : 'col-12 col-lg-7', style: { minWidth: 0 } },
          h('div', { className: 'card border-0 shadow-sm h-100' },
            h('div', { className: 'card-header bg-transparent border-0 d-flex justify-content-between align-items-center pt-3 pb-2' },
              h('h6', { className: 'fw-bold mb-0' }, h('i', { className: 'bi bi-clock-history me-2 text-warning' }), 'Deadline sắp tới'),
              h('button', { className: 'btn btn-sm btn-outline-primary', onClick: go('deadlines') }, 'Xem tất cả')),
            h('div', { className: 'card-body p-0' }, upcoming.length === 0
              ? h(Empty, { text: 'Không có deadline nào sắp tới!' })
              : h('div', { className: 'list-group list-group-flush' }, upcoming.map((d) => {
                  const days = getDaysUntil(d.dueDate)
                  return h('div', { key: d.id, className: 'list-group-item border-0 py-3 px-3' },
                    h('div', { className: 'd-flex justify-content-between align-items-start gap-3' },
                      h('div', { className: 'flex-grow-1', style: { minWidth: 0 } }, h('div', { className: 'fw-semibold text-truncate' }, d.title),
                        h('small', { className: 'text-muted' }, h('i', { className: 'bi bi-book me-1' }), subjectName(d.subjectId))),
                      h('div', { className: 'text-end flex-shrink-0' }, h('span', { className: `badge bg-${PRIORITY_CLASS[d.priority]} d-block mb-1` }, PRIORITY_LABEL[d.priority]),
                        h('small', { className: dayClass(days) }, dayText(days)))))
                }))))),
        isStudent && h('div', { className: 'col-12 col-lg-5', style: { minWidth: 0 } },
          h('div', { className: 'card border-0 shadow-sm h-100' },
            h('div', { className: 'card-header bg-transparent border-0 d-flex justify-content-between align-items-center pt-3 pb-2' },
              h('h6', { className: 'fw-bold mb-0' }, h('i', { className: 'bi bi-journal-text me-2', style: { color: 'var(--primary)' } }), 'Bài tập cần làm'),
              h('button', { className: 'btn btn-sm btn-outline-primary', onClick: go('subjects') }, 'Xem môn học')),
            h('div', { className: 'card-body p-0' }, urgentHw.length === 0
              ? h(Empty, { icon: 'emoji-smile', text: 'Không còn bài tập nào!' })
              : h('div', { className: 'list-group list-group-flush' }, urgentHw.map((hw) => {
                  const days = getDaysUntil(hw.dueDate), t = HW_TYPES[hw.type] || HW_TYPES.assign
                  return h(Item, { key: hw.id, icon: t.icon, color: t.color, title: hw.title, sub: subjectName(hw.subjectId), right: days < 0 ? `Quá ${-days}N` : days === 0 ? 'Hôm nay' : `${days}N`, rightClass: dayClass(days) })
                })))))))
  )
}
