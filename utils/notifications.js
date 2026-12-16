// utils/notifications.js – Chuông thông báo: gộp thông báo tin nhắn (Liên hệ) vào danh sách và đếm chưa đọc (thuần logic).
// Một nguồn duy nhất: số trên chuông, tiêu đề tab và danh sách trong chuông đều tính từ cùng một mảng.
// Thông báo "bền" (tin nhắn) chỉ hết chưa đọc khi người dùng đọc cuộc trò chuyện (máy chủ đánh dấu read),
// không hết chỉ vì mở chuông; các thông báo còn lại (deadline, lịch thi...) hết chưa đọc khi mở chuông.

const CHAT_SORT = -10   // tin nhắn đứng đầu danh sách

const clip = (s, n = 90) => { const t = String(s || '').replace(/\s+/g, ' ').trim(); return t.length > n ? t.slice(0, n - 1) + '…' : t }
const lastText = (m) => (m ? (m.text ? clip(m.text) : 'Đã gửi tệp đính kèm') : '')

// Thời gian ngắn gọn: "vừa xong", "5 phút trước", "3 giờ trước", "hôm qua", "12/12". ts: giây (như máy chủ trả).
export function notifTime(ts, nowMs = Date.now()) {
  if (!ts) return ''
  const diff = Math.max(0, Math.floor(nowMs / 1000 - ts))
  if (diff < 60) return 'vừa xong'
  if (diff < 3600) return `${Math.floor(diff / 60)} phút trước`
  if (diff < 86400) return `${Math.floor(diff / 3600)} giờ trước`
  if (diff < 172800) return 'hôm qua'
  const d = new Date(ts * 1000)
  return `${d.getDate()}/${d.getMonth() + 1}`
}

// boxes: GET /chat/boxes (người hỏi: phòng/giáo viên trả lời mình); threads: GET /chat/threads (hộp thư mình nhận);
// total: GET /chat/status .unread. Mỗi cuộc trò chuyện còn tin chưa đọc là một dòng; phần chênh với total
// (danh sách chưa tải xong, quá giới hạn 200...) gom vào một dòng chung để số đếm và danh sách luôn khớp.
export function chatNotifications({ boxes = [], threads = [], total = 0, nowMs = Date.now() } = {}) {
  const out = []
  let counted = 0
  for (const b of boxes) {
    if (!(b.unread > 0)) continue
    counted += b.unread
    out.push({ id: `chat-box-${b.box}`, page: 'contact', intent: { box: b.box }, persistent: true, unread: b.unread,
      icon: 'chat-dots-fill', color: '#4e73df', title: `${b.name || 'Nơi nhận'} đã trả lời`,
      desc: `${lastText(b.last)}${b.unread > 1 ? ` (${b.unread} tin chưa đọc)` : ''}`,
      time: notifTime(b.last?.ts, nowMs), sort: CHAT_SORT - (b.last?.ts || 0) / 1e10 })
  }
  for (const t of threads) {
    if (!(t.unread > 0)) continue
    counted += t.unread
    out.push({ id: `chat-thread-${t.thread}`, page: 'contact', intent: { thread: t.thread }, persistent: true, unread: t.unread,
      icon: 'chat-left-text-fill', color: '#1cc88a', title: `${t.name || 'Người dùng'} vừa nhắn tin`,
      desc: `${lastText(t.last)}${t.unread > 1 ? ` (${t.unread} tin chưa đọc)` : ''}`,
      time: notifTime(t.last?.ts, nowMs), sort: CHAT_SORT - (t.last?.ts || 0) / 1e10 })
  }
  if (total > counted) {
    const n = total - counted
    out.push({ id: 'chat-other', page: 'contact', intent: null, persistent: true, unread: n,
      icon: 'chat-dots-fill', color: '#4e73df', title: 'Tin nhắn chưa đọc',
      desc: `Bạn có ${n} tin nhắn chưa đọc trong trang Liên hệ`, time: '', sort: CHAT_SORT + 1 })
  }
  return out
}

// Gộp thông báo thường với thông báo tin nhắn, sắp theo `sort` (nhỏ trước)
export const mergeNotifications = (base = [], chat = []) => [...chat, ...base].sort((a, b) => a.sort - b.sort)

export const isUnread = (n, seen = []) => (n.persistent ? true : !seen.includes(n.id))

// Số hiện trên chuông = số dòng chưa đọc trong danh sách
export const countUnread = (list = [], seen = []) => list.filter(n => isUnread(n, seen)).length

// Mở chuông: đánh dấu đã xem các thông báo thường (không đụng tới tin nhắn); bỏ id không còn trong danh sách
export function markSeen(prev = [], list = []) {
  const live = list.filter(n => !n.persistent).map(n => n.id)
  return Array.from(new Set([...prev.filter(id => live.includes(id)), ...live]))
}

export const tabTitle = (base, count) => (count > 0 ? `(${count > 99 ? '99+' : count}) ${base}` : base)
