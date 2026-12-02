// utils/graduationAudit.js – Đối chiếu một sinh viên với chương trình khung khi xét tốt nghiệp (thuần logic)
import { checkCurriculum, missingCourses } from './curriculum.js'
import { subjectColumns, countedColumns, defaultPolicy, evaluateStudentSubject, isGuidedSubject } from './grading.js'

export const PASS_SCORE = 4.0                      // điểm môn đạt (thang 10)

// Điểm môn chính thức của một sinh viên, chỉ từ điểm giáo viên đã nhập (grades[uid][sid]); null = chưa đủ điểm
export function finalScoreFromGrades({ subject, cell = {}, policy, quizzes = [], homeworks = [], colDoc = null }) {
  if (isGuidedSubject(subject)) return cell.ck ?? null
  const colScore = (key) => { const [t, id] = key.split(':'); return (t === 'q' ? cell.quiz?.[id] : cell.hw?.[id]) ?? null }
  // Điểm trắc nghiệm thật nằm trong nhật ký hoạt động của sinh viên (Đào tạo không đọc được), nên chỉ xét các cột đã có điểm trong bảng điểm
  const columns = subjectColumns(subject.id, quizzes, homeworks).filter(c => colScore(c.key) != null)
  const r = evaluateStudentSubject({ policy: { ...defaultPolicy(subject), ...(policy || {}) }, columns, counted: countedColumns(colDoc, columns),
    colScore, colDone: (k) => colScore(k) != null, cell }).result
  return r.final
}

const norm = (c) => String(c || '').trim().toUpperCase()

// Các học phần sinh viên đã đạt (điểm ≥ PASS_SCORE) cộng với môn Đào tạo công nhận / miễn.
//   scores: { [subjectId]: điểm | null };  waived: [{ code, credits?, name? }];  curriculum: để lấy tín chỉ môn được công nhận
export function passedSubjects(subjects, scores, waived = [], curriculum = null) {
  const out = subjects.filter(s => s.code && Number(scores?.[s.id]) >= PASS_SCORE)
  const have = new Set(out.map(s => norm(s.code)))
  const inProgram = new Map((curriculum?.modules || []).flatMap(m => m.courses || []).map(c => [norm(c.code), c]))
  for (const w of waived || []) {
    const code = norm(w.code)
    if (!code || have.has(code)) continue
    have.add(code)
    const c = inProgram.get(code)
    out.push({ id: 'waived:' + code, code: w.code, name: w.name || c?.name || w.code, credits: Number(c?.credits ?? w.credits) || 0, waived: true })
  }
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
  const wc = (a) => (a || []).map(x => norm(x.code)).sort().join(',')
  if (wc(before.waived) !== wc(after.waived)) out.push(`Môn công nhận/miễn: ${wc(before.waived) || '(không)'} → ${wc(after.waived) || '(không)'}`)
  return out
}

export function appendHistory(history, entry, now = new Date()) {
  const old = Array.isArray(history) ? history : []
  if (!entry?.changes?.length) return old
  return [...old, { at: now.toISOString(), by: String(entry.by || ''), changes: entry.changes.map(String) }].slice(-HISTORY_MAX)
}
