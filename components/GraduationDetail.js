// components/GraduationDetail.js – Chi tiết một phiếu xét tốt nghiệp cho Phòng Đào tạo / Admin
//   Đối chiếu chương trình khung (thiếu môn nào, thiếu bao nhiêu tín chỉ), xem minh chứng từng chuẩn đầu ra,
//   chỉnh trạng thái, ý kiến, số liệu; công nhận/miễn môn; làm mới khi sinh viên nộp lại; lịch sử thay đổi.
import { getDocument, setDocument, listDocuments, errorText } from '../utils/store.js'
import { isFirebaseReady, loadSharedData } from '../utils/firebase.js'
import { load } from '../utils/helpers.js'
import { GRAD_STATUS, GRAD_CERTS } from '../utils/constants.js'
import { finalScoreFromGrades, passedSubjects, auditAgainstCurriculum, pickProgram, diffApp, appendHistory, PASS_SCORE, courseRows, setCourseOverride, isEvidenceUrl, isGradFile, NOTICE_TEMPLATES } from '../utils/graduationAudit.js'
import { loadGradeEvents } from '../utils/gradeEvents.js'

const { useState, useEffect, useMemo, createElement: h } = window.React
const Frag = window.React.Fragment

const LABELS = { status: Object.fromEntries(Object.entries(GRAD_STATUS).map(([k, v]) => [k, v.label])), certs: Object.fromEntries(GRAD_CERTS.map(c => [c.key, c.label])) }
const EDITABLE = ['round', 'className', 'major', 'faculty', 'credits', 'gpa']
const fmtTime = (iso) => iso ? new Date(iso).toLocaleString('vi-VN') : '—'
const checkIcon = (ok) => ok === true ? h('i', { className: 'bi bi-check-circle-fill text-success' })
  : ok === false ? h('i', { className: 'bi bi-x-circle-fill text-danger' }) : h('i', { className: 'bi bi-dash-circle text-muted' })
const link = (url, text) => isEvidenceUrl(url)
  ? h('a', { href: url.trim(), target: '_blank', rel: 'noopener noreferrer', className: 'small text-break' }, h('i', { className: `bi bi-${isGradFile(url) ? 'paperclip' : 'box-arrow-up-right'} me-1` }), text || url.trim())
  : h('span', { className: 'small text-muted' }, 'Chưa nộp minh chứng')

const draftOf = (a) => ({
  status: a.status === 'submitted' ? 'approved' : a.status, review: a.review || '',
  ...Object.fromEntries(EDITABLE.map(k => [k, a[k] ?? ''])),
  certs: { ...(a.certs || {}) }, waived: [...(a.waived || [])],
})

export default function GraduationDetail({ app, user, subjects = [], onSaved, onClose }) {
  const [base, setBase]   = useState(app)                   // bản phiếu đang đối chiếu (làm mới được)
  const [draft, setDraft] = useState(() => draftOf(app))
  const [data, setData]   = useState(null)                  // { programs, grades, quizzes, homeworks, policies, columns, subjects, events }
  const [programId, setProgramId] = useState(null)
  const [msg, setMsg]     = useState(null)
  const [busy, setBusy]   = useState(false)
  const [onlyOpen, setOnlyOpen] = useState(true)            // bảng đối chiếu: chỉ môn chưa đạt
  const [notice, setNotice] = useState({ message: '', link: '' })
  const uid = app.id
  const set = (patch) => setDraft(d => ({ ...d, ...patch }))

  const loadData = async () => {
    try {
      const [programs, policies, columns, events] = await Promise.all([listDocuments('curriculum').catch(() => []), listDocuments('gradingPolicies').catch(() => []), listDocuments('gradingColumns').catch(() => []),
        loadGradeEvents(uid)])     // lỗi thì báo, không đối chiếu bằng điểm thiếu
      const shared = isFirebaseReady() ? ((await loadSharedData()) || {}) : { grades: load('st_grades', {}) }
      setData({ events, programs, grades: shared.grades || {}, quizzes: shared.quizzes || [], homeworks: shared.homeworks || [],
        subjects: shared.subjects?.length ? shared.subjects : subjects,
        policies: Object.fromEntries(policies.map(p => [p.id, p])), columns: Object.fromEntries(columns.map(c => [c.id, c])) })
    } catch (e) { setMsg({ type: 'danger', text: errorText(e) }) }
  }
  useEffect(() => { loadData() }, [])   // eslint-disable-line react-hooks/exhaustive-deps

  const program = useMemo(() => data && (data.programs.find(p => p.id === programId) || pickProgram(data.programs, draft.major)), [data, programId, draft.major])
  const scores = useMemo(() => {
    if (!data) return {}
    const mine = data.grades[uid] || {}
    const cellOf = (s) => mine[s.id] || mine[String(s.id)] || (data.events.some(e => e.type === 'quiz' && e.subjectId === s.id) ? {} : null)
    return Object.fromEntries(data.subjects.filter(cellOf).map(s => [s.id, finalScoreFromGrades({
      subject: s, events: data.events, cell: cellOf(s), policy: data.policies[String(s.id)], quizzes: data.quizzes, homeworks: data.homeworks, colDoc: data.columns[String(s.id)] })]))
  }, [data, uid])
  const passed = useMemo(() => data ? passedSubjects(data.subjects, scores, draft.waived, program) : [], [data, scores, draft.waived, program])
  const audit = useMemo(() => auditAgainstCurriculum(program, passed), [program, passed])
  const rows = useMemo(() => data ? courseRows(program, data.subjects, scores, draft.waived) : [], [data, program, scores, draft.waived])

  // Làm mới: nạp lại phiếu (sinh viên có thể đã nộp lại) và dữ liệu điểm; bỏ các chỉnh sửa chưa lưu
  const refresh = async () => {
    setMsg(null)
    try {
      const fresh = await getDocument('graduationApps', uid)
      if (!fresh) { setMsg({ type: 'warning', text: 'Phiếu không còn tồn tại (sinh viên đã rút).' }); return }
      const changed = fresh.submittedAt !== base.submittedAt
      setBase(fresh); setDraft(draftOf(fresh)); await loadData()
      setMsg({ type: 'info', text: changed ? 'Sinh viên đã nộp lại phiếu: đã cập nhật số liệu mới nhất.' : 'Đã làm mới dữ liệu phiếu và bảng điểm.' })
    } catch (e) { setMsg({ type: 'danger', text: errorText(e) }) }
  }

  const needReview = ['needsFix', 'rejected'].includes(draft.status) && !draft.review.trim()
  const badNum = draft.credits !== '' && !(Number(draft.credits) >= 0) ? 'Số tín chỉ không hợp lệ' : draft.gpa !== '' && isNaN(Number(String(draft.gpa).replace(',', '.'))) ? 'GPA không hợp lệ' : null

  const save = async () => {
    setBusy(true); setMsg(null)
    try {
      const fresh = await getDocument('graduationApps', uid)
      if (!fresh) { setMsg({ type: 'warning', text: 'Phiếu không còn tồn tại (sinh viên đã rút).' }); setBusy(false); return }
      if (fresh.submittedAt !== base.submittedAt) {      // sinh viên nộp lại trong lúc đang xem: không ghi đè bằng số liệu cũ
        setBase(fresh); setDraft(draftOf(fresh)); await loadData()
        setMsg({ type: 'warning', text: 'Sinh viên vừa nộp lại phiếu. Đã tải bản mới, hãy xem lại rồi lưu.' }); setBusy(false); return
      }
      const patch = { status: draft.status, review: draft.review.trim(), certs: draft.certs, waived: draft.waived,
        ...Object.fromEntries(EDITABLE.map(k => [k, k === 'credits' ? (draft.credits === '' ? '' : Number(draft.credits)) : k === 'gpa' ? String(draft.gpa).replace(',', '.') : String(draft[k]).trim()])) }
      const by = user.name || user.username || ''
      const changes = diffApp(fresh, { ...fresh, ...patch }, LABELS)
      await setDocument('graduationApps', uid, { ...patch, reviewedBy: by, reviewedAt: new Date().toISOString(), history: appendHistory(fresh.history, { by, changes }) })
      onSaved('Đã lưu phiếu' + (changes.length ? ` (${changes.length} thay đổi được ghi vào lịch sử).` : '.'))
    } catch (e) { setMsg({ type: 'danger', text: errorText(e) }); setBusy(false) }
  }

  const override = (course, patch) => set({ waived: setCourseOverride(draft.waived, course, patch) })

  // Gửi nhắc sinh viên: ghi ngay (không cần bấm Lưu), sinh viên thấy ở chuông thông báo và trang xét tốt nghiệp
  const sendNotice = async () => {
    setBusy(true); setMsg(null)
    try {
      const fresh = await getDocument('graduationApps', uid)
      if (!fresh) { setMsg({ type: 'warning', text: 'Phiếu không còn tồn tại (sinh viên đã rút).' }); setBusy(false); return }
      const by = user.name || user.username || ''
      const entry = { at: new Date().toISOString(), by, message: notice.message.trim(), ...(notice.link.trim() ? { link: notice.link.trim() } : {}) }
      await setDocument('graduationApps', uid, { notices: [...(fresh.notices || []), entry].slice(-50), history: appendHistory(fresh.history, { by, changes: ['Gửi nhắc sinh viên: ' + entry.message.slice(0, 120)] }) })
      const again = await getDocument('graduationApps', uid)
      setBase(b => ({ ...b, notices: again.notices, history: again.history }))
      setNotice({ message: '', link: '' })
      setMsg({ type: 'success', text: 'Đã gửi nhắc cho sinh viên.' })
    } catch (e) { setMsg({ type: 'danger', text: errorText(e) }) }
    setBusy(false)
  }

  const num = (key, label, col = 'col-6 col-md-4') => h('div', { className: col },
    h('label', { className: 'form-label small fw-semibold mb-0', htmlFor: 'gd-' + key }, label),
    h('input', { id: 'gd-' + key, className: 'form-control form-control-sm', value: draft[key], disabled: base.profileFields?.includes(key), onChange: e => set({ [key]: e.target.value }) }),
    base.profileFields?.includes(key) && h('div', { className: 'form-text small' }, 'Theo hồ sơ sinh viên'))
  const section = (icon, title, body) => h('div', { className: 'card border-0 shadow-sm mb-3' },
    h('div', { className: 'card-header bg-transparent border-0 fw-bold pt-3' }, h('i', { className: `bi bi-${icon} me-2 text-primary` }), title),
    h('div', { className: 'card-body pt-1' }, body))

  const declared = Number(draft.credits) || 0
  const curriculumBlock = !data ? h('div', { className: 'text-center py-3' }, h('div', { className: 'spinner-border spinner-border-sm text-primary' }))
    : !program ? h('div', { className: 'small text-muted' }, 'Chưa có chương trình đào tạo để đối chiếu. Tạo chương trình ở trang Chương trình đào tạo.')
    : h(Frag, null,
      h('div', { className: 'd-flex flex-wrap align-items-center gap-2 mb-2' },
        h('select', { className: 'form-select form-select-sm', style: { width: 'auto', maxWidth: '100%' }, 'aria-label': 'Chương trình đào tạo', value: program.id, onChange: e => setProgramId(e.target.value) },
          data.programs.map(p => h('option', { key: p.id, value: p.id }, [p.name, p.major, p.cohort].filter(Boolean).join(' – ')))),
        h('span', { className: `badge ${audit.ok ? 'bg-success' : 'bg-danger'}` }, audit.ok ? 'Đủ theo chương trình khung' : 'Chưa đủ theo chương trình khung')),
      h('div', { className: 'row g-2 text-center mb-2' },
        [['Tín chỉ đạt (từ bảng điểm + công nhận)', audit.earnedCredits], ['Tổng theo chương trình khung', audit.totalCredits], ['Còn thiếu (TC)', audit.shortageCredits, audit.shortageCredits ? 'danger' : 'success'], ['Sinh viên khai', declared]]
          .map(([l, v, c]) => h('div', { key: l, className: 'col-6 col-md-3' }, h('div', { className: `fw-bold fs-5 text-${c || 'body'}` }, v), h('div', { className: 'small text-muted' }, l)))),
      declared && declared !== audit.earnedCredits && h('div', { className: 'alert alert-warning small py-2' },
        `Số TC sinh viên khai (${declared}) khác số tính từ bảng điểm (${audit.earnedCredits}). Điểm môn ≥ ${PASS_SCORE.toFixed(1)} mới được tính; môn chưa đủ điểm hoặc chưa nhập điểm thì chưa tính.`),
      audit.missing.length === 0 ? h('div', { className: 'small text-success mb-2' }, h('i', { className: 'bi bi-check-circle me-1' }), 'Không thiếu môn bắt buộc nào.')
        : h('div', { className: 'small text-danger mb-2' }, h('i', { className: 'bi bi-exclamation-circle me-1' }), `Thiếu ${audit.missing.length} môn bắt buộc (${audit.missing.reduce((n, c) => n + (Number(c.credits) || 0), 0)} TC).`),
      h('div', { className: 'd-flex flex-wrap align-items-center gap-2 mb-1' },
        h('span', { className: 'fw-semibold small' }, 'Đối chiếu điểm từng môn'),
        h('label', { className: 'form-check small mb-0 ms-auto' },
          h('input', { type: 'checkbox', className: 'form-check-input', checked: onlyOpen, onChange: e => setOnlyOpen(e.target.checked) }),
          h('span', { className: 'form-check-label' }, 'Chỉ môn chưa đạt'))),
      h('div', { className: 'table-responsive mb-2', style: { maxHeight: 340, overflow: 'auto' } }, h('table', { className: 'table table-sm align-middle mb-0' },
        h('thead', null, h('tr', null, ['Môn', 'TC', 'Điểm bảng điểm', 'Điểm đối chiếu', 'Kết quả', ''].map(t => h('th', { key: t, className: 'small text-muted text-nowrap' }, t)))),
        h('tbody', null,
          rows.filter(r => !onlyOpen || !r.passed).length === 0 && h('tr', null, h('td', { colSpan: 6, className: 'text-center text-muted small py-3' }, onlyOpen ? 'Mọi môn đều đã đạt.' : 'Chương trình chưa có môn.')),
          rows.filter(r => !onlyOpen || !r.passed).map(r => h('tr', { key: r.code },
            h('td', null, h('span', { className: 'fw-semibold' }, r.code), ' ', r.name),
            h('td', null, r.credits),
            h('td', { className: 'text-nowrap' }, r.grade == null ? h('span', { className: 'text-muted' }, '—') : r.grade.toFixed(1)),
            h('td', { style: { minWidth: 84 } }, h('input', { className: 'form-control form-control-sm', style: { width: 76 }, inputMode: 'decimal', placeholder: 'Nhập',
              'aria-label': 'Điểm đối chiếu ' + r.code, defaultValue: r.manual?.score ?? '', key: r.code + ':' + (r.manual?.score ?? ''),
              onBlur: e => { if (e.target.value !== String(r.manual?.score ?? '')) override(r, { score: e.target.value }) } })),
            h('td', { className: 'text-nowrap small' }, r.passed ? h('span', { className: 'text-success' }, r.source === 'mien' ? 'Miễn / công nhận' : r.source === 'doichieu' ? 'Đạt (đối chiếu)' : 'Đạt')
              : h('span', { className: 'text-danger' }, r.source === 'doichieu' ? 'Chưa đạt (đối chiếu)' : r.grade != null ? 'Chưa đạt' : 'Chưa có điểm')),
            h('td', { className: 'text-end text-nowrap' },
              r.manual ? h('button', { className: 'btn btn-sm btn-outline-secondary py-0', onClick: () => override(r, { clear: true }) }, 'Bỏ')
                : h('button', { className: 'btn btn-sm btn-outline-secondary py-0', title: 'Công nhận hoặc miễn môn này cho sinh viên', onClick: () => override(r, { waive: true }) }, 'Miễn')))))
      )),
      audit.electiveShort.map(m => h('div', { key: m.id, className: 'small text-danger mb-1' }, h('i', { className: 'bi bi-exclamation-circle me-1' }),
        `Module tự chọn "${m.name}": thiếu ${m.shortage} TC (đạt ${m.offeredCredits}/${m.requiredCredits}).`)),
      h('div', { className: 'small text-muted mt-2' }, `Điểm lấy từ bảng điểm giáo viên đã nhập (đạt khi ≥ ${PASS_SCORE.toFixed(1)}). Môn chưa có điểm trong hệ thống: nhập điểm đối chiếu từ bảng điểm giấy, hoặc bấm "Miễn". Điểm đối chiếu thay cho điểm bảng điểm; nhớ bấm Lưu.`))

  const certBlock = h('div', null,
    GRAD_CERTS.map(c => h('div', { key: c.key, className: 'd-flex flex-wrap align-items-center gap-2 py-2 border-bottom small' },
      h('label', { className: 'form-check mb-0', style: { minWidth: 230 } },
        h('input', { type: 'checkbox', className: 'form-check-input', checked: !!draft.certs[c.key], onChange: e => set({ certs: { ...draft.certs, [c.key]: e.target.checked } }) }),
        h('span', { className: 'form-check-label' }, c.label)),
      !!base.certs?.[c.key] !== !!draft.certs[c.key] && h('span', { className: 'badge bg-warning-subtle text-warning' }, 'Đã chỉnh'),
      h('div', { className: 'ms-auto text-end' }, link(base.certEvidence?.[c.key], 'Xem minh chứng')))),
    h('div', { className: 'd-flex flex-wrap align-items-center gap-2 py-2 small' }, h('span', { className: 'fw-semibold' }, 'Minh chứng chung (bảng điểm, thư mục chứng chỉ):'), link(base.evidence)),
    (base.selfCheck || []).length > 0 && h('div', { className: 'small text-muted mt-1' }, 'Sinh viên tự kiểm tra: ',
      base.selfCheck.map(c => h('span', { key: c.label, className: 'me-2 text-nowrap' }, checkIcon(c.ok), ' ', c.label))))

  const history = [...(base.history || [])].reverse()

  return h('div', { className: 'modal show d-block', style: { backgroundColor: 'rgba(0,0,0,0.5)' } },
    h('div', { className: 'modal-dialog modal-xl modal-dialog-centered modal-dialog-scrollable' },
      h('div', { className: 'modal-content' },
        h('div', { className: 'modal-header' },
          h('div', { className: 'min-w-0' }, h('h5', { className: 'modal-title fw-bold text-truncate' }, `Phiếu xét tốt nghiệp – ${base.name}`),
            h('div', { className: 'small text-muted' }, `${base.studentId || ''} · nộp lúc ${fmtTime(base.submittedAt)}`)),
          h('button', { className: 'btn-close', 'aria-label': 'Đóng', onClick: onClose })),
        h('div', { className: 'modal-body bg-light' },
          msg && h('div', { className: `alert alert-${msg.type} small py-2` }, msg.text),
          section('person-lines-fill', 'Thông tin và số liệu (Đào tạo có thể chỉnh)', h(Frag, null,
            h('div', { className: 'row g-2' }, num('round', 'Đợt xét'), num('className', 'Lớp'), num('major', 'Ngành'), num('faculty', 'Khoa'), num('credits', 'Số TC tích lũy'), num('gpa', 'GPA (thang 4)')),
            h('div', { className: 'small text-muted mt-2' }, `Email: ${base.email || '—'} · SĐT: ${base.phone || '—'} · Khóa luận: ${base.thesisTitle || '—'}`),
            base.note && h('div', { className: 'small mt-1' }, h('strong', null, 'Ghi chú SV: '), base.note))),
          section('journal-check', 'Đối chiếu chương trình khung', curriculumBlock),
          section('patch-check', 'Chuẩn đầu ra và minh chứng', certBlock),
          section('bell', `Gửi nhắc sinh viên (${(base.notices || []).length} đã gửi)`, h(Frag, null,
            h('div', { className: 'd-flex flex-wrap gap-1 mb-2' }, NOTICE_TEMPLATES.map(t => h('button', { key: t.key, className: 'btn btn-sm btn-outline-secondary py-0', onClick: () => setNotice(n => ({ ...n, message: t.text })) }, t.label))),
            h('textarea', { className: 'form-control form-control-sm mb-2', rows: 2, maxLength: 600, 'aria-label': 'Nội dung nhắc', placeholder: 'Nội dung nhắc gửi sinh viên (hiện ở chuông thông báo và trang xét tốt nghiệp)', value: notice.message, onChange: e => setNotice(n => ({ ...n, message: e.target.value })) }),
            h('input', { className: 'form-control form-control-sm mb-2', type: 'url', 'aria-label': 'Link hướng dẫn', placeholder: 'Link hướng dẫn hoặc biểu mẫu (không bắt buộc, https://…)', value: notice.link, onChange: e => setNotice(n => ({ ...n, link: e.target.value })) }),
            h('button', { className: 'btn btn-sm btn-outline-primary', disabled: busy || !notice.message.trim() || (notice.link.trim() && !isEvidenceUrl(notice.link)), onClick: sendNotice }, h('i', { className: 'bi bi-send me-1' }), 'Gửi nhắc'),
            (base.notices || []).length > 0 && h('div', { className: 'mt-2' }, [...base.notices].reverse().slice(0, 5).map((n, i) => h('div', { key: i, className: 'small border-top py-1' },
              h('span', { className: 'text-muted' }, `${fmtTime(n.at)} · ${n.by || 'Phòng Đào tạo'}: `), n.message, n.link && h('span', null, ' ', link(n.link, 'Link')))))
          )),
          section('clipboard-check', 'Kết quả xét', h(Frag, null,
            h('select', { className: 'form-select form-select-sm mb-2', 'aria-label': 'Trạng thái', value: draft.status, onChange: e => set({ status: e.target.value }) },
              ['approved', 'needsFix', 'rejected', 'submitted'].map(k => h('option', { key: k, value: k }, GRAD_STATUS[k].label))),
            h('textarea', { className: 'form-control form-control-sm', rows: 3, 'aria-label': 'Ý kiến gửi sinh viên', placeholder: 'Ý kiến gửi sinh viên (bắt buộc khi yêu cầu bổ sung hoặc từ chối)', value: draft.review, onChange: e => set({ review: e.target.value }) }),
            base.reviewedAt && h('div', { className: 'small text-muted mt-1' }, `Lần duyệt gần nhất: ${fmtTime(base.reviewedAt)} bởi ${base.reviewedBy || 'Phòng Đào tạo'}`))),
          section('clock-history', `Lịch sử thay đổi (${history.length})`, history.length === 0 ? h('div', { className: 'small text-muted' }, 'Chưa có thay đổi nào được ghi.')
            : history.map((x, i) => h('div', { key: i, className: 'small border-bottom py-1' }, h('div', { className: 'text-muted' }, `${fmtTime(x.at)} · ${x.by || 'Phòng Đào tạo'}`),
                h('ul', { className: 'mb-0 ps-3' }, (x.changes || []).map((c, j) => h('li', { key: j }, c))))))
        ),
        h('div', { className: 'modal-footer flex-wrap' },
          h('span', { className: 'small text-danger me-auto' }, needReview ? 'Cần nhập ý kiến cho trạng thái này.' : badNum || ''),
          h('button', { className: 'btn btn-outline-secondary', onClick: refresh, disabled: busy, title: 'Nạp lại phiếu và bảng điểm mới nhất, bỏ chỉnh sửa chưa lưu' }, h('i', { className: 'bi bi-arrow-clockwise me-1' }), 'Làm mới dữ liệu'),
          h('button', { className: 'btn btn-secondary', onClick: onClose }, 'Đóng'),
          h('button', { className: 'btn btn-primary', disabled: busy || needReview || !!badNum, onClick: save }, busy ? 'Đang lưu…' : 'Lưu'))
      )
    )
  )
}
