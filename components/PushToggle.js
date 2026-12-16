// components/PushToggle.js – công tắc "thông báo tin nhắn kể cả khi đóng ứng dụng" (Web Push, utils/webpush.js)
import { pushSupported, pushState, currentSubscription, enablePush, disablePush, fetchPushKey } from '../utils/webpush.js'
import { isIOS, isStandalone } from '../utils/pwa.js'

const { createElement: h, useState, useEffect, useCallback } = window.React

export default function PushToggle({ className = '' }) {
  const [env, setEnv] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const read = useCallback(async () => {
    const supported = pushSupported()
    const sub = supported ? await currentSubscription() : null
    const serverEnabled = supported ? await fetchPushKey().then((k) => !!k.enabled).catch(() => false) : true
    setEnv({ supported, ios: isIOS(), standalone: isStandalone(), permission: typeof Notification !== 'undefined' ? Notification.permission : 'unsupported', subscribed: !!sub, serverEnabled })
  }, [])
  useEffect(() => { read() }, [read])
  if (!env) return null
  const st = pushState(env)
  const toggle = async (on) => {
    setBusy(true); setError('')
    try { if (on) await enablePush(); else await disablePush() } catch (e) { setError(e.message || 'Không bật được thông báo.') }
    await read(); setBusy(false)
  }
  return h('div', { className: `push-toggle ${className}` },
    st.canToggle
      ? h('div', { className: 'form-check form-switch mb-1' },
          h('input', { className: 'form-check-input', type: 'checkbox', id: 'st-push-toggle', checked: st.on, disabled: busy, onChange: (e) => toggle(e.target.checked) }),
          h('label', { className: 'form-check-label small', htmlFor: 'st-push-toggle' }, h('i', { className: `bi bi-bell${st.on ? '-fill' : ''} me-1` }), 'Thông báo tin nhắn khi đóng ứng dụng'))
      : null,
    h('div', { className: `small ${st.kind === 'blocked' ? 'text-danger' : 'text-muted'}` }, st.text),
    error && h('div', { className: 'small text-danger' }, error))
}
