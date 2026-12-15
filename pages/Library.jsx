// pages/Library.jsx – Thư viện số: kho sách điện tử (PDF lưu trên máy chủ, từ Internet Archive) và khóa luận đã hoàn thành
// Mục "Liên kết & nguồn tham khảo" đã gỡ theo yêu cầu 19/11/2026; dữ liệu liên kết cũ trong app.js không còn hiển thị.
import { useState } from 'react'
import LibraryBooks from './LibraryBooks.js'
import LibraryTheses from './LibraryTheses.js'

const TABS = [
  { key: 'books', icon: 'book', label: 'Sách điện tử', hint: 'Kho sách điện tử đọc và tải ngay trên hệ thống', find: 'Tìm tên sách, tác giả (không cần gõ dấu)...' },
  { key: 'theses', icon: 'mortarboard', label: 'Khóa luận tham khảo', hint: 'Khóa luận đã bảo vệ, dùng làm tài liệu tham khảo', find: 'Tìm đề tài, tác giả, giảng viên...' },
]

export default function Library() {
  const [search, setSearch] = useState('')
  const [tab, setTab] = useState('books')
  const current = TABS.find(t => t.key === tab)
  return (
    <div className="container-fluid py-4">
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-3">
        <div>
          <h4 className="fw-bold mb-1"><i className="bi bi-journal-bookmark me-2" style={{ color: 'var(--primary)' }} />Thư viện số</h4>
          <small className="text-muted">{current.hint}</small>
        </div>
        <div className="input-group input-group-sm" style={{ width: 260 }}>
          <span className="input-group-text bg-light border-end-0 text-muted"><i className="bi bi-search" /></span>
          <input className="form-control border-start-0" placeholder={current.find} value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
      </div>
      <div className="lib-tabs mb-3">
        {TABS.map(t => (
          <button key={t.key} className={`lib-tab ${tab === t.key ? 'active' : ''}`} onClick={() => { setTab(t.key); setSearch('') }}>
            <i className={`bi bi-${t.icon} me-1`} />{t.label}
          </button>
        ))}
      </div>
      {tab === 'books' ? <LibraryBooks search={search} /> : <LibraryTheses search={search} />}
    </div>
  )
}
