// pages/Transcript.js – Bảng điểm toàn khóa của sinh viên: mỗi học phần một dòng (học phần | điểm), nhóm theo học kỳ.
// Điểm thành phần và tỉ lệ tính từ cùng dữ liệu với điểm tổng kết: màn hình rộng hiện thành cột ngay trên dòng,
// màn hình nhỏ (< 992px) bấm "Điểm thành phần" để mở bảng phụ.
// useTranscript dùng chung cho trang Hồ sơ và Xét tốt nghiệp để số tín chỉ tích lũy, GPA ở mọi nơi trùng nhau.
import ContactButton from '../components/ContactButton.js'
import { isFirebaseReady, loadSharedData } from '../utils/firebase.js'
import { listDocuments } from '../utils/store.js'
import { load } from '../utils/helpers.js'
import { buildTranscript } from '../utils/transcript.js'
import { loadGradeEvents } from '../utils/gradeEvents.js'
import { pickProgram } from '../utils/graduationAudit.js'
import { COMPONENTS, COMPONENT_LABEL } from '../utils/grading.js'

const { useState, useEffect, useMemo, createElement: h } = window.React

// Tải điểm của chính sinh viên (máy chủ chỉ trả phần grades của người đang đăng nhập) và quy chế điểm → bảng điểm
export function useTranscript(user, subjects = [], enrolledIds = []) {
  const [data, setData] = useState(null)       // { cells, policies, columns, quizzes, homeworks, subjects, events }
  const [error, setError] = useState(null)
  const uid = user?.uid || user?.id
  useEffect(() => {
    if (!uid) return
    let alive = true
    ;(async () => {
      try {
        const fb = isFirebaseReady()
        const shared = fb ? ((await loadSharedData()) || {}) : { grades: load('st_grades', {}) }
        const [ps, cs, events] = await Promise.all([listDocuments('gradingPolicies').catch(() => []), listDocuments('gradingColumns').catch(() => []),
          loadGradeEvents(uid, { self: true })])
        if (alive) setData({ events, cells: shared.grades?.[uid] || {}, quizzes: shared.quizzes || [], homeworks: shared.homeworks || [],
          subjects: shared.subjects?.length ? shared.subjects : null,
          policies: Object.fromEntries(ps.map(p => [String(p.id), p])), columns: Object.fromEntries(cs.map(c => [String(c.id), c])) })
      } catch (e) { if (alive) setError(e?.message || String(e)) }
    })()
    return () => { alive = false }
  }, [uid])
  const key = enrolledIds.join(',')
  const transcript = useMemo(() => data && buildTranscript({ ...data, subjects: data.subjects || subjects, enrolledIds }),
    [data, subjects, key])     // eslint-disable-line react-hooks/exhaustive-deps
  return { transcript, error, loading: !data && !error }
}

const STATUS = {
  'dat':          { text: 'Đạt',          cls: 'text-success' },
  'chua-dat':     { text: 'Chưa đạt',     cls: 'text-danger' },
  'dang-hoc':     { text: 'Đang học',     cls: 'text-primary' },
  'chua-co-diem': { text: 'Chưa có điểm', cls: 'text-muted' },
}
const fmt = (v) => v == null ? '' : v.toFixed(1).replace('.', ',')
const part = (v) => v == null ? 'Chưa có' : fmt(Number(v))

// Điểm thành phần của một học phần: thành phần | tỉ lệ | điểm
function Breakdown({ detail }) {
  if (detail.guided) return h('div', { className: 'small text-muted' }, 'Học phần hướng dẫn: điểm tổng kết là điểm giảng viên hướng dẫn đánh giá, không chia thành phần.')
  const { parts, practice } = detail
  const rows = parts.map(p => h('tr', { key: p.key }, h('td', null, p.label), h('td', { className: 'text-end' }, `${p.weight}%`), h('td', { className: 'text-end fw-semibold' }, part(p.score))))
  return h('div', { style: { maxWidth: 520 } },
    h('table', { className: 'table table-sm mb-1' },
      h('thead', null, h('tr', null, h('th', null, 'Thành phần'), h('th', { className: 'text-end' }, 'Tỉ lệ'), h('th', { className: 'text-end' }, 'Điểm'))),
      h('tbody', null, rows)),
    practice && h('div', { className: 'small text-muted' },
      `Các thành phần trên là phần lý thuyết (${practice.theoryCredits} TC); điểm thực hành (${practice.practiceCredits} TC): ${part(practice.score)}. Điểm môn tính theo số tín chỉ hai phần.`))
}

// Màn hình rộng: bốn cột thành phần nằm ngay trên dòng học phần
const WIDE = 'd-none d-lg-table-cell text-center'
function partCells(detail) {
  if (detail?.guided) return h('td', { className: WIDE + ' text-muted', colSpan: COMPONENTS.length }, 'Học phần hướng dẫn: không chia thành phần')
  return COMPONENTS.map(k => {
    const p = detail?.parts.find(x => x.key === k)
    return h('td', { key: k, className: WIDE },
      p ? [h('div', { key: 's', className: p.score == null ? 'text-muted' : 'fs-5 fw-semibold' }, part(p.score)),
        h('div', { key: 'w', className: 'small text-muted' }, `${p.weight}%`)]
        : h('span', { className: 'text-muted' }, '—'))
  })
}

function Stat({ icon, color, label, value, note }) {
  return h('div', { className: 'col-6 col-md-3' },
    h('div', { className: 'card border-0 shadow-sm h-100' },
      h('div', { className: 'card-body py-3' },
        h('div', { className: 'small text-muted' }, h('i', { className: `bi bi-${icon} me-1 text-${color}` }), label),
        h('div', { className: `fs-4 fw-bold text-${color}` }, value),
        note && h('div', { className: 'small text-muted' }, note))))
}

export default function Transcript({ user, profile, subjects = [], mySubjects = [] }) {
  const enrolled = useMemo(() => mySubjects.map(s => s.id), [mySubjects])
  const { transcript: t, error, loading } = useTranscript(user, subjects, enrolled)
  const [open, setOpen] = useState({})
  const [shownParts, setShownParts] = useState({})
  const [requiredCredits, setRequired] = useState(0)
  useEffect(() => {
    listDocuments('curriculum').then(ps => setRequired(Number(pickProgram(ps, profile?.major)?.totalCredits) || 0)).catch(() => {})
  }, [profile?.major])

  if (error) return h('div', { className: 'container-fluid p-4' }, h('div', { className: 'alert alert-danger' }, 'Không tải được bảng điểm: ', error))
  if (loading) return h('div', { className: 'container-fluid p-4 text-muted' }, h('span', { className: 'spinner-border spinner-border-sm me-2' }), 'Đang tải bảng điểm…')

  const terms = t.terms.slice().reverse()        // học kỳ mới nhất lên đầu
  return h('div', { className: 'container-fluid p-3 p-md-4' },
    h('h4', { className: 'fw-bold mb-1' }, h('i', { className: 'bi bi-card-checklist me-2 text-primary' }), 'Bảng điểm'),
    h('p', { className: 'text-muted small mb-3' }, 'Điểm thành phần, tỉ lệ và điểm tổng kết từng học phần theo học kỳ.'),
    h('div', { className: 'mb-3' }, h(ContactButton, { role: user.role, to: 'training', label: 'Hỏi Phòng Đào tạo về bảng điểm', text: 'Về bảng điểm của tôi: ' })),
    h('div', { className: 'row g-3 mb-3' },
      h(Stat, { icon: 'award', color: 'success', label: 'Tín chỉ tích lũy', value: t.earnedCredits, note: requiredCredits ? `trên ${requiredCredits} TC của chương trình` : 'học phần đã đạt' }),
      h(Stat, { icon: 'graph-up', color: 'primary', label: 'GPA tích lũy (hệ 4)', value: t.gpa ?? '—', note: 'các học phần đã đạt' }),
      h(Stat, { icon: 'hourglass-split', color: 'info', label: 'Tín chỉ đang học', value: t.inProgressCredits, note: 'chưa có điểm tổng kết' }),
      h(Stat, { icon: 'exclamation-triangle', color: t.failed.length ? 'danger' : 'secondary', label: 'Học phần chưa đạt', value: t.failed.length, note: t.failed.join(', ') || 'không có' })),
    !t.rows.length && h('div', { className: 'alert alert-secondary' }, 'Chưa có học phần nào trong bảng điểm.'),
    terms.map((term, i) => {
      const shown = open[term.key] ?? i < 2           // mặc định mở 2 học kỳ gần nhất
      return h('div', { key: term.key, className: 'card border-0 shadow-sm mb-3' },
        h('button', { className: 'card-header bg-transparent border-0 d-flex flex-wrap align-items-center gap-2 text-start w-100 py-3',
          onClick: () => setOpen(o => ({ ...o, [term.key]: !shown })), 'aria-expanded': shown },
          h('i', { className: `bi bi-chevron-${shown ? 'down' : 'right'} text-muted` }),
          h('span', { className: 'fw-bold' }, term.label),
          h('span', { className: 'ms-auto small text-muted' }, `${term.rows.length} học phần · đạt ${term.credits} TC`, term.gpa ? ` · GPA học kỳ ${term.gpa}` : '')),
        shown && h('div', { className: 'table-responsive' },
          h('table', { className: 'table table-hover align-middle mb-0' },
            h('thead', null, h('tr', null,
              h('th', { className: 'ps-3' }, 'Học phần'),
              COMPONENTS.map(k => h('th', { key: k, className: WIDE, style: { width: '12%' } }, COMPONENT_LABEL[k])),
              h('th', { className: 'text-end pe-3', style: { width: 150 } }, h('span', { className: 'd-lg-none' }, 'Điểm'), h('span', { className: 'd-none d-lg-inline' }, 'Tổng kết')))),
            h('tbody', null, term.rows.map(r => {
              const st = STATUS[r.status]
              const expanded = !!shownParts[r.id]
              const row = h('tr', { key: r.id },
                h('td', { className: 'ps-3' },
                  h('div', { className: 'fw-semibold fs-6' }, r.name),
                  h('div', { className: 'small text-muted' }, `${r.code} · ${r.credits} TC`),
                  r.detail?.practice && h('div', { className: 'small text-muted d-none d-lg-block' },
                    `Thực hành (${r.detail.practice.practiceCredits} TC): ${part(r.detail.practice.score)} · các cột bên là phần lý thuyết (${r.detail.practice.theoryCredits} TC)`),
                  r.detail && h('button', { type: 'button', className: 'btn btn-link btn-sm p-0 me-3 d-lg-none', 'aria-expanded': expanded,
                    onClick: () => setShownParts(o => ({ ...o, [r.id]: !expanded })) },
                    h('i', { className: `bi bi-chevron-${expanded ? 'down' : 'right'} me-1` }), 'Điểm thành phần'),
                  h(ContactButton, { role: user.role, to: 'teacher', subjectId: r.id, label: 'Hỏi giảng viên', className: 'btn btn-link btn-sm p-0',
                    text: `Về điểm môn ${r.name} (${r.code})${r.final != null ? `, điểm tổng kết ${fmt(r.final)}` : ''}: ` })),
                partCells(r.detail),
                h('td', { className: 'text-end pe-3' },
                  r.final != null
                    ? h('div', null, h('span', { className: `fs-5 fw-bold ${st.cls}` }, fmt(r.final)), h('span', { className: 'badge bg-light text-dark border ms-2' }, r.letter))
                    : h('span', { className: `small ${st.cls}` }, st.text),
                  r.status === 'chua-dat' && h('div', { className: 'small text-danger' }, 'Chưa đạt – cần học lại')))
              return expanded && r.detail
                ? [row, h('tr', { key: r.id + '-parts', className: 'd-lg-none' }, h('td', { colSpan: 2, className: 'ps-3 bg-light' }, h(Breakdown, { detail: r.detail })))]
                : row
            })))))
    }))
}
