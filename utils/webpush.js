// utils/webpush.js – Web Push: nhận thông báo tin nhắn Liên hệ kể cả khi ứng dụng đã đóng
//
// Phần đầu là hàm thuần (kiểm thử bằng node). Phần sau chạy trong trình duyệt: đăng ký `pushManager`, gửi đăng ký lên
// máy chủ (POST /api/push/subscribe). Máy chủ giữ đăng ký theo tài khoản + thiết bị và chỉ gửi khi phiên đăng nhập còn hiệu lực.
import { apiCall } from './firebase.js'

/** Khóa công khai VAPID (base64url) → Uint8Array cho `applicationServerKey`. */
export function urlBase64ToUint8Array(b64) {
  const s = String(b64 || '').replace(/-/g, '+').replace(/_/g, '/')
  const raw = atob(s + '='.repeat((4 - (s.length % 4)) % 4))
  return Uint8Array.from(raw, (c) => c.charCodeAt(0))
}

/** So hai khóa (Uint8Array/ArrayBuffer) – để biết đăng ký cũ có dùng đúng khóa VAPID hiện tại không. */
export function sameKey(a, b) {
  if (!a || !b) return false
  const x = new Uint8Array(a), y = new Uint8Array(b)
  return x.length === y.length && x.every((v, i) => v === y[i])
}

/** `PushSubscription.toJSON()` → thân yêu cầu gửi lên máy chủ; null nếu thiếu khóa. */
export function subscriptionBody(sub) {
  const j = sub && (typeof sub.toJSON === 'function' ? sub.toJSON() : sub)
  if (!j || !j.endpoint || !j.keys || !j.keys.p256dh || !j.keys.auth) return null
  return { endpoint: j.endpoint, keys: { p256dh: j.keys.p256dh, auth: j.keys.auth } }
}

/**
 * Trạng thái nút bật thông báo đẩy.
 * @param env { supported, ios, standalone, permission, subscribed, serverEnabled }
 * @returns { kind, canToggle, on, text }  kind: unsupported | ios-install | server-off | blocked | on | off
 */
export function pushState({ supported, ios, standalone, permission, subscribed, serverEnabled = true } = {}) {
  if (!supported) {
    return ios && !standalone
      ? { kind: 'ios-install', canToggle: false, on: false, text: 'Trên iPhone/iPad (iOS 16.4 trở lên), hãy thêm StudyTask ra màn hình chính rồi mở từ biểu tượng đó để bật thông báo.' }
      : { kind: 'unsupported', canToggle: false, on: false, text: 'Trình duyệt này không hỗ trợ thông báo đẩy.' }
  }
  if (!serverEnabled) return { kind: 'server-off', canToggle: false, on: false, text: 'Máy chủ chưa bật thông báo đẩy.' }
  if (permission === 'denied') return { kind: 'blocked', canToggle: false, on: false, text: 'Trình duyệt đang chặn thông báo của trang. Mở cài đặt trang (biểu tượng ổ khóa) để cho phép.' }
  const on = permission === 'granted' && !!subscribed
  return { kind: on ? 'on' : 'off', canToggle: true, on, text: on ? 'Đã bật: tin nhắn mới hiện ở thông báo điện thoại kể cả khi đóng ứng dụng.' : 'Nhận thông báo tin nhắn mới kể cả khi đóng ứng dụng.' }
}

// ── Phần chạy trong trình duyệt ──
const hasWindow = typeof window !== 'undefined' && typeof navigator !== 'undefined'
export const pushSupported = () => hasWindow && window.isSecureContext && 'serviceWorker' in navigator && 'PushManager' in window && typeof window.Notification !== 'undefined'

async function registration() {
  if (!pushSupported()) return null
  // `ready` chờ mãi nếu chưa có service worker nào (bản dev) nên chỉ chờ vài giây
  return (await navigator.serviceWorker.getRegistration()) ||
    Promise.race([navigator.serviceWorker.ready, new Promise((r) => setTimeout(() => r(null), 3000))])
}

export async function currentSubscription() {
  try { const reg = await registration(); return reg ? await reg.pushManager.getSubscription() : null } catch { return null }
}

export const fetchPushKey = () => apiCall('GET', '/push/key')

/** Bật: xin quyền (phải gọi từ thao tác bấm của người dùng), đăng ký push, gửi lên máy chủ. Trả về trạng thái quyền. */
export async function enablePush() {
  if (!pushSupported()) return 'unsupported'
  const perm = window.Notification.permission === 'granted' ? 'granted' : await window.Notification.requestPermission()
  if (perm !== 'granted') return perm
  const { enabled, publicKey } = await fetchPushKey()
  if (!enabled || !publicKey) throw new Error('Máy chủ chưa bật thông báo đẩy.')
  const reg = await registration()
  if (!reg) throw new Error('Service worker chưa sẵn sàng, hãy tải lại trang rồi thử lại.')
  const key = urlBase64ToUint8Array(publicKey)
  let sub = await reg.pushManager.getSubscription()
  if (sub && !sameKey(sub.options && sub.options.applicationServerKey, key)) { await sub.unsubscribe().catch(() => {}); sub = null }   // khóa VAPID đã đổi
  if (!sub) sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: key })
  await apiCall('POST', '/push/subscribe', subscriptionBody(sub))
  return 'granted'
}

/** Tắt trên thiết bị này: xóa đăng ký ở máy chủ rồi hủy đăng ký trình duyệt. */
export async function disablePush() {
  const sub = await currentSubscription()
  if (!sub) return
  await apiCall('POST', '/push/unsubscribe', { endpoint: sub.endpoint }).catch(() => {})
  await sub.unsubscribe().catch(() => {})
}

/** Sau mỗi lần đăng nhập/mở ứng dụng: nếu thiết bị đã bật thì gửi lại đăng ký để gắn với phiên đăng nhập hiện tại. Im lặng khi lỗi. */
export async function syncPush() {
  try {
    if (!pushSupported() || window.Notification.permission !== 'granted') return
    const sub = await currentSubscription()
    const body = subscriptionBody(sub)
    if (body) await apiCall('POST', '/push/subscribe', body)
  } catch { /* chưa đăng nhập hoặc máy chủ chưa bật push: bỏ qua */ }
}
