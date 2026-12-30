// Kiểm thử đầu cuối (việc 1 tuần 10, [D3] mục 13). Chạy: npm run build rồi npm run test:e2e
import { defineConfig, devices } from '@playwright/test'

const py = process.platform === 'win32' ? 'python' : 'python3'

// DO_PHU=1 (npm run test:coverage:ui): chạy trên máy chủ Vite thay cho bản dựng, để số dòng khớp với tệp nguồn
const doPhu = !!process.env.DO_PHU
const web = doPhu ? 'http://127.0.0.1:5500' : 'http://127.0.0.1:4173'

export default defineConfig({
  testDir: 'tests/e2e',
  timeout: 30_000,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? 'list' : 'html',
  globalSetup: './tests/e2e/global-setup.mjs',
  use: { baseURL: web, timezoneId: 'Asia/Ho_Chi_Minh', trace: 'retain-on-failure' },
  // PW_CHANNEL=chrome: dùng Chrome có sẵn trên máy, không cần tải Chromium
  // Ba nhóm chạy lần lượt: mọi ca dùng chung một API tạm, nhân viên đăng nhập là trang ghi ngược danh sách vừa đọc, nên không để hai nhóm cùng ghi
  projects: [
    { name: 'chinh', testIgnore: /(nghiep-vu|mo-moi-trang)\.spec/ },
    { name: 'nghiep-vu', testMatch: /nghiep-vu\.spec/, dependencies: ['chinh'] },
    { name: 'mo-moi-trang', testMatch: /mo-moi-trang\.spec/, dependencies: ['nghiep-vu'] },
  ].map(p => ({ ...p, use: { ...devices['Desktop Chrome'], channel: process.env.PW_CHANNEL || undefined } })),
  webServer: [
    { command: `${py} tests/e2e/api_e2e.py`, url: 'http://127.0.0.1:8787/api/auth/me', reuseExistingServer: false, timeout: 30_000 },
    { command: doPhu ? 'npm run dev' : 'npm run preview', url: web, reuseExistingServer: !process.env.CI, timeout: 30_000 },
  ],
})