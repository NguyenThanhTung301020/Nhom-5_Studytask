// components/SettingsDrawer.js
import { ACCENT_COLORS, DEFAULT_SETTINGS } from '../utils/constants.js'
import { canPromptInstall, promptInstall, onInstallChange, isStandalone, isIOS,
         notifyPermission, askNotifyPermission, showSystemNotification } from '../utils/pwa.js'

const { createElement: h, useState, useEffect } = window.React

// ── Ứng dụng trên điện thoại ([D3] mục 17): cài lên màn hình, nhắc deadline ──
function AppSection({ settings, onChange, role }) {
  const [canInstall, setCanInstall] = useState(canPromptInstall())
  const [perm, setPerm] = useState(notifyPermission())
  const [note, setNote] = useState('')
  useEffect(() => onInstallChange(() => setCanInstall(canPromptInstall())), [])
  const remindOn = settings.deadlineReminder !== false
  const standalone = isStandalone()

  const install = async () => {
    const r = await promptInstall()
    setNote(r === 'accepted' ? 'Đã cài. Mở StudyTask từ biểu tượng trên màn hình.' : '')
  }
  const allow = async () => {
    const p = await askNotifyPermission()
    setPerm(p)
    if (p === 'granted') showSystemNotification('StudyTask', 'Đã bật thông báo nhắc deadline.', { tag: 'studytask-test' })
  }

  const installLine = standalone
    ? h('div', { className: 'small text-success mb-2' }, h('i', { className: 'bi bi-check-circle-fill me-1' }), 'Đang chạy như ứng dụng đã cài.')
    : canInstall
      ? h('button', { className: 'btn btn-sm btn-primary w-100 mb-2', onClick: install }, h('i', { className: 'bi bi-download me-2' }), 'Cài StudyTask lên màn hình')
      : h('div', { className: 'small text-muted mb-2' }, isIOS()
          ? 'iPhone, iPad: mở bằng Safari, bấm nút Chia sẻ rồi chọn "Thêm vào MH chính".'
          : 'Mở menu của trình duyệt (⋮) rồi chọn "Cài đặt ứng dụng" hoặc "Thêm vào màn hình chính".')

  const permLine = perm === 'granted'
    ? h('div', { className: 'small text-success' }, h('i', { className: 'bi bi-bell-fill me-1' }), 'Đã cho phép thông báo.')
    : perm === 'denied'
      ? h('div', { className: 'small text-danger' }, 'Trình duyệt đang chặn thông báo của trang. Mở cài đặt trang (biểu tượng ổ khóa) để cho phép; khi chưa cho phép, nhắc hiện trong trang.')
      : perm === 'unsupported'
        ? h('div', { className: 'small text-muted' }, isIOS() && !standalone
            ? 'Trên iPhone, thông báo chỉ có khi đã cài lên màn hình (iOS 16.4 trở lên). Trong tab Safari, nhắc hiện trong trang.'
            : 'Trình duyệt này không hỗ trợ thông báo; nhắc hiện trong trang.')
        : h('button', { className: 'btn btn-sm btn-outline-primary w-100', onClick: allow }, h('i', { className: 'bi bi-bell me-2' }), 'Cho phép thông báo')

  return h(window.React.Fragment, null,
    h('p', { className: 'settings-section-label' }, 'Ứng dụng trên điện thoại'),
    h('div', { className: 'mb-4' },
      installLine,
      note && h('div', { className: 'small text-success mb-2' }, note),
      role === 'student' && h(window.React.Fragment, null,
        h('div', { className: 'form-check form-switch mb-2' },
          h('input', { className: 'form-check-input', type: 'checkbox', id: 'st-dl-remind', checked: remindOn,
            onChange: (e) => onChange({ ...settings, deadlineReminder: e.target.checked }) }),
          h('label', { className: 'form-check-label small', htmlFor: 'st-dl-remind' }, 'Nhắc deadline đến hạn hôm nay, ngày mai (khi trang đang mở)')),
        remindOn && permLine)
    )
  )
}

export default function SettingsDrawer({ settings, onChange, onClose, role }) {
  return (
    h(window.React.Fragment, null,
      h('div', { className: 'settings-overlay', onClick: onClose }),
      h('div', { className: 'settings-drawer' },
        h('div', { className: 'settings-drawer-header' },
          h('span', { className: 'fw-bold' }, h('i', { className: 'bi bi-palette me-2', style: { color: 'var(--primary)' } }), 'Tùy chỉnh giao diện'),
          h('button', { className: 'btn-close', onClick: onClose })
        ),
        h('div', { className: 'settings-drawer-body' },
          h('p', { className: 'settings-section-label' }, 'Màu chủ đạo'),
          h('div', { className: 'd-flex flex-wrap gap-2 mb-4' },
            ACCENT_COLORS.map((c) =>
              h('button', { key: c.value, title: c.name, className: `settings-color-btn ${settings.accentColor === c.value ? 'active' : ''}`, style: { backgroundColor: c.value }, onClick: () => onChange({ ...settings, accentColor: c.value }) },
                settings.accentColor === c.value && h('i', { className: 'bi bi-check2 text-white' })
              )
            )
          ),
          h('p', { className: 'settings-section-label' }, 'Giao diện'),
          h('div', { className: 'd-flex gap-2 mb-4' },
            h('button', { className: `settings-mode-btn ${!settings.darkMode ? 'active' : ''}`, onClick: () => onChange({ ...settings, darkMode: false }) }, h('i', { className: 'bi bi-sun-fill me-2' }), 'Sáng'),
            h('button', { className: `settings-mode-btn ${settings.darkMode ? 'active' : ''}`, onClick: () => onChange({ ...settings, darkMode: true }) }, h('i', { className: 'bi bi-moon-stars-fill me-2' }), 'Tối')
          ),
          h('p', { className: 'settings-section-label' }, 'Cỡ chữ'),
          h('div', { className: 'd-flex gap-2 mb-4' },
            h('button', { className: `settings-mode-btn ${settings.fontSize === 'normal' ? 'active' : ''}`, onClick: () => onChange({ ...settings, fontSize: 'normal' }) }, h('i', { className: 'bi bi-type me-2' }), 'Thường'),
            h('button', { className: `settings-mode-btn ${settings.fontSize === 'large' ? 'active' : ''}`, onClick: () => onChange({ ...settings, fontSize: 'large' }) }, h('i', { className: 'bi bi-type-bold me-2' }), 'Lớn')
          ),
          h(AppSection, { settings, onChange, role })
        ),
        h('div', { className: 'settings-drawer-footer' },
          h('button', { className: 'btn btn-outline-secondary w-100', onClick: () => onChange(DEFAULT_SETTINGS) },
            h('i', { className: 'bi bi-arrow-counterclockwise me-2' }), 'Đặt lại mặc định'
          )
        )
      )
    )
  )
}
