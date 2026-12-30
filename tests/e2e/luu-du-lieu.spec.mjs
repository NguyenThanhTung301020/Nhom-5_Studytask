// Không ghi đè dữ liệu khi vừa tải trang (biên bản 45): đọc lỗi thì không ghi gì; đọc xong không ghi ngược danh sách vừa đọc.
// Tài khoản tạo riêng cho tệp này. Lệnh ghi dữ liệu chung bị chặn ở trình duyệt, không tới API tạm mà các tệp khác đang dùng.
import { test, expect } from '@playwright/test'

test.describe.configure({ mode: 'parallel' })      // mỗi ca dùng tài khoản riêng, lệnh ghi dữ liệu chung bị chặn

const MK = 'matkhau123'
const DUOI = Date.now().toString(36)
const URL_CHUNG = '/api/doc/sharedData/global'
const DU_LIEU = {
  profile: { name: 'SV giữ dữ liệu', email: 'giu@example.com', phone: '0900000001', studentId: 'KF01' },
  library: [{ id: 1, title: 'Sách đã lưu' }], contacts: [{ id: 1, name: 'Liên hệ đã lưu' }],
  submissions: [{ quizId: 99, score: 8 }], homeworkSubs: { 5: { status: 'completed' } },
}

async function goi(ctx, method, path, data) {
  const r = await ctx.fetch(path, { method, data })
  expect(r.ok(), `${method} ${path} -> ${r.status()}`).toBe(true)
  return r.json()
}

// Tạo tài khoản bằng ad01, trả { ten, uid }. Giáo viên không nhận môn: máy chủ giới hạn số giáo viên mỗi môn (409 teacher-limit)
async function taoTaiKhoan(playwright, baseURL, role, them = {}) {
  const ad = await playwright.request.newContext({ baseURL })
  await goi(ad, 'POST', '/api/auth/login', { username: 'ad01', password: 'adminpass1' })
  const ten = `kf-${role}-${DUOI}-${Math.random().toString(36).slice(2, 7)}`
  const { uid } = await goi(ad, 'POST', '/api/admin/users', { username: ten, password: MK, profile: { name: 'KF ' + role, role, subjectIds: role === 'student' ? [1] : [] } })
  if (them.user) await goi(ad, 'PUT', `/api/doc/user/${uid}`, { data: them.user, merge: true })
  if (them.userData) await goi(ad, 'PUT', `/api/doc/userData/${uid}`, { data: them.userData, merge: true })
  await ad.dispose()
  return { ten, uid }
}

async function dangNhap(page, user, pass = MK) {
  await page.goto('/')
  await page.getByPlaceholder('Nhập tên đăng nhập').fill(user)
  await page.getByPlaceholder('Nhập mật khẩu').fill(pass)
  await page.getByRole('button', { name: 'Đăng nhập' }).click()
  await expect(page.locator('.app-main')).toBeVisible()
}

// Ghi lại mọi PUT vào sharedData/global và userData; PUT dữ liệu chung được trả lời giả
async function theoDoiGhi(page) {
  const chung = [], rieng = []
  await page.route('**' + URL_CHUNG, async route => {
    if (route.request().method() !== 'PUT') return route.fallback()
    chung.push(route.request().postDataJSON().data)
    await route.fulfill({ json: { ok: true } })
  })
  page.on('request', r => { if (r.method() === 'PUT' && r.url().includes('/api/doc/userData/')) rieng.push(r.postDataJSON().data) })
  return { chung, rieng }
}
const doiGhi = (page) => page.waitForTimeout(1200)      // đủ để các useEffect tự lưu gửi lệnh ghi nếu có
const docRieng = (page, uid) => page.evaluate(async u => (await (await fetch(`/api/doc/userData/${u}`)).json()).data, uid)

const DOC_LOI = [
  ['dữ liệu cá nhân', uid => `**/api/doc/userData/${uid}`],
  ['dữ liệu chung',   () => '**' + URL_CHUNG],
  ['tài khoản',       uid => `**/api/doc/user/${uid}`],
  ['phiên đăng nhập', () => '**/api/auth/me'],
]
for (const [ten, duongDan] of DOC_LOI) {
  test(`một lần đọc ${ten} lỗi 502: không ghi gì, báo lỗi, thử lại thì đủ dữ liệu`, async ({ page, playwright, baseURL }) => {
    const sv = await taoTaiKhoan(playwright, baseURL, 'student', { userData: DU_LIEU })
    await dangNhap(page, sv.ten)
    await doiGhi(page)
    const truoc = await docRieng(page, sv.uid)
    expect(truoc.library).toEqual(DU_LIEU.library)

    await page.evaluate(() => localStorage.removeItem('st_owner'))   // như máy khác: không có bản lưu trong trình duyệt che mất lỗi
    const ghi = await theoDoiGhi(page)
    let conLoi = 1
    await page.route(duongDan(sv.uid), route => route.request().method() === 'GET' && conLoi-- > 0
      ? route.fulfill({ status: 502, body: 'Bad Gateway' }) : route.fallback())
    await page.reload()
    await doiGhi(page)
    expect(ghi).toEqual({ chung: [], rieng: [] })
    await expect(page.getByRole('alert')).toContainText('Chưa tải được dữ liệu')

    await page.getByRole('button', { name: 'Thử lại' }).click()
    await expect(page.locator('.app-main')).toBeVisible()
    await doiGhi(page)
    const sau = await docRieng(page, sv.uid)
    for (const k of ['profile', 'library', 'contacts', 'homeworkSubs']) expect(sau[k], k).toEqual(truoc[k])
  })
}

test('admin gặp lỗi đọc dữ liệu chung: không ghi danh sách rỗng lên máy chủ, đăng xuất được', async ({ page }) => {
  await dangNhap(page, 'ad01', 'adminpass1')
  await doiGhi(page)
  const ghi = await theoDoiGhi(page)
  await page.route('**' + URL_CHUNG, route => route.request().method() === 'GET' ? route.fulfill({ status: 502, body: '' }) : route.fallback())
  await page.reload()
  await doiGhi(page)
  expect(ghi.chung).toEqual([])
  await expect(page.getByRole('alert')).toContainText('Chưa tải được dữ liệu')
  await page.getByRole('button', { name: 'Thử lại' }).click()          // vẫn lỗi: vẫn ở màn hình báo lỗi, vẫn không ghi
  await doiGhi(page)
  await expect(page.getByRole('button', { name: 'Thử lại' })).toBeEnabled()
  expect(ghi.chung).toEqual([])
  await page.getByRole('button', { name: 'Đăng xuất' }).click()
  await expect(page.getByPlaceholder('Nhập tên đăng nhập')).toBeVisible()
})

test('tài khoản chưa có dữ liệu cá nhân (không phải lỗi đọc) vẫn vào được và được tạo dữ liệu ban đầu', async ({ page, playwright, baseURL }) => {
  const sv = await taoTaiKhoan(playwright, baseURL, 'student')
  await dangNhap(page, sv.ten)
  await expect(page.getByText('Chưa tải được dữ liệu')).toHaveCount(0)
  await expect.poll(async () => Object.keys(await docRieng(page, sv.uid) || {}).sort())
    .toEqual(expect.arrayContaining(['contacts', 'homeworkSubs', 'library', 'profile', 'submissions']))
})

test('phiên đăng nhập đã hết hạn thì về trang đăng nhập', async ({ page, context }) => {
  await dangNhap(page, 'sv01')
  await context.clearCookies()
  await page.reload()
  await expect(page.getByPlaceholder('Nhập tên đăng nhập')).toBeVisible()
})

for (const [vaiTro, them] of [['admin'], ['teacher'], ['teacher', { user: { postScopes: ['training'] } }], ['training'], ['finance']]) {
  test(`${vaiTro}${them ? ' được đăng tin' : ''} đăng nhập rồi tải lại trang: không ghi ngược dữ liệu vừa đọc`, async ({ page, playwright, baseURL }) => {
    const nv = await taoTaiKhoan(playwright, baseURL, vaiTro, { ...them, userData: DU_LIEU })
    const ghi = await theoDoiGhi(page)
    await dangNhap(page, nv.ten)
    await doiGhi(page)
    await page.reload()
    await expect(page.locator('.app-main')).toBeVisible()
    await doiGhi(page)
    expect(ghi).toEqual({ chung: [], rieng: [] })
  })
}

test('giáo viên được phân công đăng tin thấy nút ngay sau khi đăng nhập; đăng tin chỉ ghi đúng khóa news, một lần', async ({ page, playwright, baseURL }) => {
  const gv = await taoTaiKhoan(playwright, baseURL, 'teacher', { user: { postScopes: ['training'] } })
  const ghi = await theoDoiGhi(page)
  await dangNhap(page, gv.ten)
  await doiGhi(page)
  await page.getByRole('button', { name: /Tin tức/ }).first().click()
  await page.getByRole('button', { name: 'Đăng tin' }).click()
  const hop = page.locator('.modal')
  await hop.locator('input.form-control').first().fill('Tin KF')
  await hop.locator('textarea').fill('Nội dung KF')
  await hop.getByRole('button', { name: 'Đăng tin' }).click()
  await doiGhi(page)
  expect(ghi.chung).toHaveLength(1)
  expect(Object.keys(ghi.chung[0])).toEqual(['news'])
  expect(ghi.chung[0].news[0]).toMatchObject({ title: 'Tin KF', scope: 'training' })
})
