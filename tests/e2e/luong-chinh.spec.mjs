// Luồng chính trên bản dựng thật + API tạm: đăng nhập, nộp bài, làm trắc nghiệm
import { test, expect } from '@playwright/test'

async function dangNhap(page, user, pass) {
  await page.goto('/')
  await page.getByPlaceholder('Nhập tên đăng nhập').fill(user)
  await page.getByPlaceholder('Nhập mật khẩu').fill(pass)
  await page.getByRole('button', { name: 'Đăng nhập' }).click()
}

test('đăng nhập sai mật khẩu bị từ chối, đúng mật khẩu vào được trang chính', async ({ page }) => {
  await dangNhap(page, 'sv01', 'saimatkhau')
  await expect(page.getByPlaceholder('Nhập mật khẩu')).toBeVisible()   // vẫn ở trang đăng nhập
  await dangNhap(page, 'sv01', 'matkhau123')
  await expect(page.getByText('Môn học').first()).toBeVisible()        // thanh bên đã hiện
})

test('sinh viên nộp bài PDF', async ({ page }) => {
  await dangNhap(page, 'sv01', 'matkhau123')
  await page.getByRole('button', { name: /Môn học$/ }).first().click()
  await page.getByRole('button', { name: /Bài tập$/ }).click()        // mở danh sách bài tập của môn
  await page.getByTitle('Xem chi tiết / Nộp bài').first().click()                 // mở hộp chi tiết bài tập
  await page.locator('.modal input[type=file]').setInputFiles({
    name: 'bai-e2e.pdf', mimeType: 'application/pdf', buffer: Buffer.from('%PDF-1.4 e2e') })
  const nutNop = page.locator('.modal-footer').getByRole('button', { name: /Nộp bài$/ })
  await expect(nutNop).toBeEnabled()                                              // nút chỉ bật khi tải tệp lên xong
  await nutNop.click()
  await expect(page.getByText('Đã nộp bài')).toBeVisible()                        // danh sách ghi đã nộp
})

test('sinh viên làm trắc nghiệm, máy chủ chấm điểm', async ({ page }) => {
  await dangNhap(page, 'sv01', 'matkhau123')
  await page.getByRole('button', { name: /Trắc nghiệm$/ }).first().click()
  await page.getByRole('button', { name: 'Làm bài' }).first().click()
  await page.getByText('B', { exact: true }).click()                   // đáp án đúng của Câu 1
  await page.getByRole('button', { name: 'Nộp bài' }).click()
  await expect(page.getByText('Đúng 1/1 câu')).toBeVisible()          // máy chủ chấm đúng 1/1 câu, 10/10 điểm
})