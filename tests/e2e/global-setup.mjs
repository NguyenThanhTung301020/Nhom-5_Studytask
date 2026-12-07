// Chờ api_e2e.py tạo xong dữ liệu mẫu (sinh viên đăng nhập được, thấy đề đang mở) rồi mới chạy test
export default async function globalSetup() {
  const B = 'http://127.0.0.1:8787'
  for (let i = 0; i < 150; i++) {
    try {
      const r = await fetch(`${B}/api/auth/login`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'sv01', password: 'matkhau123' }) })
      if (r.ok) {
        const ck = (r.headers.get('set-cookie') || '').split(';')[0]
        const d = await (await fetch(`${B}/api/doc/sharedData/global`, { headers: { Cookie: ck } })).json()
        if ((d.data?.quizzes || []).length) return
      }
    } catch { /* API chưa lên */ }
    await new Promise(res => setTimeout(res, 200))
  }
  throw new Error('API E2E không có dữ liệu mẫu sau 30 giây')
}