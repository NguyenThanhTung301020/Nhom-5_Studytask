// pages/Contact.js – Liên hệ: nhắn tin thời gian thực cho quản trị viên, phòng ban, giảng viên (kèm ảnh, tệp minh chứng) + FAQ.
// Phòng ban và quản trị viên dùng hộp thư chung của đơn vị; mỗi giáo viên có hộp thư riêng.
import UserAvatar from '../components/UserAvatar.js'
import { ROLES } from '../utils/constants.js'
import { isFirebaseReady } from '../utils/firebase.js'
import { subscribe, chatMessages, chatSend, chatRead, chatThreads, chatBoxes, chatUpload, chatStatus, chatStudents,
         desktopPermission, askDesktopPermission, canDesktopNotify } from '../utils/chat.js'
import { BOX_INFO, ATTACH_EXTS, addFiles, isImage, ownBox, resolveIntent } from '../utils/contact.js'

const { useState, useEffect, useRef, useCallback, createElement: h } = window.React

const SUPPORT_INFO = [
  { icon: 'envelope-fill',  label: 'Email hỗ trợ', value: 'support@studytask.io.vn' },
  { icon: 'clock-fill',     label: 'Giờ làm việc', value: 'Thứ 2 – Thứ 6: 8:00 – 17:00' },
  { icon: 'paperclip',      label: 'Minh chứng',   value: 'Đính kèm tối đa 5 ảnh hoặc tệp mỗi tin, mỗi tệp không quá 10MB' },
]

const FAQ_ITEMS = [
  { q: 'Tôi quên mật khẩu thì làm thế nào?', a: 'Nếu đã liên kết email cá nhân trong Hồ sơ, bấm “Quên mật khẩu?” ở màn hình đăng nhập, nhập tên đăng nhập (hoặc email cá nhân) để nhận mã 6 số và đặt mật khẩu mới. Nếu chưa liên kết, hãy nhắn tin cho hỗ trợ để được cấp lại mật khẩu.' },
  { q: 'Dữ liệu và mật khẩu của tôi được lưu thế nào?', a: 'Dữ liệu lưu trên máy chủ của hệ thống. Mật khẩu không bao giờ được lưu dạng văn bản: chỉ lưu bản băm PBKDF2-SHA256 kèm salt riêng cho từng tài khoản.' },
  { q: 'Tôi nộp bài tập bằng file gì?', a: 'Mỗi bài tập do giáo viên quy định các định dạng được nhận (ví dụ PDF, Word). Hệ thống từ chối file sai định dạng hoặc quá 15MB.' },
  { q: 'Tôi muốn đổi ảnh đại diện, số điện thoại?', a: 'Vào Hồ sơ của tôi → chọn “Đổi ảnh” để tải ảnh đại diện, và bấm Chỉnh sửa để cập nhật số điện thoại.' },
  { q: 'Ai đọc được tin tôi gửi?', a: 'Chỉ nơi bạn chọn: gửi cho phòng ban thì các cán bộ của phòng đó, gửi cho giảng viên thì chỉ giảng viên đó. Tệp đính kèm cũng vậy.' },
  { q: 'Có dùng được trên điện thoại không?', a: 'Có, giao diện responsive. Cần kết nối Internet vì dữ liệu nằm trên máy chủ.' },
]

const pad = (n) => String(n).padStart(2, '0')
const fmtTime = (ts) => { const d = new Date(ts * 1000); return `${pad(d.getHours())}:${pad(d.getMinutes())}` }
const fmtDay = (ts) => new Date(ts * 1000).toLocaleDateString('vi-VN', { weekday: 'long', day: '2-digit', month: '2-digit' })
const sameDay = (a, b) => new Date(a * 1000).toDateString() === new Date(b * 1000).toDateString()
const clip = (s, n = 48) => (s.length > n ? s.slice(0, n - 1) + '…' : s)

function FaqItem({ item }) {
  const [open, setOpen] = useState(false)
  return h('div', { className: 'faq-item' },
    h('button', { className: 'faq-question', onClick: () => setOpen(!open) },
      h('span', null, item.q), h('i', { className: `bi bi-chevron-${open ? 'up' : 'down'} flex-shrink-0` })),
    open && h('div', { className: 'faq-answer' }, item.a))
}

const preview = (m, mine) => (mine ? 'Bạn: ' : '') + (m.text ? clip(m.text) : 'Tệp đính kèm')

function Attachments({ files }) {
  if (!files?.length) return null
  return h('div', { className: 'd-flex flex-column gap-1 mt-1' }, files.map(f =>
    h('a', { key: f.url, className: 'chat-file', href: f.url, target: '_blank', rel: 'noopener noreferrer' },
      isImage(f.name) ? h('img', { src: f.url, alt: f.name, loading: 'lazy' })
        : h(window.React.Fragment, null, h('i', { className: 'bi bi-paperclip me-1' }), f.name))))
}

// ── Một hội thoại: tải tin, nhận tin mới, soạn và gửi. target = { box } (người hỏi) hoặc { thread } (bên nhận) ──
function Chat({ user, target, peer, initialText = '', canSend = true, placeholder }) {
  const staff = !!target.thread
  const [msgs, setMsgs] = useState([])
  const [text, setText] = useState(initialText)
  const [files, setFiles] = useState([])
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')
  const [loaded, setLoaded] = useState(false)
  const box = useRef(null)
  const picker = useRef(null)
  const lastId = useRef(0)
  lastId.current = msgs.length ? msgs[msgs.length - 1].id : 0
  useEffect(() => { if (box.current) box.current.scrollTop = box.current.scrollHeight }, [msgs.length, loaded])

  const pull = useCallback(async () => {
    try {
      const r = await chatMessages(target, lastId.current)
      if (r.messages.length) setMsgs(p => mergeMsgs(p, r.messages))
      if (r.messages.some(m => m.fromStaff !== staff && !m.read)) chatRead(target).catch(() => {})
    } catch (e) { setError(e.message) }
    setLoaded(true)
  }, []) // eslint-disable-line react-hooks/exhaustive-deps -- thành phần được tạo lại (key) khi đổi hội thoại

  useEffect(() => {
    pull()
    const same = (ev) => (staff ? ev.thread === target.thread && ev.box === ownBox(user) : ev.thread === user.uid && ev.box === target.box)
    return subscribe((ev) => {
      if (ev.type === 'chat' && same(ev)) {
        setMsgs(p => mergeMsgs(p, [ev.msg]))
        if (ev.msg.fromStaff !== staff && !document.hidden) chatRead(target).catch(() => {})
      } else if (ev.type === 'read' && same(ev) && ev.by === (staff ? 'user' : 'staff')) setMsgs(p => p.map(m => (m.fromStaff === staff ? { ...m, read: true } : m)))
      else if (ev.type === 'conn' && ev.connected) pull()    // rớt mạng rồi nối lại → lấy phần còn thiếu
    })
  }, [pull]) // eslint-disable-line react-hooks/exhaustive-deps

  const pick = (e) => {
    const r = addFiles(files, [...e.target.files])
    setFiles(r.files); setError(r.error)
    e.target.value = ''
  }
  const send = async () => {
    const t = text.trim()
    if ((!t && !files.length) || sending) return
    setSending(true); setError('')
    try {
      const ids = []
      for (const f of files) ids.push((await chatUpload(f)).id)
      const r = await chatSend(target, t, ids)
      setMsgs(p => mergeMsgs(p, [r.message])); setText(''); setFiles([])
    } catch (e) { setError(e.message) }
    setSending(false)
  }

  const lastMine = [...msgs].reverse().find(m => m.fromStaff === staff)
  return h('div', { className: 'chat-pane' },
    h('div', { className: 'chat-msgs', ref: box },
      !loaded && h('div', { className: 'm-auto' }, h('div', { className: 'spinner-border text-primary' })),
      loaded && msgs.length === 0 && h('div', { className: 'text-center text-muted small my-auto py-5' },
        h('i', { className: 'bi bi-chat-heart fs-2 d-block mb-2' }), placeholder),
      msgs.map((m, i) => {
        const mine = m.fromStaff === staff
        const newDay = i === 0 || !sameDay(msgs[i - 1].ts, m.ts)
        return h(window.React.Fragment, { key: m.id },
          newDay && h('div', { className: 'chat-day' }, fmtDay(m.ts)),
          h('div', { className: `chat-row${mine ? ' mine' : ''}` },
            !mine && h(UserAvatar, { name: peer.name, src: peer.avatar, size: 28, color: peer.color }),
            h('div', { className: 'chat-bubble' },
              m.text && h('div', { style: { whiteSpace: 'pre-wrap', wordBreak: 'break-word' } }, m.text),
              h(Attachments, { files: m.files }),
              h('div', { className: 'chat-meta' }, fmtTime(m.ts),
                mine && lastMine && lastMine.id === m.id && h('span', { className: 'ms-1' }, m.read ? '· Đã xem' : '· Đã gửi')))))
      })),
    error && h('div', { className: 'small text-danger px-3 pb-1', role: 'alert' }, error),
    !canSend && h('div', { className: 'small text-muted border-top p-3' }, 'Bạn không còn học với giảng viên này nên chỉ xem lại được tin cũ.'),
    canSend && files.length > 0 && h('div', { className: 'd-flex flex-wrap gap-1 px-3 pt-2' }, files.map((f, i) =>
      h('span', { key: i, className: 'badge bg-secondary-subtle text-body d-inline-flex align-items-center gap-1 mw-100' },
        h('span', { className: 'text-truncate', style: { maxWidth: 180 } }, f.name),
        h('button', { type: 'button', className: 'btn-close', style: { fontSize: '.55rem' }, 'aria-label': 'Bỏ tệp ' + f.name, disabled: sending,
          onClick: () => setFiles(p => p.filter((_, j) => j !== i)) })))),
    canSend && h('form', { className: 'chat-input', onSubmit: (e) => { e.preventDefault(); send() } },
      h('input', { type: 'file', multiple: true, hidden: true, ref: picker, accept: ATTACH_EXTS.map(x => '.' + x).join(','), onChange: pick }),
      h('button', { type: 'button', className: 'btn btn-outline-secondary', title: 'Đính kèm ảnh hoặc tệp', 'aria-label': 'Đính kèm ảnh hoặc tệp',
        disabled: sending, onClick: () => picker.current.click() }, h('i', { className: 'bi bi-paperclip' })),
      h('textarea', { className: 'form-control', rows: initialText ? 3 : 1, maxLength: 2000, value: text, placeholder: 'Nhập tin nhắn…', 'aria-label': 'Nội dung tin nhắn',
        onChange: (e) => setText(e.target.value),
        onKeyDown: (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() } } }),
      h('button', { className: 'btn btn-primary', type: 'submit', 'aria-label': 'Gửi', disabled: sending || (!text.trim() && !files.length) },
        sending ? h('span', { className: 'spinner-border spinner-border-sm' }) : h('i', { className: 'bi bi-send-fill' }))))
}

// Nối thêm tin vào danh sách, bỏ trùng theo id
const mergeMsgs = (prev, add) => {
  const ids = new Set(prev.map(m => m.id))
  const fresh = add.filter(m => !ids.has(m.id))
  return fresh.length ? [...prev, ...fresh].sort((a, b) => a.id - b.id) : prev
}

// ── Khung hai cột: danh sách bên trái, hội thoại bên phải; điện thoại hiện từng cột ──
function ChatLayout({ title, extra, items, empty, selected, onSelect, onBack, head, chat, picker }) {
  return h('div', { className: 'card border-0 shadow-sm chat-card' },
    h('div', { className: 'row g-0 chat-admin' },
      h('div', { className: `col-md-4 chat-list${selected ? ' d-none d-md-block' : ''}` },
        h('div', { className: 'chat-head' }, h('div', { className: 'flex-grow-1 fw-bold' }, title), extra),
        picker,
        !picker && (items.length === 0 ? empty : items.map(t => h('button', { key: t.id, className: `chat-thread${t.id === selected ? ' active' : ''}`, onClick: () => onSelect(t.id) },
          h(UserAvatar, { name: t.name, src: t.avatar, size: 40, color: t.color, online: t.online }),
          h('div', { className: 'flex-grow-1 min-w-0 text-start' },
            h('div', { className: 'd-flex justify-content-between gap-2' },
              h('span', { className: `text-truncate ${t.unread ? 'fw-bold' : 'fw-semibold'}` }, t.name),
              t.time && h('small', { className: 'text-muted flex-shrink-0' }, t.time)),
            h('div', { className: 'd-flex justify-content-between gap-2' },
              h('small', { className: `text-truncate ${t.unread ? 'text-body fw-semibold' : 'text-muted'}` }, t.sub),
              t.unread > 0 && h('span', { className: 'badge bg-danger rounded-pill flex-shrink-0' }, t.unread))))))),
      h('div', { className: `col-md-8 d-flex flex-column min-w-0${selected ? '' : ' d-none d-md-flex'}` },
        !head ? h('div', { className: 'm-auto text-center text-muted p-5' }, h('i', { className: 'bi bi-chat-dots fs-1 d-block mb-2' }), 'Chọn một hội thoại để xem và trả lời')
          : h(window.React.Fragment, null,
              h('div', { className: 'chat-head' },
                h('button', { className: 'btn btn-sm btn-light d-md-none', 'aria-label': 'Quay lại danh sách', onClick: onBack }, h('i', { className: 'bi bi-arrow-left' })),
                h(UserAvatar, { name: head.name, src: head.avatar, size: 40, color: head.color, online: head.online }),
                h('div', { className: 'flex-grow-1 min-w-0' },
                  h('div', { className: 'fw-bold text-truncate' }, head.name),
                  h('div', { className: 'small text-muted text-truncate' }, head.about))),
              chat))))
}

// ── Người hỏi: chọn nơi nhận (đơn vị hoặc giảng viên) ──
function SendView({ user, subjects, intent }) {
  const [boxes, setBoxes] = useState(null)
  const [sel, setSel] = useState(null)
  const [draft, setDraft] = useState('')
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const first = useRef(true)

  const load = useCallback(async () => {
    try {
      const r = await chatBoxes()
      setBoxes(r.boxes)
      if (first.current) {
        first.current = false
        const target = resolveIntent(intent, r.boxes)
        setNotice(target.notice)
        if (target.box) { setSel(target.box); setDraft(intent.text || '') }
      }
    } catch (e) { setError(e.message); setBoxes(b => b || []) }
  }, [intent])

  useEffect(() => {
    load()
    return subscribe((ev) => { if (ev.type === 'chat' || ev.type === 'read' || (ev.type === 'conn' && ev.connected)) load() })
  }, [load])

  if (!boxes) return h('div', { className: 'p-5 text-center' }, h('div', { className: 'spinner-border text-primary' }))
  const subjectNames = (b) => b.subjectIds.map(id => subjects.find(s => String(s.id) === String(id))?.name).filter(Boolean).join(', ')
  const view = (b) => {
    const unit = BOX_INFO[b.box]
    const about = unit ? unit.hint : 'Giảng viên' + (subjectNames(b) ? ' · ' + subjectNames(b) : '')
    return { id: b.box, name: b.name, avatar: b.avatar, color: unit?.color || ROLES.teacher.color, online: b.online, unread: b.box === sel ? 0 : b.unread,
      time: b.last ? fmtTime(b.last.ts) : '', sub: b.unread && b.last ? preview(b.last, !b.last.fromStaff) : about, about }
  }
  const cur = boxes.find(b => b.box === sel)
  const head = cur && view(cur)
  return h(window.React.Fragment, null,
    (notice || error) && h('div', { className: 'alert alert-warning py-2 small', role: 'alert' }, notice || error),
    h(ChatLayout, {
      title: 'Gửi đến', items: boxes.map(view), selected: sel, head,
      empty: h('div', { className: 'p-4 text-center text-muted small' }, 'Chưa có nơi nhận nào.'),
      onSelect: (id) => { if (id !== sel) { setSel(id); setDraft(''); setNotice('') } }, onBack: () => { setSel(null); setDraft('') },
      chat: cur && h(Chat, { key: cur.box, user, target: { box: cur.box }, peer: head, initialText: draft, canSend: cur.canSend,
        placeholder: 'Chưa có tin nhắn. Hãy mô tả vấn đề và đính kèm minh chứng nếu có.' }),
    }))
}

// Giáo viên chọn sinh viên mình dạy để nhắn trước
function StudentPicker({ students, onPick }) {
  const [q, setQ] = useState('')
  const key = q.trim().toLowerCase()
  const found = students.filter(s => !key || [s.name, s.username, s.className].some(v => String(v).toLowerCase().includes(key)))
  return h('div', { className: 'p-2' },
    h('input', { className: 'form-control form-control-sm mb-1', placeholder: 'Tìm tên, tài khoản, lớp…', 'aria-label': 'Tìm sinh viên', autoFocus: true,
      value: q, onChange: e => setQ(e.target.value) }),
    found.length === 0 && h('div', { className: 'p-3 text-center text-muted small' }, 'Không tìm thấy sinh viên.'),
    found.slice(0, 50).map(s => h('button', { key: s.uid, className: 'chat-thread', onClick: () => onPick(s.uid) },
      h(UserAvatar, { name: s.name, src: s.avatar, size: 32, color: ROLES.student.color }),
      h('div', { className: 'min-w-0 text-start' },
        h('div', { className: 'fw-semibold text-truncate' }, s.name),
        h('small', { className: 'text-muted' }, [s.username, s.className].filter(Boolean).join(' · '))))),
    found.length > 50 && h('div', { className: 'small text-muted p-2' }, `Còn ${found.length - 50} sinh viên, hãy gõ thêm để lọc.`))
}

// ── Bên nhận: hộp thư đến của đơn vị hoặc của riêng giáo viên ──
function InboxView({ user, intent }) {
  const [threads, setThreads] = useState([])
  const [sel, setSel] = useState(intent?.thread || null)
  const [error, setError] = useState('')
  const [perm, setPerm] = useState(desktopPermission())
  const [students, setStudents] = useState([])
  const [picking, setPicking] = useState(false)
  const timer = useRef(null)
  const teacher = user.role === 'teacher'
  useEffect(() => { if (teacher) chatStudents().then(r => setStudents(r.students)).catch(e => setError(e.message)) }, [teacher])

  const load = useCallback(async () => {
    try { const r = await chatThreads(); setThreads(r.threads) } catch (e) { setError(e.message) }
  }, [])

  useEffect(() => {
    load()
    const soon = () => { clearTimeout(timer.current); timer.current = setTimeout(load, 250) }
    const off = subscribe((ev) => {
      if (ev.type === 'chat' || ev.type === 'read' || (ev.type === 'conn' && ev.connected)) soon()
      else if (ev.type === 'presence') setThreads(ts => ts.map(t => (t.thread === ev.uid ? { ...t, online: ev.online } : t)))
    })
    return () => { off(); clearTimeout(timer.current) }
  }, [load])

  const view = (t) => ({ id: t.thread, name: t.name, avatar: t.avatar, color: ROLES[t.role]?.color || '#4e73df', online: t.online,
    unread: t.thread === sel ? 0 : t.unread, time: t.last ? fmtTime(t.last.ts) : '', sub: t.last ? preview(t.last, t.last.fromStaff) : 'Cuộc trò chuyện mới',
    about: `${ROLES[t.role]?.label || t.role} · ${t.username}` })
  const fresh = students.find(s => s.uid === sel)      // chưa có tin nào: dựng từ danh sách sinh viên
  const cur = threads.find(t => t.thread === sel) || (fresh && { ...fresh, thread: fresh.uid, role: 'student', unread: 0, last: null })
  const head = cur && view(cur)
  return h(window.React.Fragment, null,
    error && h('div', { className: 'alert alert-warning py-2 small', role: 'alert' }, error),
    h(ChatLayout, {
      title: h(window.React.Fragment, null, h('i', { className: 'bi bi-inbox me-2' }), 'Hộp thư đến'),
      picker: picking && h(StudentPicker, { students, onPick: (id) => { setSel(id); setPicking(false) } }),
      extra: h('div', { className: 'd-flex gap-1' }, teacher && h('button', { className: 'btn btn-primary btn-sm', onClick: () => setPicking(p => !p) },
        picking ? 'Đóng' : h(window.React.Fragment, null, h('i', { className: 'bi bi-pencil-square me-1' }), 'Nhắn sinh viên')), canDesktopNotify() && perm !== 'granted' && h('button', { className: 'btn btn-outline-primary btn-sm', title: 'Nhận thông báo khi có tin mới, kể cả khi đang ở tab khác',
        onClick: async () => setPerm(await askDesktopPermission()), disabled: perm === 'denied' },
        h('i', { className: 'bi bi-bell me-1' }), perm === 'denied' ? 'Bị chặn' : 'Bật thông báo')),
      items: threads.map(view), selected: sel, onSelect: setSel, onBack: () => setSel(null), head,
      empty: h('div', { className: 'p-4 text-center text-muted small' }, h('i', { className: 'bi bi-chat-square-text fs-2 d-block mb-2' }), 'Chưa có tin nhắn nào gửi đến.'),
      chat: cur && h(Chat, { key: cur.thread, user, target: { thread: cur.thread }, peer: head, placeholder: 'Chưa có tin nhắn.' }),
    }))
}

export default function Contact({ user, subjects = [], intent }) {
  const server = isFirebaseReady() && user?.uid
  const hasInbox = !!ownBox(user)
  const canSend = user?.role !== 'admin'
  const [tab, setTab] = useState(() => (!hasInbox || (canSend && (intent?.to || intent?.box)) ? 'send' : 'inbox'))
  const [counts, setCounts] = useState({ inbox: 0, mine: 0 })
  useEffect(() => {
    if (!server) return
    const refresh = () => chatStatus().then(setCounts).catch(() => {})
    refresh()
    return subscribe((ev) => { if (ev.type === 'chat' || ev.type === 'read') refresh() })
  }, [server])

  const tabButton = (key, label, n) => h('li', { className: 'nav-item' },
    h('button', { className: `nav-link${tab === key ? ' active' : ''}`, onClick: () => setTab(key) }, label,
      n > 0 && h('span', { className: 'badge bg-danger ms-2' }, n)))
  const subtitle = user?.role === 'admin' ? 'Nhận và trả lời tin nhắn gửi quản trị viên theo thời gian thực'
    : user?.role === 'student' ? 'Nhắn tin cho giảng viên, Phòng Đào tạo, Phòng Tài chính hoặc quản trị viên'
    : 'Trả lời tin gửi đến bạn và liên hệ các đơn vị'

  return h('div', { className: 'container-fluid py-4' },
    h('div', { className: 'mb-3' },
      h('h4', { className: 'fw-bold mb-1' }, h('i', { className: 'bi bi-headset me-2', style: { color: 'var(--primary)' } }), 'Liên hệ'),
      h('small', { className: 'text-muted' }, subtitle)),
    !server
      ? h('div', { className: 'alert alert-warning' }, h('i', { className: 'bi bi-wifi-off me-2' }), 'Chức năng nhắn tin cần kết nối máy chủ. Bạn đang ở chế độ cục bộ.')
      : h(window.React.Fragment, null,
          hasInbox && canSend && h('ul', { className: 'nav nav-pills mb-3 gap-1' },
            tabButton('inbox', 'Hộp thư đến', counts.inbox), tabButton('send', 'Gửi liên hệ', counts.mine)),
          tab === 'inbox' ? h(InboxView, { user, intent }) : h(SendView, { user, subjects, intent }),
          canSend && h('div', { className: 'row g-3 mt-1' },
            h('div', { className: 'col-lg-4' },
              h('div', { className: 'card border-0 shadow-sm p-3 h-100' },
                h('div', { className: 'fw-bold mb-3', style: { color: 'var(--primary)' } }, 'Thông tin liên hệ'),
                SUPPORT_INFO.map(s => h('div', { key: s.label, className: 'd-flex gap-2 mb-2' },
                  h('i', { className: `bi bi-${s.icon} text-primary mt-1` }),
                  h('div', null, h('div', { className: 'small text-muted' }, s.label), h('div', { className: 'small fw-semibold' }, s.value)))))),
            h('div', { className: 'col-lg-8' },
              h('div', { className: 'card border-0 shadow-sm p-3 h-100' },
                h('div', { className: 'fw-bold mb-2', style: { color: 'var(--primary)' } }, 'Câu hỏi thường gặp'),
                FAQ_ITEMS.map((f, i) => h(FaqItem, { key: i, item: f })))))))
}
