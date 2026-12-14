// utils/graduationAudit.js – Đối chiếu một sinh viên với chương trình khung khi xét tốt nghiệp (thuần logic)
import { checkCurriculum, missingCourses } from './curriculum.js'
import { subjectColumns, countedColumns, defaultPolicy, evaluateStudentSubject, isGuidedSubject, COMPONENTS, COMPONENT_LABEL } from './grading.js'

export const PASS_SCORE = 4.0                      // điểm môn đạt (thang 10)

// Điểm môn chính thức và các thành phần của một sinh viên, chỉ từ điểm giáo viên đã nhập (grades[uid][sid]).
//   → { final: null nếu chưa đủ điểm, parts: [{ key, label, weight (%), score }], practice: { theoryCredits, practiceCredits, score } | null, guided }
export function gradeBreakdown({ subject, cell = {}, policy, quizzes = [], homeworks = [], colDoc = null }) {
  if (isGuidedSubject(subject)) return { final: cell.ck ?? null, parts: [], practice: null, guided: true }
  const colScore = (key) => { const [t, id] = key.split(':'); return (t === 'q' ? cell.quiz?.[id] : cell.hw?.[id]) ?? null }
  // Điểm trắc nghiệm thật nằm trong nhật ký hoạt động của sinh viên (Đào tạo không đọc được), nên chỉ xét các cột đã có điểm trong bảng điểm
  const columns = subjectColumns(subject.id, quizzes, homeworks).filter(c => colScore(c.key) != null)
  const r = evaluateStudentSubject({ policy: { ...defaultPolicy(subject), ...(policy || {}) }, columns, counted: countedColumns(colDoc, columns),
    colScore, colDone: (k) => colScore(k) != null, cell })
  const pr = r.eff.practice
  return {
    final: r.result.final,
    parts: COMPONENTS.filter(k => Number(r.eff.weights[k]) > 0).map(k => ({ key: k, label: COMPONENT_LABEL[k], weight: Number(r.eff.weights[k]), score: r.scores[k] })),
    practice: pr?.enabled ? { theoryCredits: Number(pr.theoryCredits) || 0, practiceCredits: Number(pr.practiceCredits) || 0, score: r.scores.th } : null,
    guided: false,
  }
}

export const finalScoreFromGrades = (input) => gradeBreakdown(input).final

const norm = (c) => String(c || '').trim().toUpperCase()

// Các học phần sinh viên đã đạt (điểm ≥ PASS_SCORE) cộng với môn Đào tạo công nhận hoặc nhập điểm đối chiếu.
//   scores: { [subjectId]: điểm | null };  waived: [{ code, credits?, name?, score? }];  curriculum: để lấy tín chỉ môn được công nhận
//   Mục của Đào tạo có `score` thì thay cho điểm trong bảng điểm (≥ 4,0 đạt, thấp hơn thì chưa đạt); không có `score` là công nhận/miễn.
export function passedSubjects(subjects, scores, waived = [], curriculum = null) {
  const manual = new Map((waived || []).filter(w => norm(w.code)).map(w => [norm(w.code), w]))
  const hasScore = (w) => w && w.score != null && w.score !== ''
  const out = subjects.filter(s => s.code && !hasScore(manual.get(norm(s.code))) && Number(scores?.[s.id]) >= PASS_SCORE)
  const have = new Set(out.map(s => norm(s.code)))
  const inProgram = new Map((curriculum?.modules || []).flatMap(m => m.courses || []).map(c => [norm(c.code), c]))
  for (const [code, w] of manual) {
    if (have.has(code)) continue
    if (w.score != null && w.score !== '' && Number(w.score) < PASS_SCORE) continue
    have.add(code)
    const c = inProgram.get(code)
    out.push({ id: 'waived:' + code, code: w.code, name: w.name || c?.name || w.code, credits: Number(c?.credits ?? w.credits) || 0, waived: true })
  }
  return out
}

// Bảng đối chiếu từng môn của chương trình khung: điểm trong bảng điểm, điểm/công nhận do Đào tạo nhập, đạt hay chưa
export function courseRows(curriculum, subjects, scores, waived = []) {
  const best = new Map()
  for (const s of subjects) {
    const v = scores?.[s.id]
    if (s.code && v != null && (!best.has(norm(s.code)) || v > best.get(norm(s.code)))) best.set(norm(s.code), v)
  }
  const manual = new Map((waived || []).map(w => [norm(w.code), w]))
  const seen = new Set()
  const rows = []
  for (const m of curriculum?.modules || []) for (const c of m.courses || []) {
    const code = norm(c.code)
    if (seen.has(code)) continue
    seen.add(code)
    const w = manual.get(code)
    const grade = best.has(code) ? best.get(code) : null
    const hasScore = !!w && w.score != null && w.score !== ''
    const passed = w ? (hasScore ? Number(w.score) >= PASS_SCORE : true) : (grade != null && grade >= PASS_SCORE)
    rows.push({ code: c.code, name: c.name, credits: Number(c.credits) || 0, moduleName: m.name, kind: m.kind,
      grade, manual: w || null, effective: hasScore ? Number(w.score) : grade, passed, source: w ? (hasScore ? 'doichieu' : 'mien') : grade != null ? 'bangdiem' : null })
  }
  return rows
}

// Cập nhật danh sách công nhận/điểm đối chiếu cho một môn. patch: { score } (số, '' để bỏ), { waive: true } (miễn, không điểm), { clear: true }
export function setCourseOverride(waived, course, patch) {
  const code = norm(course.code)
  const rest = (waived || []).filter(w => norm(w.code) !== code)
  if (patch.clear) return rest
  const base = { code: course.code, name: course.name, credits: Number(course.credits) || 0 }
  if (patch.waive) return [...rest, base]
  const t = String(patch.score ?? '').trim().replace(',', '.')
  if (t === '') return rest
  if (!/^\d+(\.\d+)?$/.test(t) || Number(t) > 10) return waived || []
  return [...rest, { ...base, score: Number(t) }]
}

// ── Minh chứng: link http(s) hoặc file sinh viên đã tải lên (máy chủ chỉ cho chủ file, Đào tạo, Admin mở) ──
export const isGradFile = (u) => /^\/uploads\/graduation\/[0-9a-f]{16}_[A-Za-z0-9._-]+$/.test(String(u ?? '').trim())
export const isEvidenceUrl = (u) => /^https?:\/\/\S+$/i.test(String(u ?? '').trim()) || isGradFile(u)

// ── Mẫu nhắc sinh viên ──
export const NOTICE_TEMPLATES = [
  { key: 'cert', label: 'Thiếu minh chứng chuẩn đầu ra', text: 'Em cần bổ sung minh chứng chuẩn đầu ra còn thiếu (tải file hoặc dán link ngay trong phiếu xét tốt nghiệp).' },
  { key: 'credits', label: 'Thiếu tín chỉ so với chương trình khung', text: 'Số tín chỉ tích lũy của em còn thiếu so với chương trình khung. Em liên hệ Phòng Đào tạo để được hướng dẫn đăng ký học bổ sung.' },
  { key: 'update', label: 'Cập nhật số liệu', text: 'Thông tin trong phiếu chưa khớp với dữ liệu của trường. Em kiểm tra và cập nhật lại số tín chỉ, GPA, rồi nộp lại phiếu.' },
  { key: 'grade', label: 'Đối chiếu điểm', text: 'Phòng Đào tạo cần đối chiếu điểm một số môn của em. Em chuẩn bị bảng điểm và liên hệ Phòng Đào tạo.' },
]

// ── Việc sinh viên cần làm để hoàn thiện phiếu (khối nhắc nhở ở trang đăng ký xét tốt nghiệp) ──
//   form: dữ liệu phiếu đang nhập; app: phiếu đã nộp (hoặc null); ctx: { requiredCredits, debt }; certs: GRAD_CERTS
//   → [{ key, level: 'danger'|'warning'|'info', title, detail, fix? }]
//   fix: { kind: 'field' } | { kind: 'cert', certKey } (nhập minh chứng ngay trong khối) | { kind: 'page', page, label } | { kind: 'contact', label }
export function studentTodo(form, app, ctx = {}, certs = [], minGpa = 2.0) {
  const out = []
  const gpa = Number(String(form.gpa ?? '').replace(',', '.'))
  const blank = [['name', 'Họ tên'], ['studentId', 'Mã số sinh viên'], ['className', 'Lớp'], ['round', 'Đợt xét']].filter(([k]) => !String(form[k] ?? '').trim())
  if (blank.length) out.push({ key: 'fields', level: 'danger', title: 'Còn thiếu thông tin trong phiếu', detail: blank.map(b => b[1]).join(', '), fix: { kind: 'field' } })
  if (!(Number(form.credits) > 0)) out.push({ key: 'credits-empty', level: 'danger', title: 'Chưa khai số tín chỉ tích lũy', detail: 'Điền ở mục "Số TC tích lũy".', fix: { kind: 'field' } })
  if (String(form.gpa ?? '') === '' || isNaN(gpa)) out.push({ key: 'gpa-empty', level: 'danger', title: 'Chưa khai GPA tích lũy', detail: 'Điền ở mục "GPA tích lũy".', fix: { kind: 'field' } })
  else if (gpa < minGpa) out.push({ key: 'gpa-low', level: 'warning', title: `GPA dưới mức tối thiểu ${minGpa.toFixed(2)}`, detail: 'Liên hệ Phòng Đào tạo để được tư vấn cải thiện điểm hoặc học lại.', fix: { kind: 'contact', label: 'Liên hệ Phòng Đào tạo' } })
  if (ctx.requiredCredits && Number(form.credits) > 0 && Number(form.credits) < ctx.requiredCredits)
    out.push({ key: 'credits-short', level: 'warning', title: `Còn thiếu ${ctx.requiredCredits - Number(form.credits)} tín chỉ so với chương trình khung`,
      detail: `Khai ${form.credits}/${ctx.requiredCredits} TC. Cần học bổ sung: liên hệ Phòng Đào tạo để đăng ký.`, fix: { kind: 'contact', label: 'Liên hệ Phòng Đào tạo' } })
  for (const c of certs) {
    const has = !!form.certs?.[c.key]
    const ev = String(form.certEvidence?.[c.key] ?? '').trim()
    if (!has) out.push({ key: 'cert-' + c.key, level: 'warning', title: `Chưa có: ${c.label}`, detail: 'Đã có chứng chỉ thì tích vào ô và đính kèm minh chứng. Chưa có thì liên hệ Phòng Đào tạo để biết cách hoàn thiện.', fix: { kind: 'cert', certKey: c.key } })
    else if (!ev) out.push({ key: 'ev-' + c.key, level: 'info', title: `Chưa đính kèm minh chứng: ${c.label}`, detail: 'Tải file nhẹ (PDF/ảnh, tối đa 3 MB) hoặc dán link.', fix: { kind: 'cert', certKey: c.key } })
  }
  if (ctx.debt > 0) out.push({ key: 'debt', level: 'warning', title: `Còn nợ học phí ${ctx.debt.toLocaleString('vi-VN')} đ`, detail: 'Xem chi tiết và hạn nộp ở trang Học phí; cần hỗ trợ thì liên hệ Phòng Tài chính.', fix: { kind: 'page', page: 'tuition', label: 'Mở trang Học phí' } })
  if (app?.status === 'needsFix' && app.review) out.push({ key: 'review', level: 'danger', title: 'Phòng Đào tạo yêu cầu bổ sung', detail: app.review, fix: { kind: 'contact', label: 'Liên hệ Phòng Đào tạo' } })
  return out
}

// Kết quả đối chiếu CTĐT: thiếu môn nào (bắt buộc), thiếu bao nhiêu tín chỉ, từng module
export function auditAgainstCurriculum(curriculum, passed) {
  if (!curriculum) return null
  const report = checkCurriculum(curriculum, passed)
  const missing = missingCourses(report)
  const earned = report.offeredCredits
  return {
    report, missing,
    earnedCredits: earned, totalCredits: report.totalCredits,
    shortageCredits: Math.max(0, report.totalCredits - earned),
    electiveShort: report.modules.filter(m => m.kind !== 'required' && m.shortage > 0),
    ok: report.modules.every(m => m.ok) && earned >= report.totalCredits,
  }
}

// Chọn CTĐT cho sinh viên: ưu tiên cùng ngành (không phân biệt hoa thường), không có thì chương trình đầu tiên
export function pickProgram(programs, major) {
  const m = String(major || '').trim().toLowerCase()
  return (m && programs.find(p => String(p.major || '').trim().toLowerCase() === m)) || programs[0] || null
}

// ── Lịch sử thay đổi phiếu (do Đào tạo/Admin thực hiện) ──
export const HISTORY_MAX = 100
const FIELD_LABEL = { status: 'Trạng thái', review: 'Ý kiến', credits: 'Số TC tích lũy', gpa: 'GPA', round: 'Đợt xét', className: 'Lớp', major: 'Ngành',
  faculty: 'Khoa', name: 'Họ tên', studentId: 'MSSV', email: 'Email', phone: 'SĐT', evidence: 'Link minh chứng', note: 'Ghi chú SV', thesisTitle: 'Khóa luận' }
const show = (v) => v == null || v === '' ? '(trống)' : String(v)

// Danh sách thay đổi giữa hai bản phiếu → ['Trạng thái: a → b', …]; rỗng nếu không đổi gì
// labelOf: { status: {approved: 'Đủ điều kiện'}, certs: {english: 'Ngoại ngữ'} } để hiện tên dễ đọc
export function diffApp(before = {}, after = {}, labelOf = {}) {
  const out = []
  for (const [k, label] of Object.entries(FIELD_LABEL)) {
    if (k in after && show(before[k]) !== show(after[k])) out.push(`${label}: ${show(labelOf[k]?.[before[k]] ?? before[k])} → ${show(labelOf[k]?.[after[k]] ?? after[k])}`)
  }
  for (const k of new Set([...Object.keys(before.certs || {}), ...Object.keys(after.certs || {})])) {
    if (!!before.certs?.[k] !== !!after.certs?.[k]) out.push(`Chuẩn đầu ra ${labelOf.certs?.[k] || k}: ${after.certs?.[k] ? 'đã có' : 'chưa có'}`)
  }
  for (const k of new Set([...Object.keys(before.certEvidence || {}), ...Object.keys(after.certEvidence || {})])) {
    if (show(before.certEvidence?.[k]) !== show(after.certEvidence?.[k])) out.push(`Minh chứng ${labelOf.certs?.[k] || k}: ${show(before.certEvidence?.[k])} → ${show(after.certEvidence?.[k])}`)
  }
  const wc = (a) => (a || []).map(x => norm(x.code) + (x.score != null && x.score !== '' ? '=' + x.score : '')).sort().join(', ')
  if (wc(before.waived) !== wc(after.waived)) out.push(`Môn công nhận / điểm đối chiếu: ${wc(before.waived) || '(không)'} → ${wc(after.waived) || '(không)'}`)
  return out
}

export function appendHistory(history, entry, now = new Date()) {
  const old = Array.isArray(history) ? history : []
  if (!entry?.changes?.length) return old
  return [...old, { at: now.toISOString(), by: String(entry.by || ''), changes: entry.changes.map(String) }].slice(-HISTORY_MAX)
}
