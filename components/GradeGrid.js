// components/GradeGrid.js – Bảng nhập điểm cả lớp: mỗi hàng một sinh viên, mỗi cột một đầu điểm
//   Tab/Enter/mũi tên để nhập liên tục, dán nhiều ô từ Excel, cột điểm môn tính ngay theo quy chế.
//   Việc ghi điểm do GradeBook làm (setGrade + nút Lưu điểm), component này chỉ hiển thị và thu nhận thao tác.
import { parseCell, parsePaste, pastePlan, nextCell } from '../utils/gradeGrid.js'

const { useState, useRef, createElement: h } = window.React

const scoreColor = (s) => s == null ? '#858796' : s >= 8 ? '#1cc88a' : s >= 6.5 ? '#e67e22' : s >= 5 ? '#f6c23e' : '#e74a3b'

// Ô nhập: giữ chữ đang gõ cho tới khi rời ô (gõ "8." không bị mất dấu chấm), rồi mới kiểm tra và ghi
function Cell({ value, bad, title, inputRef, onCommit, onKeyDown, onPaste, label }) {
  const [draft, setDraft] = useState(null)
  const shown = draft ?? (value == null ? '' : String(value))
  return h('input', {
    ref: inputRef, type: 'text', inputMode: 'decimal', autoComplete: 'off', 'aria-label': label,
    className: `form-control form-control-sm text-center grade-cell${bad ? ' is-invalid' : ''}`, title: bad ? title : undefined,
    value: shown,
    onFocus: e => e.target.select(),
    onChange: e => setDraft(e.target.value),
    onBlur: () => { if (draft !== null) { onCommit(draft); setDraft(null) } },
    onKeyDown: e => {
      if (e.key === 'Enter' || e.key === 'ArrowUp' || e.key === 'ArrowDown') {
        if (draft !== null) { onCommit(draft); setDraft(null) }
        onKeyDown(e)
      }
    },
    onPaste,
  })
}

// props: students, columns (utils/gradeGrid.gridColumns), getValue(uid, col), setValue(uid, col, value|''),
//        subjectAvg(uid) → { score, final }, nameOf(student)
export default function GradeGrid({ students, columns, getValue, setValue, subjectAvg }) {
  const refs = useRef({})
  const [bad, setBad] = useState({})            // { 'row:col': 'lỗi' }
  const [notice, setNotice] = useState(null)    // thông báo sau khi dán

  const mark = (row, col, error) => setBad(b => { const n = { ...b }; if (error) n[`${row}:${col}`] = error; else delete n[`${row}:${col}`]; return n })
  const commit = (row, col, text) => {
    const p = parseCell(text, columns[col])
    if (!p.ok) { mark(row, col, p.error); return }
    mark(row, col, null)
    setValue(students[row].uid, columns[col], p.value)
  }
  const focusCell = (pos) => { const el = refs.current[`${pos.row}:${pos.col}`]; if (el) el.focus() }
  const onKeyDown = (row, col) => (e) => {
    const to = nextCell({ row, col }, e.key, e.shiftKey, students.length, columns.length)
    if (to) { e.preventDefault(); focusCell(to) }
    else if (e.key === 'Enter') e.preventDefault()
  }
  const onPaste = (row, col) => (e) => {
    const matrix = parsePaste(e.clipboardData?.getData('text') || '')
    if (matrix.length === 1 && matrix[0].length === 1) return       // dán một ô: để trình duyệt dán như thường
    e.preventDefault()
    const plan = pastePlan(matrix, row, col, columns, students.length)
    plan.edits.forEach(ed => { setValue(students[ed.row].uid, columns[ed.col], ed.value); mark(ed.row, ed.col, null) })
    plan.rejected.forEach(r => mark(r.row, r.col, r.error))
    setNotice({ ok: plan.edits.length, bad: plan.rejected.length, clipped: plan.clipped })
  }

  return h('div', null,
    h('div', { className: 'small text-muted mb-2' }, h('i', { className: 'bi bi-keyboard me-1' }),
      'Nhập liên tục: Tab sang ô phải, Enter xuống ô dưới, mũi tên lên/xuống. Có thể dán một vùng ô copy từ Excel (bắt đầu từ ô đang chọn). Ô trống = xóa điểm. Bấm "Lưu điểm" để lưu cả lớp.'),
    notice && h('div', { className: `alert alert-${notice.bad ? 'warning' : 'success'} small py-2` },
      `Đã dán ${notice.ok} ô`, notice.bad ? `, ${notice.bad} ô bị bỏ qua (không phải số hoặc ngoài khoảng cho phép – ô đỏ)` : '', notice.clipped ? '; phần vượt ngoài bảng không được dán' : '', '.'),
    h('div', { className: 'table-responsive grade-grid-wrap' },
      h('table', { className: 'table table-sm table-bordered align-middle mb-0 grade-grid' },
        h('thead', null, h('tr', null,
          h('th', { className: 'grade-grid-name small text-muted' }, `Sinh viên (${students.length})`),
          columns.map(c => h('th', { key: c.id, className: 'small text-center' },
            h('div', { className: 'fw-semibold' }, c.label), h('div', { className: 'text-muted fw-normal', style: { fontSize: '0.7rem' } }, c.sub))),
          h('th', { className: 'small text-center' }, 'Điểm môn')
        )),
        h('tbody', null, students.map((s, row) => {
          const avg = subjectAvg(s.uid)
          return h('tr', { key: s.uid },
            h('td', { className: 'grade-grid-name' }, h('div', { className: 'fw-semibold small' }, s.name || s.username), h('div', { className: 'text-muted', style: { fontSize: '0.7rem' } }, s.username)),
            columns.map((c, col) => h('td', { key: c.id, className: 'p-1' },
              h(Cell, { value: getValue(s.uid, c), bad: !!bad[`${row}:${col}`], title: bad[`${row}:${col}`], label: `${s.name || s.username} – ${c.label}`,
                inputRef: el => { refs.current[`${row}:${col}`] = el }, onCommit: t => commit(row, col, t), onKeyDown: onKeyDown(row, col), onPaste: onPaste(row, col) }))),
            h('td', { className: 'text-center fw-bold small', style: { color: scoreColor(avg.score) } },
              avg.score == null ? '—' : avg.score.toFixed(1), avg.score != null && !avg.final && h('span', { className: 'text-muted fw-normal', title: 'Chưa đủ điểm – tạm tính' }, '*')))
        }))
      )
    ),
    h('div', { className: 'small text-muted mt-2' }, '* Tạm tính (chưa đủ thành phần điểm).')
  )
}
