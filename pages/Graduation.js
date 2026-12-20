// pages/Graduation.js – Phiếu đăng ký xét tốt nghiệp
//   Sinh viên: điền và nộp phiếu, xem điều kiện tự kiểm tra (GPA, tín chỉ, học phí, chứng chỉ), theo dõi kết quả duyệt
//   Phòng Đào tạo / Admin: xem danh sách phiếu, mở chi tiết (đối chiếu chương trình khung, minh chứng, chỉnh sửa, lịch sử), duyệt / yêu cầu bổ sung / từ chối, xuất CSV
import ContactButton from '../components/ContactButton.js'
import { getDocument, setDocument, listDocuments, deleteDocument, errorText } from '../utils/store.js'
import { tuitionSummary, DEFAULT_FINANCE_CONFIG } from '../utils/tuition.js'
import { GRAD_STATUS, GRAD_CERTS } from '../utils/constants.js'
import { isHttpUrl, toCSV } from '../utils/sanitize.js'
import { uploadGraduationFile } from '../utils/firebase.js'
import { studentTodo, isEvidenceUrl, isGradFile } from '../utils/graduationAudit.js'
import GraduationDetail from '../components/GraduationDetail.js'
import { matchesText } from '../utils/adminFilter.js'
import { applySort, GRAD_SORTS } from '../utils/sortList.js'
import SortControl, { useSort } from '../components/SortControl.js'
import { useTranscript } from './Transcript.js'

const { useState, useEffect, createElement: h } = window.React
const Frag = window.React.Fragment
const MIN_GPA = 2.0   // điều kiện GPA tích lũy tối thiểu (thang 4) – theo quy chế đào tạo tín chỉ

const statusBadge = (st) => {
  const s = GRAD_STATUS[st] || GRAD_STATUS.submitted
  return h('span', { className: 'badge', style: { background: s.color + '22', color: s.color } }, h('i', { className: `bi bi-${s.icon} me-1` }), s.label)
}
const fmt = (iso) => iso ? new Date(iso).toLocaleDateString('vi-VN') : '—'

// Kiểm tra điều kiện (mang tính tự kiểm tra; Phòng Đào tạo xác nhận khi duyệt)
function checks(form, ctx) {
  const gpa = Number(String(form.gpa || '').replace(',', '.'))
  return [
    { label: `GPA tích lũy ≥ ${MIN_GPA.toFixed(2)}`, ok: !isNaN(gpa) && gpa >= MIN_GPA, detail: form.gpa ? `GPA khai: ${form.gpa}` : 'Chưa khai GPA' },
    { label: `Tích lũy đủ ${ctx.requiredCredits || '…'} tín chỉ theo CTĐT`, ok: ctx.requiredCredits ? Number(form.credits) >= ctx.requiredCredits : null,
      detail: ctx.requiredCredits ? `Khai ${form.credits || 0}/${ctx.requiredCredits} TC` : 'Chưa có CTĐT để đối chiếu' },
    { label: 'Không còn nợ học phí', ok: ctx.debt == null ? null : ctx.debt === 0, detail: ctx.debt == null ? 'Chưa có dữ liệu học phí' : ctx.debt === 0 ? 'Đã hoàn thành' : `Còn nợ ${ctx.debt.toLocaleString('vi-VN')} đ` },
    ...GRAD_CERTS.map(c => ({ label: c.label, ok: !!form.certs?.[c.key], detail: form.certs?.[c.key] ? 'Đã có' : 'Chưa có' })),
  ]
}

const checkIcon = (ok) => ok === true ? h('i', { className: 'bi bi-check-circle-fill text-success' })
  : ok === false ? h('i', { className: 'bi bi-x-circle-fill text-danger' }) : h('i', { className: 'bi bi-dash-circle text-muted' })

// ═════════════ Sinh viên ═════════════
const MAX_EVIDENCE_BYTES = 3 * 1024 * 1024          // file nhẹ; nặng hơn thì gửi đường link

// Một ô minh chứng: dán link hoặc tải file PDF/ảnh nhẹ lên máy chủ (chỉ bạn, Phòng Đào tạo và Admin mở được)
function EvidenceInput({ label, value, disabled, onChange }) {
  const [busy, setBusy] = useState(false)
  const [err, setErr]   = useState(null)
  const pick = async (e) => {
    const file = e.target.files?.[0]; e.target.value = ''
    if (!file) return
    setErr(null)
    if (file.size > MAX_EVIDENCE_BYTES) { setErr('File quá nặng (tối đa 3 MB). Hãy gửi đường link thay cho file.'); return }
    setBusy(true)
    try { const r = await uploadGraduationFile(file); onChange(r.url) } catch (ex) { setErr(ex.message) }
    setBusy(false)
  }
  const attached = isGradFile(value)
  return h('div', null,
    h('div', { className: 'd-flex flex-wrap gap-2 align-items-center' },
      attached
        ? h('span', { className: 'small' }, h('i', { className: 'bi bi-paperclip me-1' }), h('a', { href: value, target: '_blank', rel: 'noopener noreferrer' }, 'File đã tải lên'),
            !disabled && h('button', { className: 'btn btn-sm btn-link text-danger py-0', onClick: () => onChange('') }, 'Gỡ'))
        : h('input', { type: 'url', className: 'form-control form-control-sm', style: { maxWidth: 360, flex: '1 1 200px' }, disabled, 'aria-label': 'Link minh chứng ' + label,
            placeholder: 'Dán link (https://…)', value: value || '', onChange: e => onChange(e.target.value) }),
      !attached && !disabled && h('label', { className: `btn btn-sm btn-outline-secondary mb-0${busy ? ' disabled' : ''}` },
        busy ? h('span', { className: 'spinner-border spinner-border-sm me-1' }) : h('i', { className: 'bi bi-upload me-1' }), 'Tải file',
        h('input', { type: 'file', hidden: true, accept: '.pdf,.jpg,.jpeg,.png', disabled: busy, onChange: pick }))),
    err && h('div', { className: 'small text-danger mt-1' }, err))
}

// Liên hệ người có thẩm quyền: trang này nhắc nhở và dẫn đường; việc học bổ sung, đối chiếu điểm do Phòng Đào tạo xử lý
function SupportBlock({ onNavigate }) {
  const go = (page, icon, label) => h('button', { key: page, className: 'btn btn-sm btn-outline-primary', onClick: () => onNavigate?.(page) }, h('i', { className: `bi bi-${icon} me-1` }), label)
  return h('div', { className: 'card border-0 shadow-sm mb-3' }, h('div', { className: 'card-body' },
    h('div', { className: 'fw-bold mb-1' }, h('i', { className: 'bi bi-headset me-2 text-primary' }), 'Cần hỗ trợ? Liên hệ đúng nơi'),
    h('ul', { className: 'small mb-2 ps-3' },
      h('li', null, h('strong', null, 'Học bổ sung, thiếu tín chỉ, đối chiếu điểm, chuẩn đầu ra: '), 'Phòng Đào tạo (nhắn bằng nút bên dưới, hoặc đến phòng trong giờ hành chính).'),
      h('li', null, h('strong', null, 'Học phí, công nợ: '), 'Phòng Tài chính.'),
      h('li', null, h('strong', null, 'Tài khoản, hồ sơ sai thông tin: '), 'Quản trị viên (Admin) qua trang Liên hệ.'),
      h('li', null, 'Biểu mẫu, hướng dẫn thủ tục: xem mục Biểu mẫu và mục Tin tức và Thông báo.')),
    h('div', { className: 'd-flex flex-wrap gap-2' }, [['training', 'Nhắn Phòng Đào tạo'], ['finance', 'Nhắn Phòng Tài chính'], ['admin', 'Nhắn Admin']].map(([to, label]) =>
      h(ContactButton, { key: to, role: 'student', to, label, text: 'Về xét tốt nghiệp: ' })), go('forms', 'file-earmark-ruled', 'Biểu mẫu'), go('tuition', 'cash-coin', 'Học phí'), go('news', 'newspaper', 'Tin tức'))))
}

// Dòng nhắc dưới ô tín chỉ/GPA: số liệu theo Bảng điểm, đỏ khi số khai trong phiếu lệch
function TranscriptHint({ transcript: t, form, onNavigate }) {
  const off = Number(form.credits) !== t.earnedCredits || (t.gpa != null && String(form.gpa).replace(',', '.') !== t.gpa)
  return h('div', { className: 'col-12 small ' + (off ? 'text-danger' : 'text-muted') },
    h('i', { className: 'bi bi-card-checklist me-1' }),
    `Theo Bảng điểm: ${t.earnedCredits} TC tích lũy, GPA ${t.gpa ?? '—'}`,
    t.failed.length ? ` · chưa đạt: ${t.failed.join(', ')}` : '',
    off ? ' – số khai trong phiếu đang lệch bảng điểm.' : '.',
    onNavigate && h('button', { type: 'button', className: 'btn btn-link btn-sm p-0 ms-2 align-baseline', onClick: () => onNavigate('transcript') }, 'Xem bảng điểm'))
}

function StudentGraduation({ user, profile, subjects, onNavigate }) {
  const uid = user.uid || user.id
  const [app, setApp]   = useState(undefined)
  const [form, setForm] = useState(null)
  const [ctx, setCtx]   = useState({})
  const [msg, setMsg]   = useState(null)
  const [busy, setBusy] = useState(false)
  // Số liệu từ bảng điểm: điền sẵn vào phiếu mới và nhắc khi số khai lệch bảng điểm
  const { transcript } = useTranscript(user, subjects, user.subjectIds || [])
  useEffect(() => {
    if (!transcript || app !== null) return
    setForm(f => f && ({ ...f, credits: f.credits === '' ? transcript.earnedCredits : f.credits,
      gpa: (f.gpa === '' || f.gpa === (profile?.gpa || '')) && transcript.gpa ? transcript.gpa : f.gpa }))
  }, [transcript, app])   // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    (async () => {
      try {
        const a = await getDocument('graduationApps', uid)
        setApp(a)
        setForm(a ? { ...a, certs: { ...(a.certs || {}) } } : {
          name: profile?.name || user.name || '', studentId: profile?.studentId || '', className: profile?.className || '',
          major: profile?.major || '', faculty: profile?.faculty || '', email: profile?.email || '', phone: profile?.phone || '',
          gpa: profile?.gpa || '', credits: '', round: '', thesisTitle: '', certs: {}, evidence: '', note: '', pledge: false,
        })
        // Đối chiếu: tổng TC của CTĐT (khớp ngành nếu có) và công nợ học phí
        const programs = await listDocuments('curriculum').catch(() => [])
        const prog = programs.find(p => p.major && profile?.major && p.major.toLowerCase() === profile.major.toLowerCase()) || programs[0]
        const cfg = { ...DEFAULT_FINANCE_CONFIG, ...((await getDocument('financeConfig', 'current').catch(() => null)) || {}) }
        const acc = (await getDocument('tuition', uid).catch(() => null)) || {}
        const sum = tuitionSummary(user, subjects, cfg, acc)
        setCtx({ requiredCredits: Number(prog?.totalCredits) || 0, programName: prog?.name, debt: sum.status === 'unset' ? null : sum.debt })
      } catch (e) { setMsg({ type: 'danger', text: errorText(e) }) }
    })()
  // eslint-disable-next-line react-hooks/exhaustive-deps -- nạp phiếu một lần theo uid; chạy lại sẽ ghi đè nội dung đang nhập
  }, [uid])

  if (app === undefined || !form) return h('div', { className: 'text-center py-5' }, h('div', { className: 'spinner-border text-primary' }))

  const locked = app && !['submitted', 'needsFix'].includes(app.status)
  const set = (patch) => setForm(f => ({ ...f, ...patch }))
  const errs = []
  if (!form.name?.trim()) errs.push('Họ tên')
  if (!form.studentId?.trim()) errs.push('Mã số sinh viên')
  if (!form.className?.trim()) errs.push('Lớp')
  if (!form.round?.trim()) errs.push('Đợt xét')
  if (!(Number(form.credits) > 0)) errs.push('Số tín chỉ tích lũy')
  if (form.gpa === '' || isNaN(Number(String(form.gpa).replace(',', '.')))) errs.push('GPA tích lũy')
  if (form.evidence?.trim() && !isHttpUrl(form.evidence)) errs.push('Link minh chứng (phải bắt đầu bằng http:// hoặc https://)')
  GRAD_CERTS.forEach(c => { const u = form.certEvidence?.[c.key]; if (u?.trim() && !isEvidenceUrl(u)) errs.push(`Link minh chứng ${c.label} (phải bắt đầu bằng http:// hoặc https://)`) })
  if (!form.pledge) errs.push('Cam kết')
  const list = checks(form, ctx)
  const todo = studentTodo(form, app, ctx, GRAD_CERTS, MIN_GPA)

  const submit = async () => {
    setBusy(true); setMsg(null)
    const { review, reviewedBy, reviewedAt, history, waived, id, profileFields, ...rest } = form       // các trường này do Phòng Đào tạo, máy chủ quản lý
    rest.certEvidence = Object.fromEntries(Object.entries(rest.certEvidence || {}).map(([k, v]) => [k, String(v || '').trim()]).filter(([, v]) => v))
    const data = { ...rest, gpa: String(form.gpa).replace(',', '.'), credits: Number(form.credits), status: 'submitted',
      selfCheck: list.map(c => ({ label: c.label, ok: c.ok })), submittedAt: new Date().toISOString(), uid }
    try {
      await setDocument('graduationApps', uid, data, true)
      const a = await getDocument('graduationApps', uid); setApp(a); setForm({ ...a, certs: { ...(a.certs || {}) } })
      setMsg({ type: 'success', text: app ? 'Đã nộp lại phiếu.' : 'Đã nộp phiếu đăng ký xét tốt nghiệp.' })
    } catch (e) { setMsg({ type: 'danger', text: errorText(e) }) }
    setBusy(false)
  }
  const withdraw = async () => {
    if (!confirm('Rút phiếu đăng ký xét tốt nghiệp?')) return
    try { await deleteDocument('graduationApps', uid); setApp(null); setMsg({ type: 'success', text: 'Đã rút phiếu.' }) }
    catch (e) { setMsg({ type: 'danger', text: errorText(e) }) }
  }

  // Họ tên, lớp, ngành đã có trong hồ sơ thì phiếu lấy theo hồ sơ (máy chủ điền), không sửa tại đây
  const fromProfile = (key) => ['name', 'className', 'major'].includes(key) && (form.profileFields?.includes(key) || (!app && !!profile?.[key]))

  const field = (key, label, props = {}) => h('div', { className: props.col || 'col-12 col-md-6' },
    h('label', { className: 'form-label small fw-semibold', htmlFor: 'grad-' + key }, label),
    h('input', { id: 'grad-' + key, className: 'form-control form-control-sm', value: form[key] ?? '', disabled: locked || fromProfile(key), onChange: e => set({ [key]: e.target.value }), ...props.input }),
    !locked && fromProfile(key) && h('div', { className: 'form-text small' }, 'Theo hồ sơ sinh viên; sai thì liên hệ Admin.'))

  return h(Frag, null,
    msg && h('div', { className: `alert alert-${msg.type} small py-2` }, msg.text),
    app && h('div', { className: 'card border-0 shadow-sm mb-3' }, h('div', { className: 'card-body d-flex flex-wrap justify-content-between align-items-center gap-2' },
      h('div', null, h('div', { className: 'fw-semibold' }, 'Trạng thái phiếu: ', statusBadge(app.status)),
        h('div', { className: 'small text-muted' }, `Nộp lúc ${fmt(app.submittedAt)}`, app.reviewedAt && ` · Duyệt lúc ${fmt(app.reviewedAt)} bởi ${app.reviewedBy || 'Phòng Đào tạo'}`),
        app.review && h('div', { className: 'small mt-1' }, h('i', { className: 'bi bi-chat-left-text me-1' }), h('strong', null, 'Ý kiến Phòng Đào tạo: '), app.review)),
      h('div', { className: 'd-flex gap-2' },
        h('button', { className: 'btn btn-sm btn-outline-secondary', onClick: () => window.print() }, h('i', { className: 'bi bi-printer me-1' }), 'In phiếu'),
        app.status === 'submitted' && h('button', { className: 'btn btn-sm btn-outline-danger', onClick: withdraw }, 'Rút phiếu')))),

    // ── Thông báo của Phòng Đào tạo, việc cần bổ sung, nơi đính kèm minh chứng ──
    (app?.notices || []).length > 0 && h('div', { className: 'card border-0 shadow-sm mb-3 border-start border-warning border-3' }, h('div', { className: 'card-body' },
      h('div', { className: 'fw-bold mb-2' }, h('i', { className: 'bi bi-bell-fill me-2 text-warning' }), 'Nhắc từ Phòng Đào tạo'),
      [...app.notices].reverse().slice(0, 5).map((n, i) => h('div', { key: i, className: 'small py-1 border-top' },
        h('div', { className: 'text-muted' }, `${fmt(n.at)} · ${n.by || 'Phòng Đào tạo'}`), h('div', null, n.message),
        isHttpUrl(n.link) && h('a', { href: n.link.trim(), target: '_blank', rel: 'noopener noreferrer' }, h('i', { className: 'bi bi-box-arrow-up-right me-1' }), 'Xem hướng dẫn'))))),

    h('div', { className: 'card border-0 shadow-sm mb-3' }, h('div', { className: 'card-body' },
      h('div', { className: 'fw-bold mb-2' }, h('i', { className: 'bi bi-exclamation-diamond me-2 text-warning' }), `Việc cần bổ sung${todo.length ? ` (${todo.length})` : ''}`),
      todo.length === 0
        ? h('div', { className: 'small text-success' }, h('i', { className: 'bi bi-check-circle me-1' }), 'Phiếu của bạn đã đủ thông tin. Phòng Đào tạo sẽ xác nhận khi duyệt.')
        : todo.map(t => h('div', { key: t.key, className: 'd-flex gap-2 py-2 border-top small' },
            h('i', { className: `bi bi-${t.level === 'danger' ? 'x-circle-fill text-danger' : t.level === 'warning' ? 'exclamation-triangle-fill text-warning' : 'info-circle-fill text-info'} flex-shrink-0` }),
            h('div', { className: 'min-w-0' }, h('div', { className: 'fw-semibold' }, t.title), h('div', { className: 'text-muted' }, t.detail),
              t.fix?.kind === 'cert' && h('div', { className: 'text-primary' }, h('i', { className: 'bi bi-arrow-down me-1' }), 'Đính kèm ở mục "Minh chứng chuẩn đầu ra" bên dưới'),
              t.fix?.kind === 'page' && h('button', { className: 'btn btn-sm btn-link p-0', onClick: () => onNavigate?.(t.fix.page) }, t.fix.label),
              t.fix?.kind === 'contact' && h('button', { className: 'btn btn-sm btn-link p-0', onClick: () => onNavigate?.('contact') }, t.fix.label)))),
      h('div', { className: 'fw-semibold small mt-3 mb-1' }, 'Minh chứng chuẩn đầu ra'),
      h('div', { className: 'small text-muted mb-2' }, 'Dán link hoặc tải file nhẹ (PDF/ảnh, tối đa 3 MB). File nặng hơn thì gửi đường link. Chỉ bạn, Phòng Đào tạo và Admin mở được file đã tải.'),
      GRAD_CERTS.map(c => h('div', { key: c.key, className: 'py-2 border-top' },
        h('div', { className: 'small fw-semibold mb-1' }, checkIcon(form.certs?.[c.key] ? true : null), ' ', c.label,
          !form.certs?.[c.key] && !locked && h('button', { className: 'btn btn-sm btn-link py-0', onClick: () => set({ certs: { ...form.certs, [c.key]: true } }) }, 'Tôi đã có chứng chỉ này')),
        h(EvidenceInput, { label: c.label, value: form.certEvidence?.[c.key] || '', disabled: locked, onChange: v => set({ certEvidence: { ...(form.certEvidence || {}), [c.key]: v } }) }))),
      !locked && app && h('div', { className: 'd-flex flex-wrap align-items-center gap-2 mt-3' },
        h('button', { className: 'btn btn-sm btn-primary', disabled: busy || errs.length > 0, onClick: submit }, h('i', { className: 'bi bi-send me-1' }), 'Gửi bổ sung (nộp lại phiếu)'),
        errs.length > 0 && h('span', { className: 'small text-danger' }, `Còn thiếu: ${errs.join(', ')}`)))),

    h(SupportBlock, { onNavigate }),

    h('div', { className: 'row g-3' },
      h('div', { className: 'col-12 col-lg-8' },
        h('div', { className: 'card border-0 shadow-sm grad-form' },
          h('div', { className: 'card-header bg-transparent border-0 pt-3 px-4 text-center' },
            h('div', { className: 'fw-bold' }, 'PHIẾU ĐĂNG KÝ XÉT TỐT NGHIỆP'),
            locked && h('div', { className: 'small text-muted' }, 'Phiếu đã được xử lý, không sửa được nữa.')),
          h('div', { className: 'card-body px-4' },
            h('div', { className: 'row g-3' },
              field('name', 'Họ và tên *'), field('studentId', 'Mã số sinh viên *', { col: 'col-6 col-md-3' }), field('className', 'Lớp *', { col: 'col-6 col-md-3' }),
              field('major', 'Ngành'), field('faculty', 'Khoa'),
              field('email', 'Email', { input: { type: 'email' } }), field('phone', 'Số điện thoại'),
              field('round', 'Đăng ký xét đợt *', { col: 'col-12 col-md-4', input: { placeholder: 'VD: Đợt 1 năm 2027' } }),
              field('credits', 'Số TC tích lũy *', { col: 'col-6 col-md-4', input: { type: 'number', min: 0 } }),
              field('gpa', 'GPA tích lũy (thang 4) *', { col: 'col-6 col-md-4', input: { placeholder: 'VD: 3.20' } }),
              transcript && h(TranscriptHint, { transcript, form, onNavigate }),
              field('thesisTitle', 'Tên khóa luận / đồ án tốt nghiệp (nếu có)', { col: 'col-12' }),
              h('div', { className: 'col-12' }, h('label', { className: 'form-label small fw-semibold' }, 'Chứng chỉ / chuẩn đầu ra đã có'),
                h('div', { className: 'd-flex flex-wrap gap-3' }, GRAD_CERTS.map(c => h('label', { key: c.key, className: 'form-check small mb-0' },
                  h('input', { type: 'checkbox', className: 'form-check-input', disabled: locked, checked: !!form.certs?.[c.key], onChange: e => set({ certs: { ...form.certs, [c.key]: e.target.checked } }) }),
                  h('span', { className: 'form-check-label' }, c.label))))),
              field('evidence', 'Link minh chứng (thư mục chứng chỉ, bảng điểm)', { col: 'col-12', input: { type: 'url', placeholder: 'https://…' } }),
              h('div', { className: 'col-12' }, h('label', { className: 'form-label small fw-semibold' }, 'Ghi chú'),
                h('textarea', { className: 'form-control form-control-sm', rows: 2, disabled: locked, value: form.note || '', onChange: e => set({ note: e.target.value }) })),
              h('div', { className: 'col-12' }, h('label', { className: 'form-check small' },
                h('input', { type: 'checkbox', className: 'form-check-input', disabled: locked, checked: !!form.pledge, onChange: e => set({ pledge: e.target.checked }) }),
                h('span', { className: 'form-check-label' }, 'Tôi cam đoan các thông tin khai trên là đúng sự thật và chịu trách nhiệm trước nhà trường. *')))
            ),
            !locked && h('div', { className: 'd-flex justify-content-between align-items-center mt-3 flex-wrap gap-2' },
              h('span', { className: 'small text-danger' }, errs.length ? `Còn thiếu: ${errs.join(', ')}` : ''),
              h('button', { className: 'btn btn-primary', disabled: busy || errs.length > 0, onClick: submit },
                h('i', { className: 'bi bi-send me-1' }), app ? 'Nộp lại phiếu' : 'Nộp phiếu'))
          )
        )
      ),
      h('div', { className: 'col-12 col-lg-4' },
        h('div', { className: 'card border-0 shadow-sm' },
          h('div', { className: 'card-header bg-transparent border-0 pt-3 px-4 fw-bold' }, h('i', { className: 'bi bi-list-check me-2 text-primary' }), 'Tự kiểm tra điều kiện'),
          h('div', { className: 'card-body pt-0 px-4' },
            list.map(c => h('div', { key: c.label, className: 'd-flex gap-2 py-2 border-bottom small' }, checkIcon(c.ok),
              h('div', null, h('div', { className: 'fw-semibold' }, c.label), h('div', { className: 'text-muted' }, c.detail)))),
            ctx.programName && h('div', { className: 'small text-muted mt-2' }, `Đối chiếu CTĐT: ${ctx.programName}`),
            h('div', { className: 'small text-muted mt-2' }, 'Kết quả chỉ để tham khảo; Phòng Đào tạo xác nhận khi duyệt phiếu.'))
        )
      )
    )
  )
}

// ═════════════ Phòng Đào tạo ═════════════
function TrainingGraduation({ user, subjects }) {
  const [apps, setApps]     = useState(null)
  const [filter, setFilter] = useState('all')
  const [open, setOpen]     = useState(null)
  const [q, setQ]           = useState('')
  const [msg, setMsg]       = useState(null)
  const sort = useSort('xet-tot-nghiep', GRAD_SORTS, 'submitted')
  const load = async () => { try { setApps(await listDocuments('graduationApps')) } catch (e) { setMsg({ type: 'danger', text: errorText(e) }); setApps([]) } }
  useEffect(() => { load() }, [])

  const saved = (text) => { setOpen(null); setMsg({ type: 'success', text }); load() }
  // Xuất đúng các phiếu đang xem (theo bộ lọc trạng thái, ô tìm) và theo thứ tự đang sắp
  const exportCSV = (shown) => {
    const rows = [['MSSV', 'Họ tên', 'Lớp', 'Ngành', 'Đợt', 'TC', 'GPA', 'Trạng thái', 'Ý kiến'],
      ...shown.map(a => [a.studentId, a.name, a.className, a.major, a.round, a.credits, a.gpa, GRAD_STATUS[a.status]?.label, a.review || ''])]
    const csv = toCSV(rows)
    const el = document.createElement('a'); el.href = URL.createObjectURL(new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' })); el.download = 'xet-tot-nghiep.csv'; el.click()
  }

  if (!apps) return h('div', { className: 'text-center py-5' }, h('div', { className: 'spinner-border text-primary' }))
  const shown = applySort(apps.filter(a => (filter === 'all' || a.status === filter) && matchesText([a.name, a.studentId, a.className, a.major, a.round], q)), GRAD_SORTS, sort.key, sort.dir)
  const count = (k) => apps.filter(a => a.status === k).length

  return h(Frag, null,
    msg && h('div', { className: `alert alert-${msg.type} small py-2` }, msg.text),
    h('div', { className: 'd-flex flex-wrap gap-2 mb-3' },
      h('button', { className: `btn btn-sm ${filter === 'all' ? 'btn-primary' : 'btn-outline-primary'}`, onClick: () => setFilter('all') }, `Tất cả (${apps.length})`),
      Object.entries(GRAD_STATUS).map(([k, s]) => h('button', { key: k, className: `btn btn-sm ${filter === k ? 'btn-primary' : 'btn-outline-primary'}`, onClick: () => setFilter(k) }, `${s.label} (${count(k)})`)),
      h('input', { className: 'form-control form-control-sm ms-auto', style: { maxWidth: 220 }, type: 'search', 'aria-label': 'Tìm phiếu', placeholder: 'Tìm tên, MSSV, lớp…', value: q, onChange: e => setQ(e.target.value) }),
      h(SortControl, { options: GRAD_SORTS, value: sort.key, dir: sort.dir, onChange: k => sort.set(k), onToggle: () => sort.toggle() }),
      h('button', { className: 'btn btn-sm btn-outline-secondary', disabled: !shown.length, onClick: () => exportCSV(shown) }, h('i', { className: 'bi bi-download me-1' }), 'Xuất CSV (đã lọc)')),
    h('div', { className: 'card border-0 shadow-sm' }, h('div', { className: 'table-responsive' },
      h('table', { className: 'table table-hover align-middle mb-0 report-table' },
        h('thead', null, h('tr', null, ['Sinh viên', 'Lớp', 'Đợt', 'TC', 'GPA', 'Tự kiểm tra', 'Trạng thái', ''].map(t => h('th', { key: t }, t)))),
        h('tbody', null,
          shown.length === 0 && h('tr', null, h('td', { colSpan: 8, className: 'text-center text-muted py-4' }, 'Chưa có phiếu nào.')),
          shown.map(a => {
            const fails = (a.selfCheck || []).filter(c => c.ok === false).length
            return h('tr', { key: a.id },
              h('td', null, h('div', { className: 'fw-semibold' }, a.name), h('div', { className: 'small text-muted' }, a.studentId)),
              h('td', null, a.className), h('td', null, a.round), h('td', null, a.credits), h('td', null, a.gpa),
              h('td', null, fails ? h('span', { className: 'text-danger small' }, `${fails} điều kiện chưa đạt`) : h('span', { className: 'text-success small' }, 'Đạt')),
              h('td', null, statusBadge(a.status)),
              h('td', { className: 'text-end' }, h('button', { className: 'btn btn-sm btn-outline-primary', onClick: () => setOpen(a) }, 'Chi tiết & duyệt')))
          }))
      ))),
    open && h(GraduationDetail, { app: open, user, subjects, onSaved: saved, onClose: () => setOpen(null) })
  )
}

export default function Graduation({ user, profile, subjects = [], onNavigate }) {
  const staff = user.role === 'training' || user.role === 'admin'
  return h('div', { className: 'container-fluid py-4' },
    h('div', { className: 'mb-4' },
      h('h4', { className: 'fw-bold mb-1' }, h('i', { className: 'bi bi-mortarboard me-2', style: { color: '#6f42c1' } }), staff ? 'Duyệt phiếu xét tốt nghiệp' : 'Đăng ký xét tốt nghiệp'),
      h('small', { className: 'text-muted' }, staff ? 'Phiếu sinh viên nộp, kèm kết quả tự kiểm tra điều kiện.' : 'Điền phiếu, tự kiểm tra điều kiện và theo dõi kết quả xét của Phòng Đào tạo.')),
    staff ? h(TrainingGraduation, { user, subjects }) : h(StudentGraduation, { user, profile, subjects, onNavigate })
  )
}
