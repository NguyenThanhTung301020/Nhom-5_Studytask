// utils/loadChart.js – Nạp Chart.js khi cần vẽ biểu đồ ([D3] mục 9, việc 4 tuần 11)
//
// Trước đây index.html nạp Chart.js bằng thẻ <script> đồng bộ, nên mọi trang (cả trang đăng nhập) phải chờ tải
// và chạy khoảng 200 KB trước khi hiện. Nay chỉ trang Thống kê gọi loadChart(); cùng tệp, cùng phiên bản trên CDN.
// Gọi nhiều lần chỉ tải một lần (dùng chung một Promise). Tải hỏng thì lần gọi sau thử lại.

export const CHART_SRC = 'https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js'

let pending = null

export function loadChart(win = window, doc = document) {
  if (win.Chart) return Promise.resolve(win.Chart)
  if (!pending) {
    pending = new Promise((resolve, reject) => {
      const s = doc.createElement('script')
      s.src = CHART_SRC
      s.async = true
      s.onload = () => {
        if (win.Chart) resolve(win.Chart)
        else { pending = null; reject(new Error('Chart.js đã tải nhưng không có window.Chart')) }
      }
      s.onerror = () => { s.remove(); pending = null; reject(new Error('Không tải được Chart.js')) }
      doc.head.appendChild(s)
    })
  }
  return pending
}

// Chỉ dùng cho kiểm thử: quên Promise đang dùng chung
export function _resetLoadChart() { pending = null }
