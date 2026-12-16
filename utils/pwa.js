// utils/pwa.js – PWA tối thiểu ([D3] mục 17): đăng ký service worker, cài lên màn hình, nhắc deadline
//
// Phần đầu là hàm thuần (kiểm thử được bằng node, không đụng tới window). Phần sau chỉ chạy trong trình duyệt.

// ── Nhắc deadline khi trang đang mở ──
// Nhắc khi còn hôm nay hoặc ngày mai. Deadline quá hạn không nhắc lại (đã có ở chuông thông báo),
// để lần đầu mở trang không bị dồn hàng loạt thông báo.
export const REMIND_LEVELS = { 0: 'today', 1: 'tomorrow' }
export const REMIND_TEXT = { today: 'Đến hạn hôm nay', tomorrow: 'Hạn ngày mai' }
export const CHECK_EVERY_MS = 5 * 60 * 1000

export const remindLevel = (days) => REMIND_LEVELS[days] || null

// Khóa của một lần nhắc: đổi hạn hoặc chuyển từ "ngày mai" sang "hôm nay" thì nhắc lại một lần
export const reminderKey = (d, level) => `${d.id}:${level}:${d.dueDate}`

/**
 * Các deadline cần nhắc lúc này.
 * @param deadlines  [{ id, title, dueDate, status, subjectId }]
 * @param subjects   [{ id, name }]
 * @param sent       khóa đã nhắc (mảng hoặc Set)
 * @param daysUntil  hàm tính số ngày còn lại (dùng chung getDaysUntil với chuông thông báo)
 * @returns [{ key, id, level, title, body }] theo thứ tự gần hạn trước
 */
export function dueReminders(deadlines, subjects, sent, daysUntil) {
  const done = sent instanceof Set ? sent : new Set(sent || [])
  const subName = (id) => ((subjects || []).find((s) => s.id === id) || {}).name || 'Môn học'
  const out = []
  for (const d of deadlines || []) {
    if (!d || !d.id || !d.dueDate || d.status === 'completed') continue
    const days = daysUntil(d.dueDate)
    const level = remindLevel(days)
    if (!level) continue
    const key = reminderKey(d, level)
    if (done.has(key)) continue
    out.push({ key, id: d.id, level, days, title: d.title || 'Deadline', body: `${subName(d.subjectId)} · ${REMIND_TEXT[level]}` })
  }
  return out.sort((a, b) => a.days - b.days)
}

/** Gộp nhiều lần nhắc thành một thông báo (tránh dồn nhiều thông báo cùng lúc trên điện thoại). */
export function reminderMessage(items) {
  if (!items || !items.length) return null
  if (items.length === 1) return { title: 'Deadline: ' + items[0].title, body: items[0].body }
  const lines = items.slice(0, 3).map((i) => `• ${i.title} (${REMIND_TEXT[i.level].toLowerCase()})`)
  if (items.length > 3) lines.push(`… và ${items.length - 3} deadline khác`)
  return { title: `${items.length} deadline sắp đến hạn`, body: lines.join('\n') }
}

/** Giữ lại khóa của các deadline còn trong danh sách (để bộ nhớ không phình mãi). */
export function pruneSent(sent, deadlines) {
  const ids = new Set((deadlines || []).map((d) => String(d && d.id)))
  return (sent || []).filter((k) => ids.has(String(k).split(':')[0]))
}

// ── Phần chạy trong trình duyệt ──
const hasWindow = typeof window !== 'undefined'
let installEvent = null
const listeners = new Set()
const emit = () => listeners.forEach((fn) => { try { fn() } catch { /* bỏ qua */ } })

if (hasWindow) {
  // Chrome/Edge Android: giữ sự kiện để nút "Cài ứng dụng" gọi lại đúng lúc người dùng bấm
  window.addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); installEvent = e; emit() })
  window.addEventListener('appinstalled', () => { installEvent = null; emit() })
}

/** Báo cho giao diện khi trạng thái "có thể cài" thay đổi. Trả về hàm hủy. */
export const onInstallChange = (fn) => { listeners.add(fn); return () => listeners.delete(fn) }
export const canPromptInstall = () => !!installEvent
export async function promptInstall() {
  if (!installEvent) return 'unavailable'
  const e = installEvent
  installEvent = null; emit()
  e.prompt()
  const choice = await e.userChoice.catch(() => ({ outcome: 'dismissed' }))
  return choice.outcome
}

export const isStandalone = () => hasWindow && (
  (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) || window.navigator.standalone === true)
export const isIOS = () => hasWindow && (/iPad|iPhone|iPod/.test(navigator.userAgent) ||
  (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1))

export const notifySupported = () => hasWindow && typeof window.Notification !== 'undefined'
export const notifyPermission = () => (notifySupported() ? window.Notification.permission : 'unsupported')
export const askNotifyPermission = async () => (notifySupported() ? window.Notification.requestPermission() : 'unsupported')

/** Đăng ký service worker (chỉ trên https hoặc localhost). Không lưu đệm gì, xem public/sw.js. */
export function registerServiceWorker() {
  if (!hasWindow || !('serviceWorker' in navigator) || !window.isSecureContext) return
  const go = () => navigator.serviceWorker.register('./sw.js', { scope: './' })
    .catch((e) => console.warn('[PWA] Không đăng ký được service worker:', e.message))
  if (document.readyState === 'complete') go(); else window.addEventListener('load', go, { once: true })
}

/**
 * Hiện thông báo của hệ điều hành. Ưu tiên qua service worker (bắt buộc trên Chrome Android, iPhone đã cài),
 * không được thì dùng `new Notification()` (máy tính). Trả về true nếu đã hiện.
 */
export async function showSystemNotification(title, body, { tag, page = 'deadlines', intent = null } = {}) {
  if (notifyPermission() !== 'granted') return false
  const opts = { body, tag, icon: 'icon-192.png', badge: 'icon-192.png', data: { page, intent } }
  try {
    const reg = navigator.serviceWorker && await navigator.serviceWorker.getRegistration()
    if (reg) { await reg.showNotification(title, opts); return true }
  } catch { /* thử cách dưới */ }
  try {
    const n = new window.Notification(title, opts)
    n.onclick = () => { window.focus(); window.dispatchEvent(new CustomEvent('studytask-open', { detail: { page, intent } })); n.close() }
    return true
  } catch { return false }
}
