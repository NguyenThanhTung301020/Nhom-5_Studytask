// Dùng thay '@playwright/test' trong các ca e2e. Chạy thường: giống hệt bản gốc.
// Khi DO_PHU=1 (npm run test:coverage:ui): bật đo độ phủ JavaScript của Chromium cho MỌI trang được mở, ghi do-phu/v8-e2e/*.json.
import { test as base, expect } from '@playwright/test'
import { mkdirSync, writeFileSync } from 'node:fs'

const RAW = new URL('../../do-phu/v8-e2e/', import.meta.url)
const live = new Set()
let n = 0

async function start(page) {
  if (live.has(page)) return
  live.add(page)
  await page.coverage.startJSCoverage({ resetOnNavigation: false })
  if (page.goc) return
  page.goc = page.reload                 // tải lại trang thì Chromium bỏ số đo của lần tải trước: chốt số đo rồi mới tải lại
  page.reload = async (...a) => { await stop(page); await start(page); return page.goc(...a) }
}
async function stop(page) {
  live.delete(page)
  if (page.isClosed()) return
  const own = (await page.coverage.stopJSCoverage()).filter(e => /^http:\/\/127\.0\.0\.1:\d+\/(?!node_modules|@)/.test(e.url))
  mkdirSync(RAW, { recursive: true })
  writeFileSync(new URL(`${process.pid}-${n++}.json`, RAW), JSON.stringify(own))
}

export { expect }
export const test = !process.env.DO_PHU ? base : base.extend({
  // trang do ca kiểm thử tự mở bằng browser.newContext() (ca giáo viên và sinh viên dùng hai phiên)
  theoDoi: [async ({ browser }, use) => {
    const goc = browser.newContext
    browser.newContext = async (...a) => {
      const ctx = await goc.apply(browser, a), mo = ctx.newPage
      ctx.newPage = async () => { const p = await mo.call(ctx); await start(p); return p }
      return ctx
    }
    await use()
    browser.newContext = goc
    for (const p of [...live]) await stop(p)
  }, { auto: true }],
  page: async ({ page }, use) => { await start(page); await use(page); if (live.has(page)) await stop(page) },
})

export async function dangNhap(page, user, pass = 'matkhau123') {
  await page.goto('/')
  await page.getByPlaceholder('Nhập tên đăng nhập').fill(user)
  await page.getByPlaceholder('Nhập mật khẩu').fill(pass)
  await page.getByRole('button', { name: 'Đăng nhập' }).click()
}
