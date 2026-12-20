// Đọc JSON { subjects, grades, policies, columns, quizzes, homeworks, quizResults, enrolled } từ stdin, in { uid: { earned, gpa, failed } }
// theo đúng utils/transcript.js (trang Bảng điểm) – để test_seed_semester.py đối chiếu số liệu giả lập với trang web.
// Có thêm { cfg, tuition: { uid: hồ sơ học phí } } thì in kèm công nợ theo utils/tuition.js (trang Học phí).
import { buildTranscript } from '../../utils/transcript.js'
import { resultToEvent } from '../../utils/quizScores.js'
import { tuitionSummary } from '../../utils/tuition.js'
let raw = ''
process.stdin.setEncoding('utf8')
for await (const chunk of process.stdin) raw += chunk
const d = JSON.parse(raw)
const out = {}
for (const [uid, cells] of Object.entries(d.grades || {})) {
  const t = buildTranscript({ subjects: d.subjects, cells, enrolledIds: d.enrolled?.[uid] || [], policies: d.policies || {},
    columns: d.columns || {}, quizzes: d.quizzes || [], homeworks: d.homeworks || [],
    events: (d.quizResults || []).filter(r => r.uid === uid).map(resultToEvent) })
  const graded = new Map(t.rows.filter(r => r.final != null).map(r => [r.code, r.credits]))
  out[uid] = { earned: t.earnedCredits, gpa: t.gpa, failed: t.failed, graded: [...graded.values()].reduce((a, b) => a + b, 0),
    failedCredits: t.failed.reduce((a, c) => a + graded.get(c), 0) }
  if (d.cfg) out[uid].debt = tuitionSummary({ subjectIds: d.enrolled?.[uid] || [] }, d.subjects, d.cfg, d.tuition?.[uid] || {}, '2026-12-02').debt
}
process.stdout.write(JSON.stringify(out))
