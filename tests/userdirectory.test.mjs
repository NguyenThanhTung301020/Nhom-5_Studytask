// Danh sách tài khoản (utils/userDirectory.js): lỗi 01/12/2026, trang Hồ sơ SV-GV hiện 0/0 và Bảng điểm thiếu sinh viên
// do trình duyệt dùng danh sách lưu tạm. Chạy: node --test tests/userdirectory.test.mjs
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createUserList, dropOldUserCache, OLD_CACHE_KEYS } from '../utils/userDirectory.js'

const USERS = [{ uid: 'a', role: 'admin' }, { uid: 'b', role: 'student' }]

// fetchUsers trả lần lượt các kết quả đã định; Error thì ném ra
function setup(results, extra = {}) {
  const changes = [], waits = []
  let calls = 0, shown = []
  const list = createUserList({
    fetchUsers: async () => { const r = results[Math.min(calls++, results.length - 1)]; if (r instanceof Error) throw r; return r },
    onChange: (c) => { changes.push(c.status); if (c.users) shown = c.users },
    wait: async (ms) => { waits.push(ms) },
    ...extra,
  })
  return { list, changes, waits, calls: () => calls, shown: () => shown }
}
const quiet = async (fn) => { const w = console.warn; console.warn = () => {}; try { await fn() } finally { console.warn = w } }

test('tải được thì hiển thị đủ', async () => {
  const t = setup([USERS])
  await t.list.load()
  assert.deepEqual(t.changes, ['loading', 'ready'])
  assert.deepEqual(t.shown(), USERS)
  assert.equal(t.calls(), 1)
})

test('mỗi lần tải đều hỏi máy chủ, không dùng lại kết quả cũ', async () => {
  const t = setup([USERS, [...USERS, { uid: 'c', role: 'student' }]])
  await t.list.load()
  await t.list.load()
  assert.equal(t.calls(), 2)
  assert.equal(t.shown().length, 3)
})

test('lỗi mạng thoáng qua: thử lại rồi hiển thị đủ', async () => {
  const t = setup([new Error('Failed to fetch'), USERS])
  await t.list.load()
  assert.deepEqual(t.changes, ['loading', 'ready'])
  assert.deepEqual(t.waits, [1000])
  assert.deepEqual(t.shown(), USERS)
})

test('danh sách rỗng không được coi là dữ liệu', async () => {
  const t = setup([[], USERS])
  await t.list.load()
  assert.deepEqual(t.shown(), USERS)
  assert.equal(t.calls(), 2)
})

test('thử hết lượt vẫn lỗi: báo lỗi, giữ danh sách đang có; tải lại thì hết lỗi', async () => {
  const t = setup([USERS, new Error('502'), [], new Error('502'), USERS])
  await t.list.load()
  await quiet(() => t.list.load())
  assert.equal(t.changes.at(-1), 'error')
  assert.deepEqual(t.shown(), USERS)
  assert.deepEqual(t.waits, [1000, 3000])
  await t.list.load()
  assert.equal(t.changes.at(-1), 'ready')
})

test('kết quả về sau khi đăng xuất bị bỏ qua', async () => {
  let release
  const t = setup([], { fetchUsers: () => new Promise(r => { release = r }) })
  const pending = t.list.load()
  t.list.reset()
  release([])                       // phiên đã hết: máy chủ trả rỗng
  await pending
  assert.deepEqual(t.changes, ['loading', 'idle'])
  assert.deepEqual(t.shown(), [])
})

test('đăng nhập tài khoản khác khi lượt trước chưa xong: chỉ nhận lượt mới', async () => {
  const releases = []
  const t = setup([], { fetchUsers: () => new Promise(r => releases.push(r)) })
  const first = t.list.load()
  const second = t.list.load()
  releases[1](USERS)
  releases[0]([{ uid: 'cu' }])
  await Promise.all([first, second])
  assert.deepEqual(t.shown(), USERS)
  assert.deepEqual(t.changes, ['loading', 'loading', 'ready'])
})

test('đăng xuất giữa lúc chờ thử lại thì không gọi máy chủ nữa', async () => {
  let t
  t = setup([new Error('mất mạng'), USERS], { wait: async () => t.list.reset() })
  await t.list.load()
  assert.equal(t.calls(), 1)
  assert.equal(t.changes.at(-1), 'idle')
})

test('xóa bộ nhớ tạm cũ trong trình duyệt; bộ nhớ bị chặn cũng không lỗi', () => {
  const removed = []
  dropOldUserCache({ removeItem: (k) => removed.push(k) })
  assert.deepEqual(removed, OLD_CACHE_KEYS)
  dropOldUserCache({ removeItem: () => { throw new Error('SecurityError') } })
})

test('giao diện không còn đọc hay ghi danh sách tài khoản vào trình duyệt', () => {
  for (const f of ['../app.js', '../components/ClassImportModal.js']) {
    assert.doesNotMatch(readFileSync(new URL(f, import.meta.url), 'utf8'), /st_allUsers_cache/, f)
  }
})
