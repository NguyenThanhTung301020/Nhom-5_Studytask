// components/SortControl.js – Ô chọn cách sắp xếp + nút đảo chiều, dùng chung cho các danh sách lớn
// Lựa chọn được nhớ theo từng danh sách (localStorage) để lần sau mở lại vẫn giữ cách sắp quen dùng.
import { load, save } from '../utils/helpers.js'

const { useState, createElement: h } = window.React

// listId: tên riêng của danh sách; options: các cách sắp (utils/sortList.js); fallback: khóa mặc định
// Trả { key, dir, set(key, dir?), toggle() }. key = null nghĩa là chưa chọn (trang tự quyết mặc định).
export function useSort(listId, options, fallback = null) {
  const storeKey = `st_sort_${listId}`
  const [state, setState] = useState(() => {
    const s = load(storeKey, null)
    return s && options.some(o => o.key === s.key) ? s : { key: fallback, dir: null }
  })
  const update = (next) => { setState(next); save(storeKey, next) }
  const optOf = (k) => options.find(o => o.key === k)
  return {
    key: state.key,
    dir: state.dir || optOf(state.key)?.dir || 'asc',
    set: (key, dir) => update({ key, dir: dir || optOf(key)?.dir || 'asc' }),
    toggle: (key) => { const k = key ?? state.key; const d = state.dir || optOf(k)?.dir || 'asc'; update({ key: k, dir: d === 'asc' ? 'desc' : 'asc' }) },
  }
}

// value/dir: cách sắp đang áp dụng (có thể là mặc định do trang tự quyết khi chưa chọn)
export default function SortControl({ options, value, dir = 'asc', onChange, onToggle, style }) {
  const up = dir !== 'desc'
  return h('div', { className: 'input-group input-group-sm flex-nowrap', style: { width: 'auto', ...style } },
    h('span', { className: 'input-group-text bg-light text-muted', title: 'Sắp xếp' }, h('i', { className: 'bi bi-sort-down' }),
      h('span', { className: 'ms-1 d-none d-sm-inline' }, 'Sắp xếp')),
    h('select', { className: 'form-select form-select-sm', style: { maxWidth: 240 }, 'aria-label': 'Sắp xếp theo', value: value || '',
      onChange: e => onChange(e.target.value) },
      options.map(o => h('option', { key: o.key, value: o.key }, o.label))),
    h('button', { type: 'button', className: 'btn btn-outline-secondary', onClick: onToggle,
      title: up ? 'Đang tăng dần – bấm để đảo chiều' : 'Đang giảm dần – bấm để đảo chiều',
      'aria-label': up ? 'Đảo sang giảm dần' : 'Đảo sang tăng dần' },
      h('i', { className: `bi bi-sort-${up ? 'alpha-down' : 'alpha-down-alt'} me-1` }), up ? 'Tăng dần' : 'Giảm dần'))
}
