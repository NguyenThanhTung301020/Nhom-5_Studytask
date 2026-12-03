// Điểm vào của Vite (index.html). Thứ tự import quan trọng: React phải có trên `window` trước khi nạp app.js.
import './utils/reactGlobal.js'
// PWA ([D3] mục 17): nạp sớm để kịp bắt sự kiện "beforeinstallprompt" của trình duyệt
import { registerServiceWorker } from './utils/pwa.js'
import './app.js'

registerServiceWorker()
