// utils/userDirectory.js – Danh sách tài khoản dùng chung cho Hồ sơ SV-GV, Quản lý lớp học, Bảng điểm, Học phí…
// Quy tắc (sửa lỗi 01/12/2026, docs/sua-loi/06):
//   - Không lưu danh sách vào trình duyệt: mỗi lần đăng nhập hoặc tải lại trang đều hỏi máy chủ.
//   - Lỗi mạng hoặc danh sách rỗng KHÔNG phải dữ liệu (tài khoản đã đăng nhập luôn thấy ít nhất chính mình):
//     thử lại, vẫn không được thì báo lỗi.
//   - Kết quả về muộn của phiên trước (đã đăng xuất hoặc đã đăng nhập tài khoản khác) bị bỏ qua.

// Khóa của bộ nhớ tạm cũ. Bản trước giữ danh sách 5 phút ở đây; ghi không được (bộ nhớ đầy) hoặc lưu phải danh sách rỗng
// thì các trang hiện thiếu dữ liệu.
export const OLD_CACHE_KEYS = ['st_allUsers_cache', 'st_allUsers_cache_ts']

export function dropOldUserCache(storage) {
  OLD_CACHE_KEYS.forEach(k => { try { storage.removeItem(k) } catch {} })
}

export const RETRY_DELAYS_MS = [1000, 3000]

// onChange nhận { status: 'idle' | 'loading' | 'ready' | 'error', users? }.
// Không có `users` nghĩa là giữ danh sách đang hiển thị.
export function createUserList({ fetchUsers, onChange, delays = RETRY_DELAYS_MS,
                                 wait = (ms) => new Promise(r => setTimeout(r, ms)) }) {
  let session = 0
  return {
    async load() {
      const mine = ++session
      onChange({ status: 'loading' })
      for (let attempt = 0; ; attempt++) {
        let error
        try {
          const users = await fetchUsers()
          if (mine !== session) return
          if (Array.isArray(users) && users.length > 0) return onChange({ status: 'ready', users })
          error = new Error('Máy chủ trả danh sách rỗng')
        } catch (e) { error = e }
        if (mine !== session) return
        if (attempt >= delays.length) {
          console.warn('[Danh sách tài khoản]', error.message)
          return onChange({ status: 'error' })
        }
        await wait(delays[attempt])
        if (mine !== session) return
      }
    },
    // Đăng xuất: xóa danh sách, bỏ mọi lượt tải đang dở
    reset() {
      session++
      onChange({ status: 'idle', users: [] })
    },
  }
}
