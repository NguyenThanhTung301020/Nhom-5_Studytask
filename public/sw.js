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
