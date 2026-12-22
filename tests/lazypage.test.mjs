// utils/lazyPage.js: trang tải được thì dùng đúng trang; tải hỏng thì ra trang báo lỗi, không ném lỗi.
import test from 'node:test'
import assert from 'node:assert/strict'
import { lazyPage, PageLoadError } from '../utils/lazyPage.js'

globalThis.window = { React: { lazy: (load) => ({ load }) } }

test('tải được thì trả đúng trang', async () => {
  const Trang = () => null
  const page = lazyPage(async () => ({ default: Trang }))
  assert.equal((await page.load()).default, Trang)
})

test('tải hỏng thì trả trang báo lỗi; tải trước hỏng thì bỏ qua', async (t) => {
  t.mock.method(console, 'error', () => {})
  const page = lazyPage(async () => { throw new Error('mất mạng') })
  assert.equal((await page.load()).default, PageLoadError)
  await assert.doesNotReject(page.preload())
})
