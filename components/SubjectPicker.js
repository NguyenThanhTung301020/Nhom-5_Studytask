// components/SubjectPicker.js – Ô chọn môn học: bấm để mở danh sách, tìm theo tên hoặc mã môn (gõ không dấu cũng được)
//   statusOf(subject) → { ok }: hiện tích xanh / cảnh báo vàng cạnh từng môn
import { matchesText } from '../utils/adminFilter.js'
import { subjectNote } from '../utils/scope.js'

const { useState, useEffect, useRef, createElement: h } = window.React

function StatusIcon({ ok }) {
  const label = ok ? 'Hợp lệ' : 'Cấu hình chưa hợp lệ'
  return h('i', { className: `bi bi-${ok ? 'check-circle-fill' : 'exclamation-triangle-fill'} flex-shrink-0`, role: 'img', 'aria-label': label, title: label, style: { color: ok ? '#1cc88a' : '#f6c23e' } })
}

function SubjectLine({ subject, ok, subjects }) {
  return [
    h('span', { key: 'dot', className: 'mcal-dot me-0', style: { background: subject.color } }),
    h('span', { key: 'name', className: 'subject-picker-name' }, subject.name,
      h('span', { className: 'd-block small text-muted' }, subjectNote(subject, subjects))),
    h(StatusIcon, { key: 'st', ok }),
  ]
}

export default function SubjectPicker({ subjects, value, onChange, statusOf }) {
  const [open, setOpen]     = useState(false)
  const [q, setQ]           = useState('')
  const [active, setActive] = useState(0)   // dòng đang trỏ tới bằng phím mũi tên
  const boxRef = useRef(null), toggleRef = useRef(null), listRef = useRef(null)

  const current = subjects.find(s => s.id === value)
  const found = open ? subjects.filter(s => matchesText([s.name, s.code], q)) : []

  const show = () => { setQ(''); setActive(Math.max(0, subjects.findIndex(s => s.id === value))); setOpen(true) }
  const close = () => { setOpen(false); toggleRef.current?.focus() }
  const pick = (s) => { onChange(s.id); close() }

  // Bấm ra ngoài thì đóng
  useEffect(() => {
    if (!open) return
    const outside = (e) => { if (!boxRef.current?.contains(e.target)) setOpen(false) }
    document.addEventListener('pointerdown', outside)
    return () => document.removeEventListener('pointerdown', outside)
  }, [open])

  // Cuộn danh sách tới dòng đang trỏ (chỉ cuộn trong khung, không cuộn trang)
  useEffect(() => {
    const list = listRef.current, row = list?.children[active]
    if (!open || !row) return
    if (row.offsetTop < list.scrollTop) list.scrollTop = row.offsetTop
    else if (row.offsetTop + row.offsetHeight > list.scrollTop + list.clientHeight) list.scrollTop = row.offsetTop + row.offsetHeight - list.clientHeight
  }, [open, active, q])

  const onKeyDown = (e) => {
    if (e.nativeEvent.isComposing) return   // đang gõ dấu tiếng Việt
    if (e.key === 'ArrowDown')      { e.preventDefault(); setActive(i => Math.min(i + 1, found.length - 1)) }
    else if (e.key === 'ArrowUp')   { e.preventDefault(); setActive(i => Math.max(i - 1, 0)) }
    else if (e.key === 'Enter')     { e.preventDefault(); if (found[active]) pick(found[active]) }
    else if (e.key === 'Escape')    { e.preventDefault(); close() }
    else if (e.key === 'Tab')       setOpen(false)
  }

  return h('div', { className: 'subject-picker', ref: boxRef },
    h('button', { type: 'button', ref: toggleRef, className: 'subject-picker-toggle', 'aria-haspopup': 'listbox', 'aria-expanded': open, onClick: () => open ? close() : show() },
      current ? h(SubjectLine, { subject: current, ok: statusOf(current).ok, subjects }) : h('span', { className: 'subject-picker-name text-muted' }, 'Chọn môn học'),
      h('i', { className: `bi bi-chevron-${open ? 'up' : 'down'} flex-shrink-0`, 'aria-hidden': true })),

    open && h('div', { className: 'subject-picker-panel' },
      h('div', { className: 'p-2 border-bottom' },
        h('input', { type: 'search', className: 'form-control', placeholder: 'Tìm theo tên hoặc mã môn…', value: q, autoFocus: true, autoComplete: 'off',
          role: 'combobox', 'aria-label': 'Tìm môn học', 'aria-expanded': true, 'aria-controls': 'subject-picker-list',
          'aria-activedescendant': found[active] ? `subject-picker-${active}` : undefined,
          onChange: e => { setQ(e.target.value); setActive(0) }, onKeyDown })),
      h('div', { className: 'subject-picker-list', id: 'subject-picker-list', role: 'listbox', 'aria-label': 'Danh sách môn học', ref: listRef },
        found.map((s, i) => h('div', { key: s.id, id: `subject-picker-${i}`, role: 'option', 'aria-selected': s.id === value,
          className: `subject-picker-option${i === active ? ' active' : ''}${s.id === value ? ' selected' : ''}`, onClick: () => pick(s) },
          h(SubjectLine, { subject: s, ok: statusOf(s).ok, subjects })))),
      h('div', { className: 'px-3 py-2 border-top small text-muted', role: 'status' }, found.length ? `${found.length} / ${subjects.length} môn` : 'Không tìm thấy môn phù hợp.'))
  )
}
