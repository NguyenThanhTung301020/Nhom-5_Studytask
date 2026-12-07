// Kiểm thử đầu cuối (việc 1 tuần 10, [D3] mục 13). Chạy: npm run build rồi npm run test:e2e
import { defineConfig, devices } from '@playwright/test'

const py = process.platform === 'win32' ? 'python' : 'python3'

export default defineConfig({
  testDir: 'tests/e2e',
  timeout: 30_000,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? 'list' : 'html',
  globalSetup: './tests/e2e/global-setup.mjs',
  use: { baseURL: 'http://127.0.0.1:4173', trace: 'retain-on-failure' },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: [
    { command: `${py} tests/e2e/api_e2e.py`, url: 'http://127.0.0.1:8787/api/auth/me', reuseExistingServer: false, timeout: 30_000 },
    { command: 'npm run preview', url: 'http://127.0.0.1:4173', reuseExistingServer: !process.env.CI, timeout: 30_000 },
  ],
})