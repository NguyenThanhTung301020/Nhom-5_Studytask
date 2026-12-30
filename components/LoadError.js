// components/LoadError.js – Màn hình thay cho trang khi chưa đọc được dữ liệu của tài khoản (biên bản 45).
// Không cho vào trang với dữ liệu trống: sửa trên đó rồi lưu sẽ ghi đè bản thật trên máy chủ.
const { createElement: h } = window.React

export default function LoadError({ message, busy, onRetry, onLogout }) {
  return h('div', { className: 'login-page' },
    h('div', { className: 'login-card card shadow-lg' },
      h('div', { className: 'card-body p-4 text-center' },
        h('i', { className: 'bi bi-cloud-slash fs-1 text-danger' }),
        h('div', { role: 'alert', className: 'my-3' },
          h('h5', { className: 'fw-bold' }, 'Chưa tải được dữ liệu'),
          h('p', { className: 'mb-1' }, 'Dữ liệu trên máy chủ vẫn được giữ nguyên. Hãy kiểm tra kết nối rồi thử lại.'),
          message && h('p', { className: 'small text-muted mb-0' }, message)),
        h('div', { className: 'd-flex justify-content-center gap-2' },
          h('button', { type: 'button', className: 'btn btn-primary', disabled: busy, onClick: onRetry },
            busy && h('span', { className: 'spinner-border spinner-border-sm me-2' }), busy ? 'Đang tải…' : 'Thử lại'),
          h('button', { type: 'button', className: 'btn btn-outline-secondary', onClick: onLogout }, 'Đăng xuất')))))
}
