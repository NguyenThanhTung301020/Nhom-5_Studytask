// tests/loadchart.test.mjs – utils/loadChart.js nạp Chart.js một lần, khi cần ([D3] mục 9, việc 4 tuần 11)
// Chạy: npm run test:logic. Dùng window, document giả, không cần trình duyệt.
import { test, beforeEach } from 'node:test'
import assert from 'node:assert/strict'
import { loadChart, CHART_SRC, _resetLoadChart } from '../utils/loadChart.js'

function fakeDom() {
  const scripts = []
  const win = {}
  const doc = {
    createElement: (tag) => {
      const el = { tag, removed: false, remove() { this.removed = true } }
      return el
    },
    head: { appendChild: (el) => { scripts.push(el); return el } },
  }
  return { win, doc, scripts }
}

beforeEach(() => _resetLoadChart())

test('đã có window.Chart: trả ngay, không thêm thẻ script', async () => {
  const { win, doc, scripts } = fakeDom()
  win.Chart = function Chart() {}
  assert.equal(await loadChart(win, doc), win.Chart)
  assert.equal(scripts.length, 0)
})

test('gọi nhiều lần cùng lúc chỉ thêm một thẻ script, đúng tệp CDN, async', async () => {
  const { win, doc, scripts } = fakeDom()
  const p1 = loadChart(win, doc), p2 = loadChart(win, doc)
  assert.equal(p1, p2)
  assert.equal(scripts.length, 1)
  assert.equal(scripts[0].tag, 'script')
  assert.equal(scripts[0].src, CHART_SRC)
  assert.match(CHART_SRC, /chart\.js@4\.4\.4\/dist\/chart\.umd\.min\.js$/)   // cùng phiên bản với thẻ cũ trong index.html
  assert.equal(scripts[0].async, true)
  win.Chart = function Chart() {}
  scripts[0].onload()
  assert.equal(await p1, win.Chart)
  assert.equal(await loadChart(win, doc), win.Chart)
  assert.equal(scripts.length, 1)                                          // lần sau không tải lại
})

test('tải hỏng: báo lỗi, gỡ thẻ, lần gọi sau thử tải lại', async () => {
  const { win, doc, scripts } = fakeDom()
  const p = loadChart(win, doc)
  scripts[0].onerror()
  await assert.rejects(p, /Không tải được Chart\.js/)
  assert.equal(scripts[0].removed, true)
  const p2 = loadChart(win, doc)
  assert.equal(scripts.length, 2)
  win.Chart = function Chart() {}
  scripts[1].onload()
  assert.equal(await p2, win.Chart)
})

test('tệp tải xong nhưng không có window.Chart: báo lỗi, lần sau thử lại', async () => {
  const { win, doc, scripts } = fakeDom()
  const p = loadChart(win, doc)
  scripts[0].onload()
  await assert.rejects(p, /không có window\.Chart/)
  loadChart(win, doc)
  assert.equal(scripts.length, 2)
})
