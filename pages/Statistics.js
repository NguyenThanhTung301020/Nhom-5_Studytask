// pages/Statistics.js – Thống kê
import { HW_TYPES } from '../utils/constants.js'
import { isOverdue } from '../utils/helpers.js'
import { termChoices, defaultTermSel, currentTerm, termKey, inTerm } from '../utils/scope.js'
import { loadChart } from '../utils/loadChart.js'

const { useEffect, useMemo, useRef, useState, createElement: h } = window.React

const TOP_ROWS = 12          // số môn hiện sẵn trong mỗi biểu đồ; còn lại bấm "Hiện tất cả"
const ROW_PX = 30            // chiều cao mỗi hàng của biểu đồ ngang
const shortName = (t, n = 36) => (t.length > n ? t.slice(0, n - 1) + '…' : t)

// Tên môn trong biểu đồ: các lần mở của cùng một môn (khác khóa/lớp) trong cùng danh sách được thêm khóa hoặc mã để phân biệt
function chartLabels(list) {
  const count = {}
  list.forEach((s) => { count[s.name] = (count[s.name] || 0) + 1 })
  const seen = {}
  return new Map(list.map((s) => {
    if (count[s.name] < 2) return [s.id, shortName(s.name)]
    const tag = s.khoa || s.code || `#${s.id}`
    const key = s.name + '|' + tag
    seen[key] = (seen[key] || 0) + 1
    return [s.id, `${shortName(s.name, 28)} · ${tag}${seen[key] > 1 ? ` (${seen[key]})` : ''}`]
  }))
}

export default function Statistics({ subjects: allSubjects, deadlines: allDeadlines, homeworks: allHomeworks }) {
  // ── Bộ lọc: mặc định học kỳ hiện tại (không có dữ liệu thì học kỳ gần nhất có dữ liệu); môn đã kết thúc ẩn khi xem học kỳ hiện tại ──
  const termOpts = useMemo(() => termChoices(allSubjects), [allSubjects])
  const [termSel, setTermSel] = useState(() => defaultTermSel(allSubjects) || (termChoices(allSubjects)[0]?.key ?? ''))
  const [hideClosed, setHideClosed] = useState(true)
  const [showAll, setShowAll] = useState(false)
  const isCurrent = !!termSel && termSel === termKey(currentTerm())
  const closedCount = isCurrent ? allSubjects.filter((s) => inTerm(s, termSel) && s.trangThai === 'da-ket-thuc').length : 0

  const subjects = useMemo(() => allSubjects.filter((s) => inTerm(s, termSel) && !(isCurrent && hideClosed && s.trangThai === 'da-ket-thuc')),
    [allSubjects, termSel, isCurrent, hideClosed])
  const subjectIds = useMemo(() => new Set(subjects.map((s) => s.id)), [subjects])
  const deadlines = useMemo(() => allDeadlines.filter((d) => subjectIds.has(d.subjectId)), [allDeadlines, subjectIds])
  const homeworks = useMemo(() => allHomeworks.filter((hw) => subjectIds.has(hw.subjectId)), [allHomeworks, subjectIds])
  const labels = useMemo(() => chartLabels(subjects), [subjects])
  const doughnutRef  = useRef(null), barRef      = useRef(null)
  const hwBarRef     = useRef(null)
  const doughnutInst = useRef(null), barInst     = useRef(null)
  const hwBarInst    = useRef(null)
  // Chart.js nạp khi mở trang này ([D3] mục 9, việc 4 tuần 11); vẽ biểu đồ khi đã có window.Chart
  const [chartReady, setChartReady] = useState(() => !!window.Chart)
  const [chartErr, setChartErr] = useState(false)
  useEffect(() => {
    if (chartReady) return undefined
    let alive = true
    loadChart().then(() => { if (alive) setChartReady(true) }, () => { if (alive) setChartErr(true) })
    return () => { alive = false }
  }, [chartReady])

  const total     = deadlines.length
  const completed = deadlines.filter((d) => d.status === 'completed').length
  const overdue   = deadlines.filter(isOverdue).length
  const rate      = total ? Math.round((completed / total) * 100) : 0

  const hwTotal   = homeworks.length
  const hwDone    = homeworks.filter((hw) => hw.status === 'completed').length
  const hwRate    = hwTotal ? Math.round((hwDone / hwTotal) * 100) : 0

  const dlRows = useMemo(() => subjects.map((s) => {
    const mine = deadlines.filter((d) => d.subjectId === s.id)
    return { s, total: mine.length, pending: mine.filter((d) => d.status === 'pending').length, progress: mine.filter((d) => d.status === 'in_progress').length, done: mine.filter((d) => d.status === 'completed').length }
  }).filter((r) => r.total > 0).sort((a, b) => b.total - a.total), [subjects, deadlines])
  const hwRows = useMemo(() => subjects.map((s) => {
    const byType = {}
    let total = 0
    homeworks.forEach((hw) => { if (hw.subjectId === s.id) { byType[hw.type] = (byType[hw.type] || 0) + 1; total++ } })
    return { s, total, byType }
  }).filter((r) => r.total > 0).sort((a, b) => b.total - a.total), [subjects, homeworks])

  useEffect(() => {
    [doughnutInst, barInst, hwBarInst].forEach((ref) => { if (ref.current) { ref.current.destroy(); ref.current = null } })
    if (!chartReady) return undefined

    if (doughnutRef.current) {
      doughnutInst.current = new window.Chart(doughnutRef.current, {
        type: 'doughnut',
        data: {
          labels: ['Chưa làm','Đang làm','Hoàn thành','Quá hạn'],
          datasets: [{ data: [deadlines.filter((d) => d.status==='pending'&&!isOverdue(d)).length, deadlines.filter((d) => d.status==='in_progress').length, completed, overdue], backgroundColor: ['#858796','#4e73df','#1cc88a','#e74a3b'], borderWidth: 2, borderColor: '#fff' }],
        },
        options: { responsive: true, cutout: '65%', plugins: { legend: { position: 'bottom' } } },
      })
    }
    // Biểu đồ ngang: mỗi môn một hàng, chỉ môn có dữ liệu, môn nhiều nhất lên đầu; mặc định TOP_ROWS môn đầu
    const hbar = (canvas, inst, rows, datasets) => {
      const shown = showAll ? rows : rows.slice(0, TOP_ROWS)
      canvas.parentElement.style.height = `${Math.max(180, shown.length * ROW_PX + 90)}px`
      inst.current = new window.Chart(canvas, {
        type: 'bar',
        data: { labels: shown.map((r) => labels.get(r.s.id) || r.s.name), datasets: datasets(shown) },
        options: {
          indexAxis: 'y', responsive: true, maintainAspectRatio: false,
          plugins: { legend: { position: 'top' }, tooltip: { callbacks: { title: (items) => { const r = shown[items[0]?.dataIndex]; return r ? `${r.s.name}${r.s.khoa ? ` · Khóa ${r.s.khoa}` : ''}${r.s.namHoc ? ` · HK${r.s.ky} ${r.s.namHoc}` : ''}` : '' } } } },
          scales: { x: { stacked: true, beginAtZero: true, ticks: { stepSize: 1, precision: 0 } }, y: { stacked: true, grid: { display: false }, ticks: { autoSkip: false } } },
        },
      })
    }
    if (barRef.current && dlRows.length > 0) {
      hbar(barRef.current, barInst, dlRows, (shown) => [
        { label: 'Chưa làm',   backgroundColor: '#858796', data: shown.map((r) => r.pending), borderRadius: 3 },
        { label: 'Đang làm',   backgroundColor: '#4e73df', data: shown.map((r) => r.progress), borderRadius: 3 },
        { label: 'Hoàn thành', backgroundColor: '#1cc88a', data: shown.map((r) => r.done), borderRadius: 3 },
      ])
    }
    if (hwBarRef.current && hwRows.length > 0) {
      hbar(hwBarRef.current, hwBarInst, hwRows, (shown) => Object.entries(HW_TYPES).map(([k, v]) => ({
        label: v.label, backgroundColor: v.color + 'cc', borderColor: v.color, borderWidth: 1, borderRadius: 3, data: shown.map((r) => r.byType[k] || 0),
      })))
    }

    return () => { [doughnutInst, barInst, hwBarInst].forEach((ref) => { if (ref.current) { ref.current.destroy(); ref.current = null } }) }
  }, [chartReady, subjects, deadlines, homeworks, dlRows, hwRows, labels, showAll, completed, overdue])

  // Điểm trung bình quiz per subject
  const quizAvgs = subjects.map((s) => {
    const scores = homeworks.filter((hw) => hw.subjectId === s.id && hw.type === 'quiz' && hw.score != null).map((hw) => hw.score)
    return { key: s.id, name: labels.get(s.id) || s.name, color: s.color, avg: scores.length ? (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1) : null, count: scores.length }
  }).filter((x) => x.avg)

  const moreBtn = (n) => n > TOP_ROWS && h('div', { className: 'text-center mt-2' },
    h('button', { className: 'btn btn-sm btn-outline-secondary', onClick: () => setShowAll((v) => !v) }, showAll ? `Chỉ hiện ${TOP_ROWS} môn nhiều nhất` : `Hiện tất cả ${n} môn`))

  return (
    h('div', { className: 'container-fluid py-4' },
      h('h4', { className: 'fw-bold mb-4' }, h('i', { className: 'bi bi-bar-chart me-2', style: { color: 'var(--primary)' } }), 'Thống kê học tập'),
      chartErr && h('div', { className: 'alert alert-warning py-2 small', role: 'alert' }, 'Không tải được thư viện biểu đồ. Kiểm tra kết nối mạng rồi tải lại trang.'),

      // ── Bộ lọc học kỳ ──
      h('div', { className: 'd-flex flex-wrap align-items-center gap-3 mb-4' },
        h('select', { className: 'form-select form-select-sm', style: { width: 'auto', maxWidth: '100%' }, value: termSel, 'aria-label': 'Lọc theo học kỳ',
          onChange: (e) => { setTermSel(e.target.value); setShowAll(false) } },
          termOpts.map((t) => h('option', { key: t.key, value: t.key }, t.label)),
          h('option', { value: '' }, 'Tất cả học kỳ')),
        isCurrent && closedCount > 0 && h('div', { className: 'form-check mb-0' },
          h('input', { className: 'form-check-input', type: 'checkbox', id: 'st-hide-closed', checked: hideClosed, onChange: (e) => setHideClosed(e.target.checked) }),
          h('label', { className: 'form-check-label small', htmlFor: 'st-hide-closed' }, `Ẩn môn đã kết thúc (${closedCount})`)),
        h('span', { className: 'text-muted small' }, `${subjects.length} môn học`)),

      // ── Tổng quan ──
      h('div', { className: 'row g-3 mb-4' },
        [
          { label: 'Tổng deadline', value: total,      color: 'primary' },
          { label: 'Hoàn thành',    value: completed,  color: 'success' },
          { label: 'Quá hạn',       value: overdue,    color: 'danger' },
          { label: 'Tỉ lệ ĐL',      value: `${rate}%`, color: 'info' },
          { label: 'Tổng bài tập',  value: hwTotal,    color: 'primary' },
          { label: 'BT hoàn thành', value: hwDone,     color: 'success' },
          { label: 'Tỉ lệ BT',      value: `${hwRate}%`, color: 'info' },
          { label: 'Môn học',       value: subjects.length, color: 'secondary' },
        ].map((c) =>
          h('div', { key: c.label, className: 'col-6 col-md-3' },
            h('div', { className: 'card border-0 shadow-sm text-center py-3 px-2' },
              h('div', { className: `display-6 fw-bold text-${c.color}` }, c.value),
              h('small', { className: 'text-muted' }, c.label)
            )
          )
        )
      ),

      // ── Biểu đồ Deadline ──
      h('div', { className: 'row g-4 mb-4' },
        h('div', { className: 'col-12 col-lg-5' },
          h('div', { className: 'card border-0 shadow-sm h-100' },
            h('div', { className: 'card-header bg-transparent border-0 pt-3 pb-2' }, h('h6', { className: 'fw-bold mb-0' }, h('i', { className: 'bi bi-pie-chart me-2', style: { color: 'var(--primary)' } }), 'Trạng thái Deadline')),
            h('div', { className: 'card-body d-flex align-items-center justify-content-center' }, h('div', { style: { maxWidth: 280, width: '100%' } }, h('canvas', { ref: doughnutRef })))
          )
        ),
        h('div', { className: 'col-12 col-lg-7' },
          h('div', { className: 'card border-0 shadow-sm h-100' },
            h('div', { className: 'card-header bg-transparent border-0 pt-3 pb-2' }, h('h6', { className: 'fw-bold mb-0' }, h('i', { className: 'bi bi-bar-chart-line me-2', style: { color: 'var(--primary)' } }), 'Deadline theo Môn học')),
            h('div', { className: 'card-body' }, dlRows.length > 0 ? h('div', { style: { position: 'relative' } }, h('canvas', { ref: barRef })) : h('p', { className: 'text-muted text-center' }, 'Chưa có dữ liệu'),
              moreBtn(dlRows.length))
          )
        )
      ),

      // ── Bài tập theo môn ──
      h('div', { className: 'card border-0 shadow-sm mb-4' },
        h('div', { className: 'card-header bg-transparent border-0 pt-3 pb-2' }, h('h6', { className: 'fw-bold mb-0' }, h('i', { className: 'bi bi-journal-text me-2', style: { color: 'var(--primary)' } }), 'Bài tập theo Môn học & Loại')),
        h('div', { className: 'card-body' }, hwRows.length > 0 ? h('div', { style: { position: 'relative' } }, h('canvas', { ref: hwBarRef })) : h('p', { className: 'text-muted text-center py-3' }, 'Chưa có dữ liệu bài tập'),
          moreBtn(hwRows.length))
      ),

      // ── Bài tập theo loại ──
      h('div', { className: 'card border-0 shadow-sm mb-4' },
        h('div', { className: 'card-header bg-transparent border-0 pt-3 pb-2' }, h('h6', { className: 'fw-bold mb-0' }, h('i', { className: 'bi bi-journals me-2', style: { color: 'var(--primary)' } }), 'Tiến độ Bài tập theo Loại')),
        h('div', { className: 'card-body' },
          h('div', { className: 'row g-3' },
            Object.entries(HW_TYPES).map(([k, v]) => {
              const cnt  = homeworks.filter((hw) => hw.type === k).length
              const done = homeworks.filter((hw) => hw.type === k && hw.status === 'completed').length
              const pct  = cnt ? Math.round((done / cnt) * 100) : 0
              return h('div', { key: k, className: 'col-12 col-md-4' },
                h('div', { className: 'd-flex align-items-center gap-3 mb-2' },
                  h('div', { className: 'hw-mini-icon', style: { backgroundColor: v.bg, color: v.color } }, h('i', { className: `bi bi-${v.icon}` })),
                  h('div', null,
                    h('div', { className: 'fw-semibold small' }, v.label),
                    h('div', { className: 'text-muted', style: { fontSize: '0.75rem' } }, `${done}/${cnt} hoàn thành (${pct}%)`)
                  )
                ),
                h('div', { className: 'progress', style: { height: 8 } },
                  h('div', { className: 'progress-bar', style: { width: `${pct}%`, backgroundColor: v.color } })
                )
              )
            })
          )
        )
      ),

      // ── Điểm quiz theo môn ──
      quizAvgs.length > 0 && h('div', { className: 'card border-0 shadow-sm mb-4' },
        h('div', { className: 'card-header bg-transparent border-0 pt-3 pb-2' }, h('h6', { className: 'fw-bold mb-0' }, h('i', { className: 'bi bi-star-fill me-2 text-warning' }), 'Điểm Trắc nghiệm Trung bình')),
        h('div', { className: 'card-body' },
          h('div', { className: 'row g-3' },
            quizAvgs.map((q) =>
              h('div', { key: q.key, className: 'col-12 col-sm-6 col-md-4' },
                h('div', { className: 'd-flex align-items-center gap-3' },
                  h('div', { className: 'subject-color-dot flex-shrink-0', style: { backgroundColor: q.color, width: 36, height: 36 } },
                    h('i', { className: 'bi bi-star-fill text-white', style: { fontSize: 14 } })
                  ),
                  h('div', null,
                    h('div', { className: 'fw-semibold small' }, q.name),
                    h('div', null,
                      h('span', { className: 'fw-bold fs-5', style: { color: q.avg >= 8 ? '#1cc88a' : q.avg >= 5 ? '#f6c23e' : '#e74a3b' } }, q.avg),
                      h('small', { className: 'text-muted ms-1' }, `/ 10 (${q.count} bài)`)
                    )
                  )
                )
              )
            )
          )
        )
      ),

      // ── Phân bổ ưu tiên ──
      h('div', { className: 'card border-0 shadow-sm' },
        h('div', { className: 'card-header bg-transparent border-0 pt-3 pb-2' }, h('h6', { className: 'fw-bold mb-0' }, h('i', { className: 'bi bi-flag me-2', style: { color: 'var(--primary)' } }), 'Phân bổ Mức ưu tiên Deadline')),
        h('div', { className: 'card-body' },
          h('div', { className: 'row g-3' },
            [{ key: 'high', label: 'Cao', color: 'danger' }, { key: 'medium', label: 'Trung bình', color: 'warning' }, { key: 'low', label: 'Thấp', color: 'success' }].map((p) => {
              const count = deadlines.filter((d) => d.priority === p.key).length
              const pct   = total ? Math.round((count / total) * 100) : 0
              return h('div', { key: p.key, className: 'col-12 col-md-4' },
                h('div', { className: 'd-flex justify-content-between align-items-center mb-2' },
                  h('span', { className: `badge bg-${p.color} px-3 py-2` }, p.label),
                  h('span', { className: 'text-muted small fw-semibold' }, `${count} (${pct}%)`)
                ),
                h('div', { className: 'progress', style: { height: 10 } }, h('div', { className: `progress-bar bg-${p.color}`, style: { width: `${pct}%` } }))
              )
            })
          )
        )
      )
    )
  )
}
