// utils/chat.js – Liên hệ: kết nối thời gian thực (SSE /api/events) + API tin nhắn
import { apiCall } from './firebase.js'
import { syncPush } from './webpush.js'

const listeners = new Set()
let es = null
let state = { connected: false, supportOnline: false }

export const subscribe = (fn) => { listeners.add(fn); return () => listeners.delete(fn) }
export const getRealtimeState = () => state
const emit = (ev) => listeners.forEach(fn => { try { fn(ev) } catch (e) { console.error(e) } })

// Mở một luồng sự kiện duy nhất cho cả ứng dụng; trình duyệt tự kết nối lại khi rớt mạng
export function startRealtime() {
  if (es || typeof EventSource === 'undefined') return
  es = new EventSource('/api/events')
  syncPush()   // thiết bị đã bật thông báo đẩy: gắn lại đăng ký với phiên đăng nhập này
  es.onopen = () => { state = { ...state, connected: true }; emit({ type: 'conn', connected: true }) }
  es.onerror = () => { state = { ...state, connected: false }; emit({ type: 'conn', connected: false }) }
  es.onmessage = (m) => {
    let ev
    try { ev = JSON.parse(m.data) } catch { return }
    if (ev.type === 'hello') state = { ...state, supportOnline: !!ev.supportOnline }
    if (ev.type === 'support') state = { ...state, supportOnline: !!ev.online }
    emit(ev)
  }
}

export function stopRealtime() {
  if (es) { es.close(); es = null }
  state = { connected: false, supportOnline: false }
}

// target: { box } khi là người hỏi, { thread } khi trả lời trong hộp thư của mình
export const chatStatus   = () => apiCall('GET', '/chat/status')
export const chatBoxes    = () => apiCall('GET', '/chat/boxes')
export const chatThreads  = () => apiCall('GET', '/chat/threads')
export const chatStudents = () => apiCall('GET', '/chat/students')
export const chatMessages = (target, after = 0) =>
  apiCall('GET', `/chat/messages?after=${after}&` + new URLSearchParams(target))
export const chatSend     = (target, text, files = []) => apiCall('POST', '/chat/messages', { ...target, text, files })
export const chatRead     = (target) => apiCall('POST', '/chat/read', target)
export async function chatUpload(file) {
  const res = await fetch('/api/chat/upload?filename=' + encodeURIComponent(file.name), { method: 'POST', credentials: 'same-origin', body: file })
  const data = await res.json().catch(() => null)
  if (!res.ok) throw new Error(data?.error?.message || `Tải tệp lỗi (${res.status})`)
  return data
}

// ── Thông báo: trình duyệt + âm "ting" ──
export const canDesktopNotify = () => typeof Notification !== 'undefined'
export const desktopPermission = () => (canDesktopNotify() ? Notification.permission : 'unsupported')
export const askDesktopPermission = () => (canDesktopNotify() ? Notification.requestPermission() : Promise.resolve('unsupported'))

export function desktopNotify(title, body, tag, onClick) {
  if (!canDesktopNotify() || Notification.permission !== 'granted') return
  try {
    const n = new Notification(title, { body, tag })
    n.onclick = () => { window.focus(); onClick && onClick(); n.close() }
  } catch { /* một số trình duyệt di động chỉ cho phép qua service worker */ }
}

let audioCtx = null
export function beep() {
  try {
    audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)()
    const o = audioCtx.createOscillator(), g = audioCtx.createGain()
    o.type = 'sine'; o.frequency.value = 880
    g.gain.setValueAtTime(0.0001, audioCtx.currentTime)
    g.gain.exponentialRampToValueAtTime(0.15, audioCtx.currentTime + 0.02)
    g.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + 0.35)
    o.connect(g); g.connect(audioCtx.destination)
    o.start(); o.stop(audioCtx.currentTime + 0.4)
  } catch { /* trình duyệt chưa cho phát âm thanh trước khi người dùng tương tác */ }
}
