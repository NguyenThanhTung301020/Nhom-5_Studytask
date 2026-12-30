/* global document -- page.evaluate chạy trong trang */
// Mỗi vai trò mở mọi mục menu; trên từng trang bấm mọi loại nút KHÔNG làm đổi dữ liệu (thẻ, bộ lọc, sắp xếp, mở hộp thoại) và thử các ô chọn.
// Bắt: trang trắng, lỗi JavaScript, menu hiện sai mục theo vai trò. KHÔNG kiểm tra số liệu trên trang đúng hay sai
// (việc đó ở luong-*.spec.mjs và tests/). Chỉ chạy trình duyệt máy tính; không thay cho thử tay trên điện thoại.
import { test, expect, dangNhap } from './do-phu.mjs'
import { NAV_ITEMS } from '../../utils/constants.js'

const TAI_KHOAN = [
  ['ad01', 'adminpass1', 'admin'], ['gv02', 'matkhau123', 'teacher'], ['sv03', 'matkhau123', 'student'],
  ['dt01', 'matkhau123', 'training'], ['tc01', 'matkhau123', 'finance'],
]
// Các ca dùng chung một API tạm nên không bấm nút ghi dữ liệu; làm bài thi, đồng hồ, đăng xuất cũng bỏ qua
const BO_QUA = /Xóa|Lưu(?! trữ)|Gửi|Nộp|Duyệt|Đóng đề|Mở đề|Nhân bản|Hoàn thành|mẫu \(|Nhắc nợ|Đăng xuất|Làm bài|Bắt đầu|Khôi phục|Xác nhận|Tạo PDF|Tôi đã có|Đặt lại|Tải lên|Bật thông báo/i
const MOI_NHOM = 6                      // số trang mỗi ca, để các ca chạy song song
test.describe.configure({ mode: 'parallel' })

async function xong(page) {             // trang đã nạp: hết vòng quay chờ, có nội dung
  await expect(page.locator('.app-main .spinner-border')).toHaveCount(0, { timeout: 10_000 })
  await expect.poll(async () => (await page.locator('.app-main').innerText()).trim().length).toBeGreaterThan(10)
}
async function dongHopThoai(page) {
  for (let i = 0; i < 3 && await page.locator('.modal:visible').count(); i++) {
    await page.locator('.modal:visible').last().locator('.btn-close, button:has-text("Hủy"), button:has-text("Đóng")').first().click({ timeout: 1500 }).catch(() => {})
  }
}
// Đánh dấu một nút cho mỗi loại (bỏ chữ số, để 31 ngày trên lịch hay từng dòng của bảng chỉ tính một loại); trả về nhãn các nút chưa bấm
const timNut = (page, vung, daBam) => page.evaluate(([vung, daBam, boQua]) => {
  const re = new RegExp(boQua, 'i'), da = new Set(daBam), moi = []
  document.querySelectorAll('[data-e2e]').forEach(e => e.removeAttribute('data-e2e'))
  const goc = [...document.querySelectorAll(vung)].filter(e => e.offsetParent !== null || e.classList.contains('modal')).pop()
  for (const e of goc?.querySelectorAll('button, [role=button], [style*="cursor: pointer"]') || []) {
    if (e.disabled || !e.getClientRects().length || e.classList.contains('btn-close')) continue
    const chu = `${e.innerText.trim() || e.title || e.getAttribute('aria-label') || e.className}`.replace(/\s+/g, ' ')
    const loai = chu.replace(/\d+/g, '0').slice(0, 40)
    if (re.test(chu) || re.test(e.title) || da.has(loai) || moi.includes(loai)) continue
    e.setAttribute('data-e2e', moi.length); moi.push(loai)
  }
  return moi
}, [vung, [...daBam], BO_QUA.source])
async function thuOChon(page, vung) {   // mỗi ô chọn: đổi sang lựa chọn thứ hai rồi trả về như cũ
  const o = page.locator(vung).last().locator('select:visible:enabled')
  for (let i = 0, n = Math.min(await o.count(), 6); i < n; i++) {
    const cu = await o.nth(i).inputValue({ timeout: 500 }).catch(() => null)
    if (cu === null || await o.nth(i).locator('option').count() < 2) continue
    await o.nth(i).selectOption({ index: 1 }, { timeout: 500 }).catch(() => {})
    await o.nth(i).selectOption(cu, { timeout: 500 }).catch(() => {})
  }
}

for (const [user, pass, role] of TAI_KHOAN) {
  const can = NAV_ITEMS.filter(i => i.roles.includes(role) && !(role === 'student' && i.key === 'theses'))      // sinh viên không có khóa luận: mục này ẩn
  for (let dau = 0; dau < can.length; dau += MOI_NHOM) {
    test(`${role}: mở mọi trang (${dau + 1}–${Math.min(dau + MOI_NHOM, can.length)}/${can.length}), không lỗi`, async ({ page }) => {
      test.setTimeout(120_000)
      const loi = []
      let dang = 'đăng nhập'
      page.on('pageerror', e => loi.push(`${dang}: ${e.message}`))
      page.on('dialog', d => d.dismiss())
      page.context().on('page', p => p.close().catch(() => {}))          // liên kết mở thẻ mới
      await dangNhap(page, user, pass)
      const menu = page.locator('.sidebar-link')
      await expect(menu).toHaveCount(can.length)

      for (let i = dau; i < Math.min(dau + MOI_NHOM, can.length); i++) {
        const muc = menu.nth(i), daBam = new Set()
        const ten = (await muc.innerText()).trim()
        const ve = async () => {
          await dongHopThoai(page)
          if (!/\bactive\b/.test(await muc.getAttribute('class'))) { await muc.click(); await xong(page) }
        }
        dang = ten
        await ve(); await xong(page)
        await expect(muc).toHaveClass(/active/)
        await thuOChon(page, '.app-main')
        for (let luot = 0; luot < 30; luot++) {
          await ve()
          const nut = await timNut(page, '.app-main', daBam)
          if (!nut.length) break
          daBam.add(nut[0]); dang = `${ten} › ${nut[0]}`
          await page.locator('[data-e2e="0"]').click({ timeout: 1000 }).catch(() => {})
          await page.waitForTimeout(60)
          if (await page.locator('.modal:visible').count()) {             // trong hộp thoại: bấm thêm vài nút, thử ô chọn
            await thuOChon(page, '.modal')
            for (let k = 0; k < 6 && await page.locator('.modal:visible').count(); k++) {
              const trong = await timNut(page, '.modal', new Set([...daBam].map(s => s.replace(/^hộp: /, ''))))
              if (!trong.length) break
              daBam.add('hộp: ' + trong[0]); dang = `${ten} › ${nut[0]} › ${trong[0]}`
              await page.locator('[data-e2e="0"]').click({ timeout: 800 }).catch(() => {})
            }
          }
        }
        await ve()
      }
      expect(loi, 'lỗi JavaScript khi mở trang').toEqual([])
    })
  }
}
