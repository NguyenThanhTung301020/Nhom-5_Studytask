// components/ChatNotifier.jsx – Thông báo nổi khi có tin nhắn hỗ trợ mới (góc dưới bên phải).
// Cũng dùng cho nhắc deadline ([D3] mục 17): ô có `icon` thay cho ảnh đại diện, `page` là trang mở khi bấm.
import { useEffect } from 'react'
import UserAvatar from './UserAvatar.js'

function Toast({ t, onClose, onOpen }) {
  useEffect(() => {
    const id = setTimeout(() => onClose(t.id), 9000)
    return () => clearTimeout(id)
  }, [t.id])
  return (
    <div className="chat-toast" role="alert" onClick={() => onOpen(t)}>
      {t.icon
        ? <span className="chat-toast-icon"><i className={'bi bi-' + t.icon} /></span>
        : <UserAvatar name={t.name} src={t.avatar} size={38} />}
      <div className="flex-grow-1 min-w-0">
        <div className="fw-semibold small text-truncate">{t.name}</div>
        <div className="small text-muted chat-toast-text">{t.text}</div>
      </div>
      <button className="btn-close btn-close-sm" aria-label="Đóng" onClick={(e) => { e.stopPropagation(); onClose(t.id) }} />
    </div>
  )
}

export default function ChatNotifier({ toasts, onClose, onOpen }) {
  if (!toasts.length) return null
  return (
    <div className="chat-toast-stack">
      {toasts.map(t => <Toast key={t.id} t={t} onClose={onClose} onOpen={onOpen} />)}
    </div>
  )
}
