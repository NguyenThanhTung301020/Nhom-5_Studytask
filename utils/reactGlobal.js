// utils/reactGlobal.js – React lấy từ npm (Vite đóng gói bản production), thay cho thẻ <script> UMD trên CDN.
// Các tệp còn viết bằng createElement đọc React từ `window` ngay khi được nạp, nên main.jsx phải
// import tệp này TRƯỚC app.js. Khi mọi tệp đã chuyển sang `import ... from 'react'` thì bỏ tệp này.
import React from 'react'
import ReactDOM from 'react-dom'
import { createRoot } from 'react-dom/client'

window.React = React
window.ReactDOM = { ...ReactDOM, createRoot }
