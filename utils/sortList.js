// utils/sortList.js – Bộ sắp xếp dùng chung cho các danh sách lớn (tài khoản, lớp học, hồ sơ, học phần, phiếu tốt nghiệp)
// Thuần logic. Danh sách xuất CSV đi theo đúng thứ tự đang sắp trên màn hình.
//
// Một cách sắp = { key, label, by: [hàm lấy giá trị, ...], dir?: 'asc' | 'desc' (chiều mặc định) }
//   - Khóa đầu tiên theo chiều người dùng chọn; các khóa sau là khóa phụ, luôn tăng dần
//     (ví dụ "Lớp" giảm dần thì trong mỗi lớp vẫn xếp MSSV tăng dần như danh sách lớp in ra).
//   - Ô trống luôn nằm cuối, dù tăng hay giảm (sinh viên chưa có MSSV/lớp không chen lên đầu).
//   - So chuỗi theo tiếng Việt, số trong chuỗi so theo giá trị (K9 < K10, 2 < 10), không phân biệt hoa thường.

const collator = new Intl.Collator('vi', { numeric: true, sensitivity: 'base' })
const isBlank = (v) => v == null || v === '' || (typeof v === 'number' && Number.isNaN(v))

export function compareValues(a, b) {
  if (typeof a === 'number' && typeof b === 'number') return a - b
  return collator.compare(String(a), String(b))
}

// Trả mảng mới đã sắp; giữ nguyên thứ tự gốc khi mọi khóa bằng nhau (ổn định)
export function sortRows(rows, by = [], dir = 'asc') {
  const sign = dir === 'desc' ? -1 : 1
  return rows.map((r, i) => [r, i]).sort(([a, i], [b, j]) => {
    for (let k = 0; k < by.length; k++) {
      const x = by[k](a), y = by[k](b)
      const bx = isBlank(x), byy = isBlank(y)
      if (bx || byy) { if (bx && byy) continue; return bx ? 1 : -1 }
      const c = compareValues(x, y)
      if (c) return k === 0 ? c * sign : c
    }
    return i - j
  }).map(([r]) => r)
}

// Sắp theo một cách trong danh sách options; key không có trong danh sách thì giữ nguyên thứ tự
export function applySort(rows, options, key, dir) {
  const opt = options.find(o => o.key === key)
  return opt ? sortRows(rows, opt.by, dir || opt.dir || 'asc') : [...rows]
}

const text = (v) => String(v ?? '').trim()
// Tên (chữ cuối của họ tên): danh sách lớp ở Việt Nam xếp theo tên rồi mới tới họ đệm
export const givenName = (name) => text(name).split(/\s+/).pop() || ''

// Các cách sắp cho danh sách người (tài khoản, sinh viên). get: cách lấy từng trường, vì mỗi trang lưu MSSV/lớp ở chỗ khác nhau.
// only: chọn và giữ thứ tự các khóa cần hiện cho trang đó
export function personSorts(get = {}, only) {
  const name = get.name || (u => text(u.name || u.username))
  const sid = get.studentId || (u => text(u.studentId))
  const cls = get.className || (u => text(u.className || u.classId))
  const cohort = get.cohort || (u => text(u.cohort))
  const all = [
    { key: 'given', label: 'Tên (như danh sách lớp)', by: [u => givenName(name(u)), name, sid] },
    { key: 'name', label: 'Họ tên', by: [name, sid] },
    { key: 'studentId', label: 'MSSV', by: [sid, name] },
    { key: 'class', label: 'Lớp → MSSV', by: [cls, sid, name] },
    { key: 'cohort', label: 'Khóa → lớp → MSSV', by: [cohort, cls, sid, name] },
    { key: 'username', label: 'Tên đăng nhập', by: [u => text(u.username), name] },
    { key: 'role', label: 'Vai trò', by: [get.role || (u => text(u.role)), name] },
    { key: 'subjects', label: 'Số học phần', by: [u => (u.subjectIds || []).length, name] },
    { key: 'expires', label: 'Ngày hết hạn', by: [u => text(u.expiresAt), name] },
    ...(get.extra || []),
  ]
  if (!only) return all
  return only.map(k => all.find(o => o.key === k)).filter(Boolean)
}

// Học phần
export const SUBJECT_SORTS = [
  { key: 'code', label: 'Mã học phần', by: [s => text(s.code), s => text(s.name)] },
  { key: 'name', label: 'Tên học phần', by: [s => text(s.name), s => text(s.code)] },
  { key: 'term', label: 'Học kỳ', dir: 'desc', by: [s => `${text(s.namHoc)}|${text(s.ky)}`, s => text(s.code)] },
  { key: 'khoa', label: 'Khoa → mã', by: [s => text(s.khoa), s => text(s.code)] },
  { key: 'credits', label: 'Số tín chỉ', by: [s => (s.credits === '' || s.credits == null ? NaN : Number(s.credits)), s => text(s.code)] },
]

// Phiếu xét tốt nghiệp
const num = (v) => (v === '' || v == null ? NaN : Number(v))
export const GRAD_SORTS = [
  { key: 'submitted', label: 'Ngày nộp', dir: 'desc', by: [a => text(a.submittedAt)] },
  { key: 'studentId', label: 'MSSV', by: [a => text(a.studentId), a => text(a.name)] },
  { key: 'given', label: 'Tên', by: [a => givenName(a.name), a => text(a.name), a => text(a.studentId)] },
  { key: 'class', label: 'Lớp → MSSV', by: [a => text(a.className), a => text(a.studentId)] },
  { key: 'gpa', label: 'GPA', dir: 'desc', by: [a => num(a.gpa), a => text(a.studentId)] },
  { key: 'credits', label: 'Số tín chỉ', dir: 'desc', by: [a => num(a.credits), a => text(a.studentId)] },
]
