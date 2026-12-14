// Cấu hình Vite ([D3] mục 9, bước 2). npm run dev | npm run build | npm run preview
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Chạy trên máy cá nhân cùng API Python (server/studytask_api.py serve): chuyển /api tới cổng 8787.
// changeOrigin: false để giữ header Host như nginx; nếu đổi, API từ chối với "Origin không hợp lệ".
const server = { host: '127.0.0.1', proxy: { '/api': { target: 'http://127.0.0.1:8787', changeOrigin: false },
  // tệp đính kèm tin tức: giống location /uploads/notices/ của nginx
  '/uploads/theses': { target: 'http://127.0.0.1:8787', changeOrigin: false, rewrite: p => p.replace('/uploads/theses', '/api/files/theses') },
  '/uploads/notices': { target: 'http://127.0.0.1:8787', changeOrigin: false, rewrite: p => p.replace('/uploads/notices', '/api/files/notices') } } }

export default defineConfig({
  base: './',                 // đường dẫn tương đối, như bản chạy trước khi có bước build
  plugins: [react()],
  build: {
    outDir: 'dist', emptyOutDir: true,
    // Giữ khả năng chạy trên trình duyệt cũ như trước khi có bước build. Mặc định của Vite (Safari 16.4+)
    // đổi `@media (max-width: …)` sang cú pháp mới, điện thoại iOS cũ hơn sẽ mất bố cục di động.
    target: ['chrome87', 'edge88', 'firefox78', 'safari14'],
  },
  server: { ...server, port: 5500, strictPort: true },
  preview: { ...server, port: 4173, strictPort: true },
})
