// Đọc JSON { subjects, grades, policies, columns, quizzes, homeworks, enrolled } từ stdin, in { uid: { earned, gpa, failed } }
// theo đúng utils/transcript.js (trang Bảng điểm) – để test_seed_semester.py đối chiếu số liệu giả lập với trang web.
import { buildTranscript } from '../../utils/transcript.js'
let raw = ''
process.stdin.setEncoding('utf8')
for await (const chunk of process.stdin) raw += chunk
const d = JSON.parse(raw)
const out = {}
for (const [uid, cells] of Object.entries(d.grades || {})) {
  const t = buildTranscript({ subjects: d.subjects, cells, enrolledIds: d.enrolled?.[uid] || [], policies: d.policies || {},
    columns: d.columns || {}, quizzes: d.quizzes || [], homeworks: d.homeworks || [] })
  const graded = new Map(t.rows.filter(r => r.final != null).map(r => [r.code, r.credits]))
  out[uid] = { earned: t.earnedCredits, gpa: t.gpa, failed: t.failed, graded: [...graded.values()].reduce((a, b) => a + b, 0),
    failedCredits: t.failed.reduce((a, c) => a + graded.get(c), 0) }
}
process.stdout.write(JSON.stringify(out))
