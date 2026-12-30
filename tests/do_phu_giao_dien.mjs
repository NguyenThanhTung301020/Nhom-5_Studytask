// Độ phủ dòng của TOÀN BỘ mã giao diện (app.js, main.jsx, pages/, components/, utils/), kể cả tệp không kiểm thử nào nạp (tính 0%).
// Gộp hai nguồn: kiểm thử logic (Node) và Playwright (Chromium).   npm run test:coverage:ui [-- --fail-under 60]
// Dòng được tính là đã phủ khi có ít nhất một ký tự mã trên dòng đó đã chạy; dòng trống, chú thích theo đoạn mã chứa nó. "Đã chạy qua" không có nghĩa là kết quả đã được kiểm tra đúng.
import { spawnSync, execSync } from 'node:child_process'
import { appendFileSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { SourceMap } from 'node:module'
import { fileURLToPath } from 'node:url'
import { join, relative, sep } from 'node:path'

const ROOT = fileURLToPath(new URL('..', import.meta.url)), OUT = join(ROOT, 'do-phu')
const i = process.argv.indexOf('--fail-under'), SAN = i > 0 ? Number(process.argv[i + 1]) : 0
const run = (cmd, env = {}) => spawnSync(cmd, { cwd: ROOT, shell: true, stdio: 'inherit', env: { ...process.env, ...env } }).status

const V8L = join(OUT, 'v8-logic'), V8E = join(OUT, 'v8-e2e')
for (const d of [V8L, V8E]) { rmSync(d, { recursive: true, force: true }); mkdirSync(d, { recursive: true }) }
const hong = []
if (run('npm run test:logic', { NODE_V8_COVERAGE: V8L })) hong.push('kiểm thử logic')
if (run('npx playwright test', { DO_PHU: '1' })) hong.push('Playwright')

const nguon = {}
for (const f of ['app.js', 'main.jsx', ...['pages', 'components', 'utils'].flatMap(d => readdirSync(join(ROOT, d)).filter(x => /\.jsx?$/.test(x)).map(x => `${d}/${x}`))]) {
  const text = readFileSync(join(ROOT, f), 'utf8')
  nguon[f] = { text, dong: text.replace(/\r?\n$/, '').split('\n').length }
}

function dongDaChay(f, source, functions) {
  const chay = new Uint8Array(source.length)
  for (const fn of functions) for (const r of fn.ranges) chay.fill(r.count ? 1 : 0, r.startOffset, r.endOffset)      // khoảng trong ghi đè khoảng ngoài
  const phu = new Set(), hut = new Set(), { dong } = nguon[f]
  const cho = (d, co) => (co ? phu : hut).add(d)
  // Vite biên dịch lại cả .js lẫn .jsx nên số dòng khác mã gốc: phải đổi về dòng gốc bằng source map (thẻ cuối tệp).
  const m = [...source.matchAll(/sourceMappingURL=data:application\/json;[^,]*base64,([\w+/=]+)/g)].at(-1)
  const map = m && new SourceMap(JSON.parse(Buffer.from(m[1], 'base64').toString()))
  if (!map && source.replace(/\r/g, '') !== nguon[f].text.replace(/\r/g, '')) throw new Error(`${f}: mã đã chạy khác mã nguồn mà không có source map, số đo sẽ sai dòng`)
  let p = 0
  source.split('\n').forEach((l, k) => {
    for (let c = 0; c < l.length; c++) if (/\S/.test(l[c])) {
      if (!map) { cho(k + 1, chay[p + c]); continue }
      const e = map.findEntry(k, c)          // chỉ tính ký tự có ánh xạ đúng tại chỗ, không suy từ ký tự đứng trước
      if (e.generatedLine === k && e.generatedColumn === c && e.originalLine != null) cho(e.originalLine + 1, chay[p + c])
    }
    p += l.length + 1
  })
  // Dòng không có mã riêng (trống, chú thích, dấu ngoặc): theo dòng có mã gần nhất phía trên và dưới, chỉ tính chưa chạy khi cả hai chưa chạy
  const coMa = (d) => phu.has(d) || hut.has(d), kq = new Set()
  for (let d = 1; d <= dong; d++) {
    let a = d, b = d
    while (a > 0 && !coMa(a)) a--
    while (b <= dong && !coMa(b)) b++
    if (phu.has(a) || phu.has(b)) kq.add(d)
  }
  return kq
}

function doc(dir, tenTep) {
  const kq = {}
  for (const x of readdirSync(dir).filter(n => n.endsWith('.json'))) {
    const j = JSON.parse(readFileSync(join(dir, x), 'utf8'))
    for (const e of Array.isArray(j) ? j : j.result) {
      const f = tenTep(e.url)
      if (!f || !nguon[f]) continue
      for (const d of dongDaChay(f, e.source ?? nguon[f].text, e.functions)) (kq[f] ||= new Set()).add(d)
    }
  }
  return kq
}
const logic = doc(V8L, u => u.startsWith('file:') && relative(ROOT, fileURLToPath(u.split('?')[0])).split(sep).join('/'))
const web = doc(V8E, u => decodeURIComponent(new URL(u).pathname).slice(1))

for (const d of [V8L, V8E]) rmSync(d, { recursive: true, force: true })       // số đo thô khoảng 100 MB, đã gộp xong

const tong = { dong: 0, logic: 0, web: 0, gop: 0 }
const bang = Object.entries(nguon).map(([f, { dong }]) => {
  const l = logic[f] || new Set(), w = web[f] || new Set(), da = new Set([...l, ...w]), g = da.size
  const chua = []                        // các khoảng dòng chưa chạy, để biết cần viết thêm kiểm thử ở đâu
  for (let d = 1; d <= dong; d++) if (!da.has(d)) { if (chua.at(-1)?.[1] === d - 1) chua.at(-1)[1] = d; else chua.push([d, d]) }
  tong.dong += dong; tong.logic += l.size; tong.web += w.size; tong.gop += g
  return { f, dong, logic: l.size, web: w.size, gop: g, chua: chua.map(([a, b]) => a === b ? a : `${a}-${b}`).join(' ') }
}).sort((a, b) => (b.dong - b.gop) - (a.dong - a.gop))
const pt = (a, b = tong.dong) => (a / b * 100).toFixed(2).replace('.', ',') + '%'
const commit = execSync('git rev-parse --short HEAD', { cwd: ROOT }).toString().trim()
const md = ['## Độ phủ dòng của toàn bộ giao diện', '', '| Nguồn | Dòng đã chạy / tổng số dòng | Độ phủ |', '|---|---|---|',
  `| Kiểm thử logic (Node) | ${tong.logic}/${tong.dong} | ${pt(tong.logic)} |`,
  `| Playwright (Chromium) | ${tong.web}/${tong.dong} | ${pt(tong.web)} |`,
  `| **Gộp** | ${tong.gop}/${tong.dong} | **${pt(tong.gop)}** |`, '',
  `${bang.length} tệp, gồm cả tệp chưa có kiểm thử. Commit ${commit}, Node ${process.version}. Lệnh: \`npm run test:coverage:ui\`.`,
  hong.length ? `**Không đạt: ${hong.join(', ')}.**` : 'Mọi kiểm thử đạt.', '']
writeFileSync(join(OUT, 'giao-dien.txt'), md.join('\n') + '\n' + bang.map(r => `${pt(r.gop, r.dong).padStart(8)}  ${String(r.gop).padStart(4)}/${String(r.dong).padEnd(5)} ${r.f}${r.chua ? `   chưa chạy: ${r.chua}` : ''}`).join('\n') + '\n')
writeFileSync(join(OUT, 'giao-dien.json'), JSON.stringify({ commit, tong, bang }, null, 1))
console.log('\n' + md.join('\n'))
if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, md.join('\n') + '\n')
const thap = tong.gop / tong.dong * 100 < SAN
if (thap) console.log(`KHÔNG ĐẠT: độ phủ ${pt(tong.gop)} thấp hơn mức ${SAN}%`)
process.exit(hong.length || thap ? 1 : 0)
