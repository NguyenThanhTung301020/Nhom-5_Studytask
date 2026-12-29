// utils/sanitize.js – Kiểm tra link và xuất CSV an toàn (thuần logic, không phụ thuộc trình duyệt)

// Chỉ nhận link http(s): chặn javascript:, data:, ... khi đưa giá trị người dùng nhập vào href
export const isHttpUrl = (value) => /^https?:\/\/\S+$/i.test(String(value ?? '').trim())

// Excel, LibreOffice coi ô bắt đầu bằng = + - @ (kể cả sau khoảng trắng) là công thức.
// Thêm dấu ' để hiển thị như văn bản; số thật như -5 hay +84901234567 thì giữ nguyên.
const NUMBER = /^[+-]?\d+([.,]\d+)?$/
// Excel tự đổi ô toàn chữ số thành số nên bỏ số 0 đầu (số điện thoại 09..., L47). Ô bọc bằng excelText() có dạng
// 0 + chữ số được ghi thành ="0901234567": Excel, LibreOffice hiện đúng chữ. Chỉ nhận chuỗi toàn chữ số nên không mở
// đường cho công thức khác; giá trị còn lại đi qua csvCell như ô thường.
const KEEP_TEXT = Symbol('excelText')
export const excelText = (value) => ({ [KEEP_TEXT]: String(value ?? '').trim() })
export const csvCell = (value) => {
  if (value && typeof value === 'object' && KEEP_TEXT in value) {
    const kept = value[KEEP_TEXT]
    return /^0\d+$/.test(kept) ? `"=""${kept}"""` : csvCell(kept)
  }
  const text = String(value ?? '')
  const safe = /^\s*[=+\-@]/.test(text) && !NUMBER.test(text.trim()) ? `'${text}` : text
  return `"${safe.replace(/"/g, '""')}"`
}

export const toCSV = (rows) => rows.map(r => r.map(csvCell).join(',')).join('\r\n')
