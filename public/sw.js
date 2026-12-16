// public/sw.js – Service worker tối thiểu của PWA ([D3] mục 17)
//
// Chỉ dùng để: (1) hiện thông báo nhắc deadline trên điện thoại (Chrome Android không cho trang gọi
// `new Notification()`, phải qua service worker); (2) bấm vào thông báo thì mở lại trang Deadline.
//
// CỐ Ý KHÔNG có sự kiện `fetch` và không lưu đệm gì: mọi yêu cầu đi thẳng tới máy chủ như khi chưa có PWA.
// Nếu lưu đệm index.html hoặc tệp JS, điện thoại sẽ giữ bản cũ sau mỗi lần triển khai (bài học G4, biên bản
// kiem-thu-g4 mục 7.6). Muốn thêm chạy ngoại tuyến thì phải có cách cập nhật bản mới trước.

self.addEventListener('install', () => self.skipWaiting())
self.addEventListener('activate', (event) => event.waitUntil(self.clients.claim()))

// Web Push: máy chủ gửi { title, body, tag, page, intent } khi có tin nhắn Liên hệ (xem server/webpush.py push_payload).
// Nếu ứng dụng đang mở, đang hiện và đang được dùng thì bỏ qua: trang đã tự báo qua SSE (chuông, toast, âm).
// Riêng iPhone/iPad: Safari bắt buộc mọi push đều phải hiện thông báo (bỏ qua vài lần là bị hủy đăng ký), nên không bỏ qua;
// thông báo cùng `tag` với thông báo trong trang nên chỉ thay thế nhau, không chồng.
self.addEventListener('push', (event) => {
  let d = {}
  try { d = event.data ? event.data.json() : {} } catch { d = { body: event.data ? event.data.text() : '' } }
  if (!d || typeof d !== 'object') d = {}
  event.waitUntil((async () => {
    const wins = await self.clients.matchAll({ type: 'window', includeUncontrolled: true })
    const ios = /iPhone|iPad|iPod/.test(self.navigator.userAgent)
    if (!ios && wins.some((c) => c.visibilityState === 'visible' && c.focused)) return
    await self.registration.showNotification(String(d.title || 'StudyTask'), {
      body: String(d.body || ''), tag: d.tag ? String(d.tag) : undefined, icon: 'icon-192.png', badge: 'icon-192.png',
      data: { page: d.page || 'contact', intent: d.intent || null },
    })
  })())
})

self.addEventListener('notificationclick', (event) => {
  event.notification.close()
  const page = (event.notification.data && event.notification.data.page) || 'deadlines'
  const intent = (event.notification.data && event.notification.data.intent) || null   // tin nhắn: mở đúng cuộc trò chuyện
  event.waitUntil((async () => {
    const wins = await self.clients.matchAll({ type: 'window', includeUncontrolled: true })
    const win = wins.find((c) => new URL(c.url).origin === self.location.origin)
    if (win) {
      win.postMessage({ type: 'studytask-open', page, intent })
      return win.focus()
    }
    return self.clients.openWindow(self.registration.scope)
  })())
})
