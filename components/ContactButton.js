// components/ContactButton.js – Nút liên hệ trực tiếp: mở trang Liên hệ với nơi nhận và dòng ngữ cảnh điền sẵn.
// Người dùng vẫn tự bấm gửi. Không hiện với vai trò không gửi được tới nơi nhận đó.
import { canContactKind } from '../utils/contact.js'

const { createElement: h } = window.React

export const openContact = (intent) => window.dispatchEvent(new CustomEvent('studytask-open', { detail: { page: 'contact', intent } }))

export default function ContactButton({ role, to, subjectId, text, label, className = 'btn btn-sm btn-outline-primary' }) {
  if (!canContactKind(role, to)) return null
  return h('button', { type: 'button', className, onClick: () => openContact({ to, subjectId, text }) },
    h('i', { className: 'bi bi-chat-dots me-1' }), label)
}
