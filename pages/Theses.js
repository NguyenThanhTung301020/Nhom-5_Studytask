// pages/Theses.js – Trang công bố khóa luận tốt nghiệp
//   Mọi người: tra cứu khóa luận đã công bố (tìm kiếm, lọc theo năm / ngành), xem tóm tắt, mở toàn văn
//   Phòng Đào tạo / Admin: công bố, sửa, gỡ khóa luận (theses/{id}); gắn với tài khoản sinh viên, giảng viên hướng dẫn và tệp minh chứng
//   Tệp minh chứng: chỉ Đào tạo, Admin, sinh viên thực hiện và giảng viên hướng dẫn mở được (máy chủ kiểm tra khi tải lên, tải về)
import { setDocument, listDocuments, deleteDocument, errorText } from '../utils/store.js'
import { uploadFile } from '../utils/firebase.js'
import ConfirmModal from '../components/ConfirmModal.jsx'
import { MAX_MEMBERS, thesisMembers, isThesisMember, memberFields } from '../utils/theses.js'

const { useState, useEffect, createElement: h } = window.React
const EMPTY = { title: '', studentName: '', studentId: '', advisor: '', major: '', year: new Date().getFullYear(), defenseDate: '',
                council: '', score: '', abstract: '', keywords: '', fileUrl: '', studentUid: '', advisorUid: '', evidence: [] }
const MAX_FILES = 5                                   // khớp THESIS_FILES_MAX, MAX_THESIS_FILE của máy chủ
const MAX_SIZE = 10 * 1024 * 1024
const idOf = (u) => u.uid || u.id
const studentLabel = (u) => `${u.studentId || u.username} – ${u.name}`
const byName = (a, b) => String(a.name || '').localeCompare(String(b.name || ''), 'vi')

function ThesisModal({ item, students, teachers, onSave, onClose }) {
  const [f, setF] = useState(item ? { ...EMPTY, ...item, keywords: (item.keywords || []).join(', ') } : EMPTY)
  // Mỗi ô là một sinh viên của đề tài: chữ đang gõ và uid tài khoản đã khớp (rỗng = chưa chọn)
  const [rows, setRows] = useState(() => {
    const list = thesisMembers(item || {}).map(m => {
      const u = students.find(s => idOf(s) === m.uid)
      return { uid: u ? m.uid : '', text: u ? studentLabel(u) : `${m.studentId || ''} – ${m.name}` }
    })
    return list.length ? list : [{ uid: '', text: '' }]
  })
  const [busy, setBusy] = useState(false)
  const [fileErr, setFileErr] = useState('')
  const chooseStudent = (i, text) => {
    const u = students.find(s => studentLabel(s) === text)
    setRows(list => list.map((r, n) => n === i ? { text, uid: u ? idOf(u) : '' } : r))
    if (u && i === 0 && u.major) setF(x => ({ ...x, major: u.major }))
  }
  const members = rows.map(r => students.find(s => idOf(s) === r.uid)).filter(Boolean)
    .map(u => ({ uid: idOf(u), studentId: u.studentId || '', name: u.name || '' }))
  const duplicated = new Set(members.map(m => m.uid)).size !== members.length
  const membersOk = members.length === rows.length && !duplicated
  const chooseAdvisor = (uid) => {
    const u = teachers.find(s => idOf(s) === uid)
    setF(x => ({ ...x, advisorUid: uid, advisor: u ? u.name || '' : x.advisor }))
  }
  const addFiles = async (e) => {
    const files = [...e.target.files]; e.target.value = ''
    setFileErr('')
    if (f.evidence.length + files.length > MAX_FILES) return setFileErr(`Tối đa ${MAX_FILES} tệp.`)
    if (files.some(x => x.size > MAX_SIZE)) return setFileErr('Mỗi tệp tối đa 10 MB.')
    setBusy(true)
    try {
      for (const file of files) {
        const r = await uploadFile(file, undefined, 'thesis')
        setF(x => ({ ...x, evidence: [...x.evidence, { url: r.url, name: r.name, size: r.size }] }))
      }
    } catch (err) { setFileErr(err.message) }
    setBusy(false)
  }
  const urlOk = !f.fileUrl || /^https?:\/\//i.test(f.fileUrl)
  const scoreOk = f.score === '' || (Number(f.score) >= 0 && Number(f.score) <= 10)
  const valid = f.title.trim() && membersOk && f.advisorUid && Number(f.year) > 2000 && urlOk && scoreOk && !busy
  const inp = (k, label, col = 'col-12 col-md-6', props = {}) => h('div', { className: col },
    h('label', { className: 'form-label small fw-semibold' }, label),
    h('input', { className: 'form-control form-control-sm', value: f[k], onChange: e => setF({ ...f, [k]: e.target.value }), ...props }))
  return h('div', { className: 'modal show d-block', style: { backgroundColor: 'rgba(0,0,0,0.5)' } },
    h('div', { className: 'modal-dialog modal-lg modal-dialog-centered modal-dialog-scrollable' },
      h('div', { className: 'modal-content' },
        h('div', { className: 'modal-header' }, h('h5', { className: 'modal-title fw-bold' }, item ? 'Sửa khóa luận' : 'Công bố khóa luận'), h('button', { className: 'btn-close', onClick: onClose })),
        h('div', { className: 'modal-body' }, h('div', { className: 'row g-3' },
          inp('title', 'Tên khóa luận *', 'col-12'),
          h('div', { className: 'col-12 col-md-6' }, h('label', { className: 'form-label small fw-semibold', htmlFor: 'th-sv' }, `Sinh viên thực hiện * (tối đa ${MAX_MEMBERS})`),
            rows.map((r, i) => h('div', { key: i, className: 'd-flex gap-1 mb-1' },
              h('input', { id: i ? `th-sv-${i + 1}` : 'th-sv', className: 'form-control form-control-sm', list: 'th-sv-list', value: r.text, autoComplete: 'off',
                'aria-label': `Sinh viên ${i + 1}`, placeholder: 'Gõ MSSV hoặc họ tên rồi chọn', onChange: e => chooseStudent(i, e.target.value) }),
              rows.length > 1 && h('button', { type: 'button', className: 'btn btn-outline-danger btn-sm', 'aria-label': `Bỏ sinh viên ${i + 1}`,
                onClick: () => setRows(list => list.filter((_, n) => n !== i)) }, h('i', { className: 'bi bi-x-lg' })))),
            h('datalist', { id: 'th-sv-list' }, students.map(u => h('option', { key: idOf(u), value: studentLabel(u) }))),
            rows.length < MAX_MEMBERS && h('button', { type: 'button', className: 'btn btn-link btn-sm p-0', onClick: () => setRows(list => [...list, { uid: '', text: '' }]) }, '+ Thêm sinh viên'),
            !membersOk && h('div', { className: 'form-text text-danger' }, duplicated ? 'Một sinh viên được chọn hai lần.' : 'Mỗi ô phải chọn một tài khoản sinh viên trong danh sách.')),
          h('div', { className: 'col-12 col-md-6' }, h('label', { className: 'form-label small fw-semibold', htmlFor: 'th-gv' }, 'Giảng viên hướng dẫn *'),
            h('select', { id: 'th-gv', className: 'form-select form-select-sm', value: f.advisorUid, onChange: e => chooseAdvisor(e.target.value) },
              h('option', { value: '' }, item?.advisor && !item.advisorUid ? `— Chọn tài khoản cho: ${item.advisor} —` : '— Chọn giảng viên —'),
              teachers.map(u => h('option', { key: idOf(u), value: idOf(u) }, u.name || u.username)))),
          inp('major', 'Ngành'), inp('year', 'Năm *', 'col-6 col-md-3', { type: 'number' }),
          inp('defenseDate', 'Ngày bảo vệ', 'col-6 col-md-4', { type: 'date' }), inp('score', 'Điểm bảo vệ (tùy chọn)', 'col-6 col-md-4', { type: 'number', min: 0, max: 10, step: 0.1 }),
          inp('council', 'Hội đồng', 'col-12 col-md-4'),
          h('div', { className: 'col-12' }, h('label', { className: 'form-label small fw-semibold' }, 'Tóm tắt'),
            h('textarea', { className: 'form-control form-control-sm', rows: 4, value: f.abstract, onChange: e => setF({ ...f, abstract: e.target.value }) })),
          inp('keywords', 'Từ khóa (cách nhau dấu phẩy)'), inp('fileUrl', 'Link toàn văn (PDF)', 'col-12 col-md-6', { type: 'url', placeholder: 'https://…' }),
          h('div', { className: 'col-12' }, h('label', { className: 'form-label small fw-semibold', htmlFor: 'th-file' }, 'Tệp minh chứng (PDF hoặc ảnh, tối đa 5 tệp, mỗi tệp 10 MB)'),
            h('input', { id: 'th-file', type: 'file', multiple: true, accept: '.pdf,.jpg,.jpeg,.png', className: 'form-control form-control-sm', disabled: busy, onChange: addFiles }),
            busy && h('div', { className: 'form-text' }, 'Đang tải tệp lên…'),
            fileErr && h('div', { className: 'form-text text-danger' }, fileErr),
            f.evidence.map(x => h('div', { key: x.url, className: 'd-flex align-items-center gap-2 small mt-1' },
              h('i', { className: 'bi bi-paperclip' }), h('span', { className: 'text-truncate' }, x.name),
              h('button', { type: 'button', className: 'btn btn-link btn-sm text-danger p-0 ms-auto', onClick: () => setF(v => ({ ...v, evidence: v.evidence.filter(y => y.url !== x.url) })) }, 'Bỏ'))))
        ),
          !urlOk && h('div', { className: 'small text-danger mt-2' }, 'Link phải bắt đầu bằng http:// hoặc https://'),
          !scoreOk && h('div', { className: 'small text-danger mt-2' }, 'Điểm phải từ 0 đến 10.')),
        h('div', { className: 'modal-footer' },
          h('button', { className: 'btn btn-secondary', onClick: onClose }, 'Hủy'),
          h('button', { className: 'btn btn-primary', disabled: !valid, onClick: () => onSave({
            ...f, ...memberFields(members), title: f.title.trim(), year: Number(f.year), score: f.score === '' ? null : Number(f.score),
            keywords: f.keywords.split(',').map(s => s.trim()).filter(Boolean) }) }, 'Lưu'))
      )
    )
  )
}

export default function Theses({ user, allUsers = [] }) {
  const canEdit = user.role === 'training' || user.role === 'admin'
  const students = canEdit ? allUsers.filter(u => u.role === 'student').sort(byName) : []
  const teachers = canEdit ? allUsers.filter(u => u.role === 'teacher').sort(byName) : []
  const [items, setItems]   = useState(null)
  const [q, setQ]           = useState('')
  const [year, setYear]     = useState('')
  const [major, setMajor]   = useState('')
  const [view, setView]     = useState(null)
  const [modal, setModal]   = useState(null)
  const [confirm, setConfirm] = useState(null)
  const [msg, setMsg]       = useState(null)

  const mine = user.role === 'student'                  // sinh viên: chỉ đề tài của mình; khóa luận đã xong xem ở Thư viện
  const load = async () => { try { const all = await listDocuments('theses'); setItems(mine ? all.filter(t => isThesisMember(t, user.uid || user.id)) : all) } catch (e) { setMsg(errorText(e)); setItems([]) } }
  useEffect(() => { load() }, [])     // eslint-disable-line react-hooks/exhaustive-deps

  const save = async (data) => {
    const { id, ...rest } = data
    try {
      await setDocument('theses', modal.item?.id || `t${Date.now()}`, { ...rest, publishedBy: user.name || user.username || '', publishedAt: modal.item?.publishedAt || new Date().toISOString() }, false)
      setModal(null); load()
    } catch (e) { setMsg(errorText(e)) }
  }
  const remove = async (t) => { try { await deleteDocument('theses', t.id); setView(null); load() } catch (e) { setMsg(errorText(e)) } }

  if (!items) return h('div', { className: 'text-center py-5' }, h('div', { className: 'spinner-border text-primary' }))
  const years  = [...new Set(items.map(t => t.year))].sort((a, b) => b - a)
  const majors = [...new Set(items.map(t => t.major).filter(Boolean))].sort()
  const ql = q.trim().toLowerCase()
  const shown = items
    .filter(t => (!year || String(t.year) === year) && (!major || t.major === major) &&
      (!ql || [t.title, ...thesisMembers(t).flatMap(m => [m.name, m.studentId]), t.advisor, ...(t.keywords || [])].join(' ').toLowerCase().includes(ql)))
    .sort((a, b) => (b.year - a.year) || (b.defenseDate || '').localeCompare(a.defenseDate || ''))

  return h('div', { className: 'container-fluid py-4' },
    h('div', { className: 'd-flex flex-wrap justify-content-between align-items-center gap-2 mb-3' },
      h('div', null,
        h('h4', { className: 'fw-bold mb-1' }, h('i', { className: 'bi bi-journal-richtext me-2', style: { color: '#6f42c1' } }), 'Công bố khóa luận tốt nghiệp'),
        h('small', { className: 'text-muted' }, mine ? 'Đề tài của bạn. Khóa luận đã hoàn thành của người khác xem ở Thư viện.' : `${items.length} khóa luận đã công bố`)),
      canEdit && h('button', { className: 'btn btn-primary btn-sm', onClick: () => setModal({ item: null }) }, h('i', { className: 'bi bi-plus-lg me-1' }), 'Công bố khóa luận')),
    msg && h('div', { className: 'alert alert-danger small py-2' }, msg),

    h('div', { className: 'card border-0 shadow-sm mb-3' }, h('div', { className: 'card-body py-2 d-flex flex-wrap gap-2' },
      h('div', { className: 'input-group input-group-sm', style: { maxWidth: 360 } },
        h('span', { className: 'input-group-text' }, h('i', { className: 'bi bi-search' })),
        h('input', { className: 'form-control', placeholder: 'Tên đề tài, sinh viên, GVHD, từ khóa…', value: q, onChange: e => setQ(e.target.value) })),
      h('select', { className: 'form-select form-select-sm', style: { width: 'auto' }, value: year, onChange: e => setYear(e.target.value) },
        h('option', { value: '' }, 'Mọi năm'), years.map(y => h('option', { key: y, value: y }, y))),
      h('select', { className: 'form-select form-select-sm', style: { width: 'auto' }, value: major, onChange: e => setMajor(e.target.value) },
        h('option', { value: '' }, 'Mọi ngành'), majors.map(m => h('option', { key: m, value: m }, m))))),

    shown.length === 0
      ? h('div', { className: 'text-center text-muted py-5' }, h('i', { className: 'bi bi-journal-x fs-1 d-block mb-2 opacity-25' }), items.length ? 'Không tìm thấy khóa luận phù hợp.' : 'Chưa có khóa luận nào được công bố.')
      : h('div', { className: 'row g-3' }, shown.map(t => h('div', { key: t.id, className: 'col-12 col-md-6 col-xl-4' },
          h('div', { className: 'card border-0 shadow-sm h-100 thesis-card', role: 'button', tabIndex: 0, onClick: () => setView(t), onKeyDown: e => e.key === 'Enter' && setView(t) },
            h('div', { className: 'card-body d-flex flex-column' },
              h('div', { className: 'd-flex justify-content-between small text-muted mb-1' }, h('span', null, t.major || 'Khóa luận'), h('span', { className: 'badge bg-light text-dark border' }, t.year)),
              h('div', { className: 'fw-bold mb-2 thesis-title' }, t.title),
              thesisMembers(t).map(m => h('div', { key: m.uid || m.name, className: 'small' }, h('i', { className: 'bi bi-person me-1 text-muted' }), m.name, m.studentId && ` (${m.studentId})`)),
              h('div', { className: 'small' }, h('i', { className: 'bi bi-person-workspace me-1 text-muted' }), 'GVHD: ', t.advisor),
              t.abstract && h('div', { className: 'small text-muted mt-2 thesis-abstract' }, t.abstract),
              h('div', { className: 'mt-auto pt-2 d-flex flex-wrap gap-1' }, (t.keywords || []).slice(0, 4).map(k => h('span', { key: k, className: 'badge bg-primary-subtle text-primary' }, k))))
          )))),

    view && h('div', { className: 'modal show d-block', style: { backgroundColor: 'rgba(0,0,0,0.5)' }, onClick: () => setView(null) },
      h('div', { className: 'modal-dialog modal-lg modal-dialog-centered modal-dialog-scrollable', onClick: e => e.stopPropagation() },
        h('div', { className: 'modal-content' },
          h('div', { className: 'modal-header' }, h('h5', { className: 'modal-title fw-bold' }, view.title), h('button', { className: 'btn-close', onClick: () => setView(null) })),
          h('div', { className: 'modal-body' },
            h('div', { className: 'row g-2 small mb-3' }, [
              ['Sinh viên', thesisMembers(view).map(m => m.name + (m.studentId ? ' – ' + m.studentId : '')).join('; ')], ['GVHD', view.advisor], ['Ngành', view.major],
              ['Năm', view.year], ['Ngày bảo vệ', view.defenseDate ? view.defenseDate.split('-').reverse().join('/') : ''], ['Hội đồng', view.council],
              ['Điểm', view.score != null ? view.score : ''],
            ].filter(([, v]) => v !== '' && v != null).map(([k, v]) => h('div', { key: k, className: 'col-12 col-md-6' }, h('span', { className: 'text-muted' }, k + ': '), h('strong', null, v)))),
            view.abstract && h('div', null, h('div', { className: 'fw-semibold mb-1' }, 'Tóm tắt'), h('p', { className: 'small', style: { whiteSpace: 'pre-line' } }, view.abstract)),
            (view.evidence || []).length > 0 && h('div', { className: 'mb-3' },
              h('div', { className: 'fw-semibold mb-1' }, 'Tệp minh chứng'),
              canEdit || view.advisorUid === (user.uid || user.id) || isThesisMember(view, user.uid || user.id)
                ? view.evidence.map(x => h('a', { key: x.url, className: 'd-block small', href: x.url, target: '_blank', rel: 'noopener noreferrer' }, h('i', { className: 'bi bi-paperclip me-1' }), x.name))
                : h('div', { className: 'small text-muted' }, `${view.evidence.length} tệp. Chỉ Phòng Đào tạo, sinh viên thực hiện và giảng viên hướng dẫn mở được.`)),
            (view.keywords || []).length > 0 && h('div', { className: 'd-flex flex-wrap gap-1' }, view.keywords.map(k => h('span', { key: k, className: 'badge bg-primary-subtle text-primary' }, k)))),
          h('div', { className: 'modal-footer' },
            canEdit && h('button', { className: 'btn btn-outline-danger me-auto', onClick: () => setConfirm(view) }, h('i', { className: 'bi bi-trash me-1' }), 'Gỡ'),
            canEdit && h('button', { className: 'btn btn-outline-secondary', onClick: () => { setModal({ item: view }); setView(null) } }, h('i', { className: 'bi bi-pencil me-1' }), 'Sửa'),
            view.fileUrl && h('a', { className: 'btn btn-primary', href: view.fileUrl, target: '_blank', rel: 'noopener noreferrer' }, h('i', { className: 'bi bi-file-earmark-pdf me-1' }), 'Xem toàn văn'))
        ))),

    modal && h(ThesisModal, { item: modal.item, students, teachers, onSave: save, onClose: () => setModal(null) }),
    confirm && h(ConfirmModal, { message: `Gỡ khóa luận "${confirm.title}" khỏi trang công bố?`, confirmLabel: 'Gỡ', onConfirm: () => { remove(confirm); setConfirm(null) }, onClose: () => setConfirm(null) })
  )
}
