// utils/lazyPage.js – Trang tải khi cần (giảm LCP, [D3] mục 9): trang đăng nhập không phải tải mã của mọi trang.

// Tệp trang tải hỏng (mất mạng, hoặc máy chủ vừa triển khai bản mới nên tệp cũ không còn): trả về trang báo lỗi
// thay vì để cả ứng dụng trắng. Tải lại trang thì lấy index.html mới.
export function PageLoadError() {
  const { createElement: h } = window.React
  return h('div', { className: 'alert alert-warning m-3', role: 'alert' },
    'Không tải được trang này. Kiểm tra kết nối mạng rồi tải lại. ',
    h('button', { type: 'button', className: 'btn btn-sm btn-outline-dark ms-2', onClick: () => window.location.reload() }, 'Tải lại'))
}

export function lazyPage(importer) {
  const Page = window.React.lazy(() => importer().catch((e) => {
    console.error(e)
    return { default: PageLoadError }
  }))
  Page.preload = () => importer().catch(() => {})
  return Page
}
