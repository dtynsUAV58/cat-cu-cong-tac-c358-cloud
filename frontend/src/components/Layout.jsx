import { BarChart3, ClipboardList, History, Home, LogOut, Settings, Users, UserRound } from 'lucide-react'

const items = [
  ['dashboard', Home, 'Tổng quan'],
  ['people', Users, 'Danh sách'],
  ['assign', ClipboardList, 'Cắt cử'],
  ['history', History, 'Lịch sử'],
  ['stats', BarChart3, 'Thống kê'],
  ['settings', Settings, 'Cài đặt'],
  ['users', UserRound, 'Tài khoản']
]

export default function Layout({ user, page, setPage, onLogout, children }) {
  const visible = items.filter(([key]) => key !== 'users' || user?.role === 'admin')
  return (
    <div className="shell">
      <aside>
        <h1>C358</h1>
        <nav>{visible.map(([key, Icon, label]) => <button key={key} className={page === key ? 'active' : ''} onClick={() => setPage(key)}><Icon size={18}/>{label}</button>)}</nav>
      </aside>
      <main>
        <header><div><strong>{user?.full_name || user?.username}</strong><span>{user?.role}</span></div><button onClick={onLogout}><LogOut size={16}/>Đăng xuất</button></header>
        {!navigator.onLine && <div className="offline">Mất kết nối server. Vui lòng kiểm tra Internet.</div>}
        {children}
      </main>
      <nav className="bottom-nav">{visible.slice(0, 5).map(([key, Icon, label]) => <button key={key} className={page === key ? 'active' : ''} onClick={() => setPage(key)}><Icon size={18}/><span>{label}</span></button>)}</nav>
    </div>
  )
}
