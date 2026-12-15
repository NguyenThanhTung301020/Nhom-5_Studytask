// pages/LibraryTheses.js – Khóa luận đã hoàn thành (đã bảo vệ) làm tài liệu tham khảo trong Thư viện.
// Chỉ tải khi mở mục này. Máy chủ đã bỏ MSSV, điểm, hội đồng, tệp minh chứng đối với sinh viên không thuộc đề tài.
import { listDocuments, errorText } from '../utils/store.js'
import { isThesisCompleted, thesisNames } from '../utils/theses.js'
import { foldText } from '../utils/library.js'
import { todayIso } from '../utils/periods.js'

const { useState, useEffect, useMemo, createElement: h } = window.React

export default function LibraryTheses({ search = '' }) {
  const [items, setItems] = useState(null)        // null = đang tải
  const [error, setError] = useState('')
  const [year, setYear] = useState('')
  const [open, setOpen] = useState(null)

  useEffect(() => {
    let live = true
    listDocuments('theses').then(docs => { if (live) setItems(docs || []) }).catch(e => { if (live) { setItems([]); setError(errorText(e)) } })
    return () => { live = false }
  }, [])

  const done = useMemo(() => (items || []).filter(t => isThesisCompleted(t, todayIso()))
    .sort((a, b) => (b.year - a.year) || String(a.title).localeCompare(String(b.title), 'vi')), [items])
  const years = [...new Set(done.map(t => t.year))]
  const q = foldText(search.trim())
  const shown = done.filter(t => (!year || String(t.year) === year) &&
    (!q || foldText([t.title, thesisNames(t), t.advisor, t.major, ...(t.keywords || [])].join(' ')).includes(q)))

  if (items === null) return h('div', { className: 'text-center text-muted py-5' }, h('div', { className: 'spinner-border spinner-border-sm me-2' }), 'Đang tải khóa luận…')
  if (!done.length) return h('div', { className: 'text-center text-muted py-5' },
    h('i', { className: 'bi bi-journal-x fs-1 d-block mb-2 opacity-25' }), error || 'Chưa có khóa luận hoàn thành nào.')

  return h('div', null,
    h('div', { className: 'd-flex flex-wrap align-items-center gap-2 mb-3 small' },
      h('span', { className: 'text-muted' }, search ? 'Kết quả: ' : 'Hiển thị: ', h('strong', null, shown.length), ` / ${done.length} khóa luận`),
      h('select', { className: 'form-select form-select-sm ms-auto', style: { width: 'auto' }, value: year, onChange: e => setYear(e.target.value), 'aria-label': 'Năm bảo vệ' },
        h('option', { value: '' }, 'Mọi năm'), years.map(y => h('option', { key: y, value: y }, y)))),
    !shown.length
      ? h('div', { className: 'text-center text-muted py-5' }, 'Không tìm thấy khóa luận nào.')
      : h('div', { className: 'list-group' }, shown.map(t => h('button', { key: t.id, type: 'button', className: 'list-group-item list-group-item-action', onClick: () => setOpen(t) },
          h('div', { className: 'fw-semibold' }, t.title),
          h('div', { className: 'small text-muted' }, [thesisNames(t), t.advisor && `GVHD: ${t.advisor}`, t.major, t.year].filter(Boolean).join(' · '))))),
    open && h('div', { className: 'modal show d-block', style: { backgroundColor: 'rgba(0,0,0,0.5)' }, onClick: e => e.target === e.currentTarget && setOpen(null) },
      h('div', { className: 'modal-dialog modal-dialog-centered modal-lg modal-dialog-scrollable' },
        h('div', { className: 'modal-content' },
          h('div', { className: 'modal-header' }, h('h5', { className: 'modal-title fw-bold' }, open.title),
            h('button', { className: 'btn-close', onClick: () => setOpen(null), 'aria-label': 'Đóng' })),
          h('div', { className: 'modal-body' },
            h('div', { className: 'small mb-1' }, h('span', { className: 'text-muted' }, 'Sinh viên: '), h('strong', null, thesisNames(open))),
            h('div', { className: 'small mb-3' }, h('span', { className: 'text-muted' }, 'Giảng viên hướng dẫn: '), h('strong', null, open.advisor), ` · ${open.major || ''} · ${open.year}`),
            open.abstract && h('p', { className: 'small', style: { whiteSpace: 'pre-line' } }, open.abstract),
            (open.keywords || []).length > 0 && h('div', { className: 'd-flex flex-wrap gap-1' }, open.keywords.map(k => h('span', { key: k, className: 'badge bg-primary-subtle text-primary' }, k)))),
          open.fileUrl && h('div', { className: 'modal-footer' },
            h('a', { className: 'btn btn-primary btn-sm', href: open.fileUrl, target: '_blank', rel: 'noopener noreferrer' }, h('i', { className: 'bi bi-file-earmark-pdf me-1' }), 'Xem toàn văn'))))))
}
