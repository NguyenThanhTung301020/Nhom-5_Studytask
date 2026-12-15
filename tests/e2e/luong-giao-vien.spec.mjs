// Luồng giáo viên (việc 3 tuần 11, [D3] mục 13): giáo viên giao bài tập, nhập điểm cả lớp, sinh viên xem được điểm.
// Dùng môn 2 "Lý E2E" và sinh viên sv02 riêng (api_e2e.py), không đụng dữ liệu của các ca sinh viên ở môn 1.
import { test, expect } from '@playwright/test'

async function dangNhap(page, user, pass) {
  await page.goto('/')
  await page.getByPlaceholder('Nhập tên đăng nhập').fill(user)
  await page.getByPlaceholder('Nhập mật khẩu').fill(pass)
  await page.getByRole('button', { name: 'Đăng nhập' }).click()
}

test('giáo viên giao bài tập, nhập điểm; sinh viên xem được điểm', async ({ browser }) => {
  // ── Giáo viên giao bài tập mới cho môn Lý E2E ──
  const gv = await (await browser.newContext()).newPage()
  await dangNhap(gv, 'gv01', 'matkhau123')
  await gv.getByRole('button', { name: /Môn học$/ }).first().click()
  const theMon = gv.locator('.subject-card').filter({ hasText: 'Lý E2E' })
  await theMon.getByRole('button', { name: /Bài tập$/ }).click()
  await theMon.getByRole('button', { name: /Giao bài tập mới/ }).click()
  await gv.getByPlaceholder('VD: Bài tập Chương 3').fill('Bài tập GV E2E')
  await gv.locator('.modal input[type=date]').fill('2099-06-30')
  await gv.locator('.modal-footer').getByRole('button', { name: 'Giao bài' }).click()
  await expect(theMon.getByText('Bài tập GV E2E')).toBeVisible()

  // ── Giáo viên nhập điểm theo lớp: đủ mọi cột (8) rồi lưu ──
  await gv.getByRole('button', { name: /Quản lý lớp học$/ }).click()
  await gv.getByRole('button', { name: /Bảng điểm & Chấm điểm/ }).click()
  await gv.getByLabel('Học phần').selectOption({ label: 'Lý E2E' })
  const o = gv.getByLabel(/^SV02 E2E – /)
  await expect(o.first()).toBeVisible()
  for (const cell of await o.all()) { await cell.fill('8'); await cell.press('Tab') }
  await gv.getByRole('button', { name: /Lưu điểm/ }).click()
  await expect(gv.getByRole('button', { name: /Lưu điểm/ })).toHaveCount(0)   // đã lưu: nút ẩn đi

  // ── Sinh viên sv02 mở Bảng điểm thấy điểm tổng kết của môn ──
  const sv = await (await browser.newContext()).newPage()
  await dangNhap(sv, 'sv02', 'matkhau123')
  await sv.getByRole('button', { name: /Bảng điểm$/ }).first().click()
  await expect(sv.getByText('Lý E2E', { exact: true })).toBeVisible()
  await expect(sv.getByRole('row', { name: /Lý E2E/ }).getByRole('cell').last()).toContainText(/8[,.]0/)   // ô Tổng kết 8,0 (các cột thành phần cũng là 8,0)
})