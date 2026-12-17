// pages/News.js – Tin tức và Thông báo nhà trường (quyền đăng, kho lưu trữ: utils/notices.js)
import ContactButton from '../components/ContactButton.js'
import { NEWS_CATEGORIES } from '../utils/constants.js'
import ConfirmModal from '../components/ConfirmModal.jsx'
import ActionMenu from '../components/ActionMenu.js'
import Portal from '../components/Portal.js'
import { uploadFile } from '../utils/firebase.js'
import { SCOPES, NOTICE_TOPICS, ATTACH_EXTS, scopeOf, postScopes, canEditItem, authorLabel, attachmentError, archiveList, searchNews, UNIT_NAMES } from '../utils/notices.js'

const { useState, createElement: h } = window.React
const fmtDate = (d) => new Date(d).toLocaleDateString('vi-VN', { day: '2-digit', month: '2-digit', year: 'numeric' })

function NewsModal({ item, user, onSave, onClose }) {
  const isAdmin = user.role === 'admin'
  const scopes = postScopes(user)
  const [form, setForm] = useState(item
    ? { pinned: false, ...item, scope: scopeOf(item) }
    : { title: '', category: user.role === 'finance' ? 'taiChinh' : 'thongBao', content: '', author: isAdmin ? 'Nhà trường' : authorLabel(user), pinned: false, scope: scopes[0], authorUid: user.uid })
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const files = form.attachments || []
  const valid = form.title.trim() && form.content.trim() && !busy

  const addFiles = async (e) => {
    const picked = [...(e.target.files || [])]
    e.target.value = ''
    setError(''); setBusy(true)
    let count = files.length
    try {
      for (const file of picked) {
        const bad = attachmentError(file, count)
        if (bad) { setError(`${file.name}: ${bad}`); break }
        const r = await uploadFile(file, null, 'notice')
        count += 1
        setForm(f => ({ ...f, attachments: [...(f.attachments || []), { url: r.url, name: r.name, size: r.size }] }))
      }
    } catch (err) { setError(err.message || 'Tải lên thất bại') }
    setBusy(false)
  }
  return h('div', { className: 'modal show d-block', style: { backgroundColor: 'rgba(0,0,0,0.5)' } },
    h('div', { className: 'modal-dialog modal-dialog-centered modal-dialog-scrollable' },
      h('div', { className: 'modal-content' },
        h('div', { className: 'modal-header' },
          h('h5', { className: 'modal-title fw-bold' }, h('i', { className: 'bi bi-newspaper me-2', style: { color: 'var(--primary)' } }), item ? 'Sửa tin' : 'Đăng tin mới'),
          h('button', { className: 'btn-close', onClick: onClose })
        ),
        h('div', { className: 'modal-body' },
          h('div', { className: 'mb-3' },
            h('label', { className: 'form-label fw-semibold' }, 'Tiêu đề ', h('span', { className: 'text-danger' }, '*')),
            h('input', { className: 'form-control', value: form.title, autoFocus: true, onChange: e => setForm({ ...form, title: e.target.value }) })
          ),
          h('div', { className: 'row g-3 mb-3' },
            h('div', { className: 'col-md-6' },
              h('label', { className: 'form-label fw-semibold' }, 'Chuyên mục'),
              h('select', { className: 'form-select', value: form.category, onChange: e => setForm({ ...form, category: e.target.value }) },
                Object.entries(NEWS_CATEGORIES).map(([k, v]) => h('option', { key: k, value: k }, v.label))
              )
            ),
            h('div', { className: 'col-md-6' },
              h('label', { className: 'form-label fw-semibold' }, 'Đơn vị đăng'),
              h('input', { className: 'form-control', placeholder: 'VD: Phòng Đào tạo', value: form.author, disabled: !isAdmin, onChange: e => setForm({ ...form, author: e.target.value }) })
            ),
            h('div', { className: 'col-md-6' },
              h('label', { className: 'form-label fw-semibold' }, 'Lĩnh vực'),
              h('select', { className: 'form-select', 'aria-label': 'Lĩnh vực', value: form.scope, disabled: scopes.length < 2, onChange: e => setForm({ ...form, scope: e.target.value }) },
                scopes.map(s => h('option', { key: s, value: s }, SCOPES[s])))
            ),
            form.category === 'thongBao' && h('div', { className: 'col-md-6' },
              h('label', { className: 'form-label fw-semibold' }, 'Loại thông báo'),
              h('select', { className: 'form-select', 'aria-label': 'Loại thông báo', value: form.topic || '', onChange: e => setForm({ ...form, topic: e.target.value }) },
                h('option', { value: '' }, 'Thông báo khác'),
                Object.entries(NOTICE_TOPICS).map(([k, label]) => h('option', { key: k, value: k }, label)))
            )
          ),
          h('div', { className: 'mb-3' },
            h('label', { className: 'form-label fw-semibold' }, h('i', { className: 'bi bi-paperclip me-1' }), 'Công văn, minh chứng đính kèm'),
            h('input', { type: 'file', className: 'form-control', multiple: true, disabled: busy, accept: ATTACH_EXTS.map(x => '.' + x).join(','), onChange: addFiles }),
            h('div', { className: 'form-text' }, 'PDF, Word, Excel, JPG, PNG; tối đa 5 tệp, mỗi tệp 10 MB. Mọi tài khoản đã đăng nhập đều xem được, không tải lên giấy tờ cá nhân.'),
            busy && h('div', { className: 'small text-muted' }, h('span', { className: 'spinner-border spinner-border-sm me-1' }), 'Đang tải lên…'),
            error && h('div', { className: 'small text-danger' }, error),
            files.map(a => h('div', { key: a.url, className: 'd-flex align-items-center gap-2 small mt-1' },
              h('i', { className: 'bi bi-file-earmark' }),
              h('span', { className: 'text-break flex-grow-1 min-w-0' }, a.name),
              h('button', { type: 'button', className: 'btn-close', style: { fontSize: '0.6rem' }, 'aria-label': `Gỡ ${a.name}`, onClick: () => setForm(f => ({ ...f, attachments: f.attachments.filter(x => x.url !== a.url) })) })))
          ),
          h('div', { className: 'mb-3' },
            h('label', { className: 'form-label fw-semibold' }, 'Nội dung ', h('span', { className: 'text-danger' }, '*')),
            h('textarea', { className: 'form-control', rows: 5, value: form.content, onChange: e => setForm({ ...form, content: e.target.value }) })
          ),
          h('div', { className: 'form-check form-switch' },
            h('input', { className: 'form-check-input', type: 'checkbox', role: 'switch', id: 'pinNews', checked: form.pinned, onChange: e => setForm({ ...form, pinned: e.target.checked }) }),
            h('label', { className: 'form-check-label fw-semibold', htmlFor: 'pinNews' }, h('i', { className: 'bi bi-pin-angle me-1' }), 'Ghim tin nổi bật lên đầu')
          )
        ),
        h('div', { className: 'modal-footer' },
          h('button', { className: 'btn btn-secondary', onClick: onClose }, 'Hủy'),
          h('button', { className: 'btn btn-primary', disabled: !valid, onClick: () => valid && onSave({ ...form, topic: form.category === 'thongBao' ? form.topic || '' : '', date: item?.date || new Date().toISOString().split('T')[0] }) }, item ? 'Lưu' : 'Đăng tin')
        )
      )
    )
  )
}

function Archive({ news }) {
  const [q, setQ] = useState('')
  const [year, setYear] = useState('')
  const [scope, setScope] = useState('')
  const years = [...new Set(archiveList(news).map(x => x.date.slice(0, 4)).filter(Boolean))]
  const rows = archiveList(news, { q, year, scope })
  const select = (label, value, set, options) => h('div', { className: 'col-6 col-md-3' },
    h('select', { className: 'form-select form-select-sm', 'aria-label': label, value, onChange: e => set(e.target.value) },
      h('option', { value: '' }, label), options.map(([k, v]) => h('option', { key: k, value: k }, v))))
  return h('div', null,
    h('div', { className: 'row g-2 mb-3' },
      h('div', { className: 'col-12 col-md-6' },
        h('input', { type: 'search', className: 'form-control form-control-sm', 'aria-label': 'Tìm tệp lưu trữ', placeholder: 'Tìm theo tên tệp hoặc tiêu đề tin…', value: q, onChange: e => setQ(e.target.value) })),
      select('Mọi năm', year, setYear, years.map(y => [y, y])),
      select('Mọi lĩnh vực', scope, setScope, Object.entries(SCOPES))),
    rows.length === 0
      ? h('div', { className: 'text-center text-muted py-5' }, h('i', { className: 'bi bi-archive fs-1 d-block mb-2 opacity-25' }), h('p', null, 'Chưa có công văn, minh chứng nào.'))
      : h('div', { className: 'list-group shadow-sm' }, rows.map(x =>
          h('a', { key: `${x.newsId}|${x.url}`, className: 'list-group-item list-group-item-action', href: x.url, target: '_blank', rel: 'noopener noreferrer' },
            h('div', { className: 'fw-semibold text-break' }, h('i', { className: 'bi bi-file-earmark-arrow-down me-1' }), x.name),
            h('div', { className: 'small text-muted text-break' }, `${x.title} · ${SCOPES[x.scope]}${x.date ? ' · ' + fmtDate(x.date) : ''}`))))
  )
}

export default function News({ news = [], setNews, user }) {
  const [filter,  setFilter]  = useState('all')
  const [topic,   setTopic]   = useState('')
  const [modal,   setModal]   = useState(null)
  const [editItem,setEditItem]= useState(null)
  const [confirm, setConfirm] = useState(null)
  const [expanded,setExpanded]= useState({})
  const [q,       setQ]       = useState('')        // ô tìm: lọc trong chuyên mục đang chọn
  const canPost = postScopes(user).length > 0

  const handleSave = (form) => {
    if (modal === 'edit') setNews(prev => prev.map(n => n.id === editItem.id ? { ...n, ...form } : n))
    else setNews(prev => [{ id: Date.now(), ...form }, ...prev])
    setModal(null)
  }

  const sorted = news.slice().sort((a, b) => (b.pinned ? 1 : 0) - (a.pinned ? 1 : 0) || new Date(b.date) - new Date(a.date))
  const inTab = filter === 'all' ? sorted
    : sorted.filter(n => n.category === filter && (filter !== 'thongBao' || !topic || n.topic === topic))
  const filtered = searchNews(inTab, q)
  const searching = q.trim() !== ''

  const cats = [{ key: 'all', label: 'Tất cả', icon: 'grid-3x3-gap' },
    ...Object.entries(NEWS_CATEGORIES).map(([k, v]) => ({ key: k, label: v.label, icon: v.icon })),
    { key: 'archive', label: 'Lưu trữ', icon: 'archive' }]

  return h('div', { className: 'container-fluid py-4' },
    h('div', { className: 'd-flex flex-wrap justify-content-between align-items-center gap-3 mb-4' },
      h('div', null,
        h('h4', { className: 'fw-bold mb-1' }, h('i', { className: 'bi bi-newspaper me-2', style: { color: 'var(--primary)' } }), 'Tin tức và Thông báo'),
        h('small', { className: 'text-muted' }, `${news.length} tin · thông báo, học vụ, sự kiện`)
      ),
      canPost && h('button', { className: 'btn btn-primary btn-sm', onClick: () => { setEditItem(null); setModal('add') } },
        h('i', { className: 'bi bi-plus-lg me-1' }), 'Đăng tin')
    ),

    h('div', { className: 'lib-tabs mb-4' },
      cats.map(c => h('button', { key: c.key, className: `lib-tab ${filter === c.key ? 'active' : ''}`, onClick: () => setFilter(c.key) },
        h('i', { className: `bi bi-${c.icon} me-1` }), c.label))
    ),

    filter !== 'archive' && h('div', { className: 'd-flex flex-wrap align-items-center gap-2 mb-3' },
      h('div', { className: 'input-group input-group-sm', style: { maxWidth: 420 } },
        h('span', { className: 'input-group-text' }, h('i', { className: 'bi bi-search' })),
        h('input', { type: 'search', className: 'form-control', 'aria-label': 'Tìm tin tức, thông báo', value: q, onChange: e => setQ(e.target.value),
          placeholder: 'Tìm theo tiêu đề, nội dung, đơn vị đăng, tệp đính kèm…' })),
      searching && h('small', { className: 'text-muted' }, `${filtered.length}/${inTab.length} tin khớp`)),

    filter === 'thongBao' && h('div', { className: 'd-flex flex-wrap gap-2 mb-3' },
      [['', 'Tất cả thông báo'], ...Object.entries(NOTICE_TOPICS)].map(([k, label]) =>
        h('button', { key: k, className: `btn btn-sm ${topic === k ? 'btn-primary' : 'btn-outline-secondary'}`, onClick: () => setTopic(k) }, label))),

    filter === 'archive' ? h(Archive, { news })
    : filtered.length === 0
      ? h('div', { className: 'text-center text-muted py-5' }, h('i', { className: 'bi bi-newspaper fs-1 d-block mb-2 opacity-25' }), h('p', null, searching ? `Không có tin nào khớp "${q.trim()}".` : 'Chưa có tin nào.'))
      : h('div', { className: 'd-flex flex-column gap-3' },
          filtered.map(n => {
            const cat = NEWS_CATEGORIES[n.category] || NEWS_CATEGORIES.khac
            const isOpen = expanded[n.id]
            const long = (n.content || '').length > 220
            return h('div', { key: n.id, className: `card border-0 shadow-sm news-card${n.pinned ? ' news-pinned' : ''}` },
              h('div', { className: 'card-body' },
                h('div', { className: 'd-flex justify-content-between align-items-start gap-2 mb-2' },
                  h('div', { className: 'd-flex align-items-center gap-2 flex-wrap' },
                    h('span', { className: 'badge', style: { backgroundColor: cat.color + '22', color: cat.color } }, h('i', { className: `bi bi-${cat.icon} me-1` }), cat.label),
                    NOTICE_TOPICS[n.topic] && h('span', { className: 'badge bg-light text-dark border text-wrap text-start' }, NOTICE_TOPICS[n.topic]),
                    n.pinned && h('span', { className: 'badge bg-warning-subtle text-warning' }, h('i', { className: 'bi bi-pin-angle-fill me-1' }), 'Ghim')
                  ),
                  canEditItem(user, n) && h(ActionMenu, { icon: 'three-dots', btnClass: 'btn btn-sm btn-light rounded-circle border-0', items: [
                    { label: 'Sửa', icon: 'pencil', iconClass: 'text-primary', onClick: () => { setEditItem(n); setModal('edit') } },
                    { divider: true },
                    { label: 'Xóa', icon: 'trash', danger: true, onClick: () => setConfirm(n.id) },
                  ] })
                ),
                h('h5', { className: 'fw-bold mb-2' }, n.title),
                h('p', { className: 'text-muted mb-2', style: { whiteSpace: 'pre-wrap' } },
                  long && !isOpen ? n.content.slice(0, 220) + '…' : n.content),
                long && h('button', { className: 'btn btn-link btn-sm p-0 mb-2', onClick: () => setExpanded(e => ({ ...e, [n.id]: !isOpen })) }, isOpen ? 'Thu gọn' : 'Xem thêm'),
                Array.isArray(n.attachments) && n.attachments.length > 0 && h('div', { className: 'd-flex flex-column align-items-start gap-1 mb-2' },
                  n.attachments.map(a => h('a', { key: a.url, className: 'small text-break', href: a.url, target: '_blank', rel: 'noopener noreferrer' },
                    h('i', { className: 'bi bi-paperclip me-1' }), a.name))),
                h('div', { className: 'd-flex flex-wrap gap-3 small text-muted border-top pt-2' },
                  h('span', null, h('i', { className: 'bi bi-building me-1' }), n.author || 'Nhà trường'),
                  h('span', null, h('i', { className: 'bi bi-calendar3 me-1' }), fmtDate(n.date)),
                  h(ContactButton, { role: user.role, to: scopeOf(n), label: 'Liên hệ ' + UNIT_NAMES[scopeOf(n)], className: 'btn btn-link btn-sm p-0 ms-auto',
                    text: `Về tin “${n.title}”: ` })
                )
              )
            )
          })
        ),

    (modal || confirm) && h(Portal, null,
      modal && h(NewsModal, { item: modal === 'edit' ? editItem : null, user, onSave: handleSave, onClose: () => setModal(null) }),
      confirm && h(ConfirmModal, { message: 'Xóa tin này?', onConfirm: () => { setNews(prev => prev.filter(n => n.id !== confirm)); setConfirm(null) }, onClose: () => setConfirm(null) })
    )
  )
}
