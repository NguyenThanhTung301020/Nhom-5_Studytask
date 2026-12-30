// utils/transcript.js – Bảng điểm toàn khóa của một sinh viên (thuần logic, dùng chung cho trang Bảng điểm, Hồ sơ, Xét tốt nghiệp)
// Nguồn duy nhất là điểm giáo viên đã nhập (sharedData.grades[uid]) và quy chế điểm của từng học phần,
// nên tín chỉ tích lũy và GPA ở mọi trang luôn khớp nhau.
//   - Điểm học phần và điểm thành phần: gradeBreakdown (cùng cách tính với trang Xét tốt nghiệp của Phòng Đào tạo).
//   - Môn học nhiều lần (cùng mã): lấy lần điểm cao nhất.
//   - Tín chỉ tích lũy: tổng tín chỉ các môn đạt (≥ 4,0).
//   - GPA tích lũy (hệ 4): trung bình điểm hệ 4 của các môn đã đạt, trọng số tín chỉ; làm tròn 2 chữ số.
//   scripts/seed_semester.py (transcript_summary) tính đúng như vậy khi giả lập số liệu.
import { gradeBreakdown, PASS_SCORE } from './graduationAudit.js'
import { toLetter } from './studyTools.js'
import { termKey, termName, isUpcoming } from './scope.js'

const norm = (c) => String(c || '').trim().toUpperCase()

// → { rows, terms: [{ key, label, rows, credits, gpa }], earnedCredits, gpa, inProgressCredits, failed: [mã] }
//   row: { id, code, name, credits, final, letter, gpa4, status: 'dat' | 'chua-dat' | 'dang-hoc' | 'chua-co-diem', detail (gradeBreakdown) | null, namHoc, ky }
export function buildTranscript({ subjects = [], cells = {}, enrolledIds = [], policies = {}, columns = {}, quizzes = [], homeworks = [], events = [], cur }) {
  const byId = new Map(subjects.map(s => [String(s.id), s]))
  const ids = new Set([...Object.keys(cells || {}), ...enrolledIds.map(String)])
  const rows = []
  for (const id of ids) {
    const s = byId.get(id)
    if (!s) continue
    // Mới làm trắc nghiệm, giáo viên chưa nhập gì: vẫn hiện điểm thành phần đã có
    const cell = cells?.[id] || (events.some(e => e.type === 'quiz' && e.subjectId === s.id) ? {} : null)
    const detail = cell ? gradeBreakdown({ subject: s, cell, policy: policies[id], quizzes, homeworks, colDoc: columns[id], events }) : null
    const final = detail ? detail.final : null
    if (final == null && isUpcoming(s, cur)) continue     // chưa đến kỳ: chỉ hiện ở Chương trình đào tạo, không ghi "Đang học"
    const lt = final == null ? null : toLetter(final)
    const status = final != null ? (final >= PASS_SCORE ? 'dat' : 'chua-dat') : s.trangThai === 'da-ket-thuc' ? 'chua-co-diem' : 'dang-hoc'
    rows.push({ id: s.id, code: s.code || '', name: s.name || '', credits: Number(s.credits) || 0, final,
      letter: lt?.letter || null, gpa4: lt ? lt.gpa4 : null, status, detail, namHoc: s.namHoc || '', ky: s.ky || 0 })
  }
  rows.sort((a, b) => (a.namHoc || '9').localeCompare(b.namHoc || '9') || a.ky - b.ky || a.code.localeCompare(b.code))

  const sum = summarize(rows)
  const groups = new Map()
  for (const r of rows) {
    const key = termKey(r) || 'khac'
    if (!groups.has(key)) groups.set(key, { key, label: key === 'khac' ? 'Học phần khác' : termName(r.namHoc, r.ky), rows: [] })
    groups.get(key).rows.push(r)
  }
  const terms = [...groups.values()].map(t => { const x = summarize(t.rows); return { ...t, credits: x.earnedCredits, gpa: x.gpa } })
  return { rows, terms, ...sum }
}

// Tín chỉ tích lũy, GPA (chuỗi "3.25" hoặc null), tín chỉ đang học, mã môn chưa đạt
export function summarize(rows = []) {
  const best = new Map()
  for (const r of rows) {
    if (r.final == null) continue
    const k = norm(r.code) || String(r.id)
    if (!best.has(k) || r.final > best.get(k).final) best.set(k, r)
  }
  const passed = [...best.values()].filter(r => r.final >= PASS_SCORE)
  const earnedCredits = passed.reduce((s, r) => s + r.credits, 0)
  // Hệ 4 là bội của 0,5 nên cộng theo số nguyên (gpa4 × 2 × tín chỉ) rồi chia một lần: kết quả không phụ thuộc thứ tự môn
  const half = passed.reduce((s, r) => s + Math.round(r.gpa4 * 2) * r.credits, 0)
  const gpa = earnedCredits ? (half / (2 * earnedCredits)).toFixed(2) : null
  const passedCodes = new Set(passed.map(r => norm(r.code) || String(r.id)))
  const inProgress = rows.filter(r => r.status === 'dang-hoc' && !passedCodes.has(norm(r.code) || String(r.id)))
  const inProgressCredits = inProgress.reduce((s, r) => s + r.credits, 0)
  const inProgressCount = inProgress.length
  const failed = [...best.values()].filter(r => r.final < PASS_SCORE && !passedCodes.has(norm(r.code))).map(r => r.code).sort()
  return { earnedCredits, gpa, inProgressCredits, inProgressCount, failed }
}
