// Tải trang đầu không bị Chart.js, Bootstrap JS chặn; logo tải trước; biểu đồ Thống kê vẫn vẽ ([D3] mục 9, việc 4 tuần 11)
/* global window, document */  // các hàm truyền vào page.evaluate chạy trong trình duyệt
import { test, expect } from '@playwright/test'

const isChart = (u) => /chart\.js@4\.4\.4\/dist\/chart\.umd\.min\.js/.test(u)
const isLogo = (u) => new URL(u).pathname.endsWith('/logo.png')

function ghiYeuCau(page) {
  const urls = []
  page.on('request', (r) => urls.push(r.url()))
  return urls
}

// Số lần tải logo làm ảnh trên trang (preload và <img>, loại 'image'). Không tính favicon (<link rel="icon">, loại
// 'other'): trình duyệt tải favicon riêng, có từ trước khi sửa (bản master cũng tải logo.png 2 lần: ảnh + favicon).
function demTaiLogo(page) {
  const n = { v: 0 }
  page.on('response', (r) => { if (isLogo(r.url()) && r.status() === 200 && r.request().resourceType() === 'image') n.v++ })
  return n
}

test('trang đăng nhập: không tải Chart.js, logo tải trước và chỉ tải một lần, Bootstrap JS defer', async ({ page }) => {
  const urls = ghiYeuCau(page)
  const taiLogo = demTaiLogo(page)
  await page.goto('/')
  await expect(page.getByAltText('Logo StudyTask')).toBeVisible()
  await page.waitForLoadState('networkidle')

  expect(urls.filter(isChart)).toHaveLength(0)
  expect(await page.evaluate(() => typeof window.Chart)).toBe('undefined')

  const preload = page.locator('link[rel=preload][as=image]')
  await expect(preload).toHaveCount(1)
  // thẻ preload và <img> trỏ cùng một tệp, nên trình duyệt chỉ tải nội dung logo một lần
  const [preloadHref, imgSrc] = await page.evaluate(() => [
    document.querySelector('link[rel=preload][as=image]').href, document.querySelector('img.app-logo').src])
  expect(preloadHref).toBe(imgSrc)
  expect(taiLogo.v).toBe(1)
  expect(await page.evaluate(() => document.querySelector('img.app-logo').naturalWidth)).toBeGreaterThan(0)

  const bs = page.locator('script[src*="bootstrap.bundle.min.js"]')
  await expect(bs).toHaveCount(1)
  expect(await bs.evaluate((s) => s.defer)).toBe(true)
  await page.waitForFunction(() => !!window.bootstrap)     // Bootstrap JS vẫn được nạp, chỉ chạy sau
})

test('trang Thống kê: tải Chart.js đúng một lần và vẽ biểu đồ, kể cả khi mở lại', async ({ page }) => {
  const urls = ghiYeuCau(page)
  await page.goto('/')
  await page.getByPlaceholder('Nhập tên đăng nhập').fill('sv01')
  await page.getByPlaceholder('Nhập mật khẩu').fill('matkhau123')
  await page.getByRole('button', { name: 'Đăng nhập' }).click()
  await expect(page.getByText('Môn học').first()).toBeVisible()
  expect(urls.filter(isChart)).toHaveLength(0)              // trang chính chưa cần biểu đồ

  const moThongKe = async () => {
    await page.getByRole('button', { name: /Thống kê$/ }).first().click()
    await expect(page.getByRole('heading', { name: 'Thống kê học tập' })).toBeVisible()
  }
  const daVe = () => page.waitForFunction(() => {
    const cs = [...document.querySelectorAll('canvas')]
    return !!window.Chart && cs.length > 0 && cs.every((c) => !!window.Chart.getChart(c))
  })

  await moThongKe()
  await daVe()
  expect(urls.filter(isChart)).toHaveLength(1)

  await page.getByRole('button', { name: /Môn học$/ }).first().click()   // rời trang rồi mở lại
  await moThongKe()
  await daVe()
  expect(urls.filter(isChart)).toHaveLength(1)
})
