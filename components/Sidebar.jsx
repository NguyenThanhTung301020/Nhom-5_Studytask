// components/Sidebar.jsx – Thanh điều hướng dọc, nhóm mục mở/thu độc lập
import { useState } from 'react'
import { NAV_ITEMS, NAV_GROUPS } from '../utils/constants.js'
import { navLabel } from '../utils/roleText.js'

export default function Sidebar({ user, currentPage, onNavigate, open, onClose, badges = {}, hidden = [] }) {
  const role = user.role || 'student'
  // Mặc định mở tất cả nhóm; có thể mở nhiều nhóm cùng lúc
  const [openGroups, setOpenGroups] = useState(() => NAV_GROUPS.map(g => g.id))

  const toggleGroup = (id) =>
    setOpenGroups(gs => gs.includes(id) ? gs.filter(g => g !== id) : [...gs, id])

  const itemByKey = Object.fromEntries(NAV_ITEMS.map(i => [i.key, i]))

  const go = (key) => { onNavigate(key); onClose && onClose() }

  return (
    <>
      {/* Backdrop trên mobile khi mở sidebar */}
      {open && <div className="sidebar-backdrop d-lg-none" onClick={onClose} />}

      <aside className={`app-sidebar${open ? ' open' : ''}`}>
        {NAV_GROUPS.map(group => {
          const items = group.keys
            .map(k => itemByKey[k])
            .filter(it => it && it.roles.includes(role) && !hidden.includes(it.key))
          if (items.length === 0) return null
          const isOpen = openGroups.includes(group.id)

          return (
            <div key={group.id} className="sidebar-group">
              <button className="sidebar-group-head" onClick={() => toggleGroup(group.id)}>
                <span className="d-flex align-items-center gap-2">
                  <i className={`bi bi-${group.icon}`} />
                  <span className="sidebar-group-title">{group.title}</span>
                </span>
                <i className={`bi bi-chevron-${isOpen ? 'down' : 'right'} sidebar-chevron`} />
              </button>
              {isOpen && (
                <ul className="sidebar-list">
                  {items.map(item => (
                    <li key={item.key}>
                      <button className={`sidebar-link${currentPage === item.key ? ' active' : ''}`} onClick={() => go(item.key)}>
                        <i className={`bi bi-${item.icon}`} />
                        <span>{navLabel(item, role)}</span>
                        {item.key === 'admin' && <span className="sidebar-badge">Admin</span>}
                        {badges[item.key] > 0 && <span className="sidebar-unread">{badges[item.key] > 99 ? '99+' : badges[item.key]}</span>}
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )
        })}
      </aside>
    </>
  )
}
