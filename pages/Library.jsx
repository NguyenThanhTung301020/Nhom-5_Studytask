// pages/Library.jsx – Thư viện số: kho sách điện tử (PDF lưu trên máy chủ, từ Internet Archive)
// Mục "Liên kết & nguồn tham khảo" đã gỡ theo yêu cầu 19/11/2026; dữ liệu liên kết cũ trong app.js không còn hiển thị.
import { useState } from 'react'
import LibraryBooks from './LibraryBooks.js'

export default function Library() {
  const [search, setSearch] = useState('')
  return (
    <div className="container-fluid py-4">
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h4 className="fw-bold mb-1"><i className="bi bi-journal-bookmark me-2" style={{ color: 'var(--primary)' }} />Thư viện số</h4>
          <small className="text-muted">Kho sách điện tử đọc và tải ngay trên hệ thống</small>
        </div>
        <div className="input-group input-group-sm" style={{ width: 260 }}>
          <span className="input-group-text bg-light border-end-0 text-muted"><i className="bi bi-search" /></span>
          <input className="form-control border-start-0" placeholder="Tìm tên sách, tác giả (không cần gõ dấu)..." value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
      </div>
      <LibraryBooks search={search} />
    </div>
  )
}
