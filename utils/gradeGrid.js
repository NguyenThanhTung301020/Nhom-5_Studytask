// utils/gradeGrid.js – Logic thuần của bảng nhập điểm cả lớp (components/GradeGrid.js)
//   Mỗi hàng một sinh viên, mỗi cột một đầu điểm; nhập liên tục bằng Tab/Enter/mũi tên, dán từ Excel.
//   Mỗi cột trỏ tới đúng cặp (kind, key) mà GradeBook.setGrade đã dùng, nên cách lưu và công thức tính điểm giữ nguyên.

// Các cột của một học phần. `eff` = policy hiệu lực (evaluateStudentSubject(...).eff), guided = môn hướng dẫn.
// Cột: { id, label, sub, kind, key, max, ref? }   max = trần giá trị (10 với điểm; Infinity với số buổi/số lần)
export function gridColumns({ guided = false, quizzes = [], homeworks = [], eff = {}, counted = null }) {
  if (guided) return [{ id: 'ck', label: 'Điểm tổng kết', sub: 'GV hướng dẫn', kind: 'ck', key: null, max: 10 }]
  const w = eff.weights || {}
  const am = eff.attendance || {}
  const cols = []
  quizzes.forEach(q => cols.push({ id: `q:${q.id}`, label: q.title, sub: 'Trắc nghiệm', kind: 'quiz', key: q.id, max: 10, ref: `q:${q.id}` }))
  homeworks.forEach(hw => cols.push({ id: `hw:${hw.id}`, label: hw.title, sub: 'Bài tập', kind: 'hw', key: hw.id, max: 10, ref: `hw:${hw.id}` }))
  if (counted) cols.forEach(c => { if (c.ref) c.counted = counted[c.ref] != null })
  if (am.method === 'ratio') cols.push({ id: 'att.present', label: `Có mặt/${am.sessions || 0}`, sub: 'Chuyên cần', kind: 'attData', key: 'present', max: Number(am.sessions) || Infinity, integer: true })
  else if (am.method === 'penalty') [['unexcused', 'Vắng KP'], ['excused', 'Vắng CP'], ['late', 'Đi muộn']]
    .forEach(([k, l]) => cols.push({ id: 'att.' + k, label: l, sub: 'Chuyên cần', kind: 'attData', key: k, max: Infinity, integer: true }))
  else cols.push({ id: 'att.score', label: 'Điểm danh', sub: 'Chuyên cần', kind: 'attData', key: 'score', max: 10 })
  if (+w.gk > 0) cols.push({ id: 'gk', label: `Giữa kỳ (${w.gk}%)`, sub: 'Điểm thi', kind: 'gk', key: null, max: 10 })
  cols.push({ id: 'ck', label: `Cuối kỳ (${w.ck ?? 0}%)`, sub: 'Điểm thi', kind: 'ck', key: null, max: 10 })
  if (eff.practice?.enabled) cols.push({ id: 'th', label: `Thực hành (${eff.practice.practiceCredits} TC)`, sub: 'Điểm thi', kind: 'th', key: null, max: 10 })
  return cols
}

// "8,5" / " 8.5 " / "" → { ok, empty, value }. Ô trống = xóa điểm. Sai kiểu hoặc ngoài [0, max] → ok:false.
export function parseCell(text, col = {}) {
  const t = String(text ?? '').trim().replace(',', '.')
  if (t === '') return { ok: true, empty: true, value: '' }
  if (!/^\d+(\.\d+)?$/.test(t)) return { ok: false, error: 'Không phải số' }
  const v = Number(t)
  const max = col.max ?? 10
  if (v > max) return { ok: false, error: `Tối đa ${max}` }
  if (col.integer && !Number.isInteger(v)) return { ok: false, error: 'Phải là số nguyên' }
  return { ok: true, empty: false, value: v }
}

// Văn bản dán từ Excel/Sheets → ma trận chuỗi (tab giữa cột, xuống dòng giữa hàng; bỏ dòng cuối trống do Excel thêm)
export function parsePaste(text) {
  const rows = String(text ?? '').replace(/\r\n?/g, '\n').split('\n')
  while (rows.length > 1 && rows[rows.length - 1] === '') rows.pop()
  return rows.map(r => r.split('\t'))
}

// Dán ma trận vào lưới bắt đầu từ ô (row, col). Phần vượt ngoài lưới bị bỏ.
// → { edits: [{ row, col, value }], rejected: [{ row, col, text, error }], clipped }
export function pastePlan(matrix, row, col, cols, nRows) {
  const edits = [], rejected = []
  let clipped = false
  matrix.forEach((cells, i) => cells.forEach((text, j) => {
    const r = row + i, c = col + j
    if (r >= nRows || c >= cols.length) { clipped = true; return }
    const p = parseCell(text, cols[c])
    if (p.ok) edits.push({ row: r, col: c, value: p.value })
    else rejected.push({ row: r, col: c, text: String(text).trim(), error: p.error })
  }))
  return { edits, rejected, clipped }
}

// Phím điều hướng. Tab đã được trình duyệt xử lý theo thứ tự DOM (hết hàng thì xuống hàng sau),
// còn Enter xuống ô dưới cùng cột (Shift+Enter lên trên), mũi tên lên/xuống di chuyển 1 ô. null = để mặc định.
export function nextCell({ row, col }, key, shift, nRows, nCols) {
  const clamp = (r, c) => (r < 0 || c < 0 || r >= nRows || c >= nCols) ? null : { row: r, col: c }
  if (key === 'Enter') return shift ? clamp(row - 1, col) : clamp(row + 1, col)
  if (key === 'ArrowDown') return clamp(row + 1, col)
  if (key === 'ArrowUp') return clamp(row - 1, col)
  return null
}
