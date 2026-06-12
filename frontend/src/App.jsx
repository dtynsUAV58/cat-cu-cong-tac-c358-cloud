import { useEffect, useState } from 'react'
import { api, clearToken, getToken } from './api.js'
import Layout from './components/Layout.jsx'
import LoginPage from './pages/LoginPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import PeoplePage from './pages/PeoplePage.jsx'
import AssignPage from './pages/AssignPage.jsx'
import HistoryPage from './pages/HistoryPage.jsx'
import StatsPage from './pages/StatsPage.jsx'
import SettingsPage from './pages/SettingsPage.jsx'
import UsersPage from './pages/UsersPage.jsx'

export default function App() {
  const [user, setUser] = useState(null)
  const [page, setPage] = useState('dashboard')
  const [loading, setLoading] = useState(true)
  useEffect(()=>{ if(getToken()) api('/auth/me').then(setUser).catch(clearToken).finally(()=>setLoading(false)); else setLoading(false) },[])
  if (loading) return <div className="loading">Đang tải...</div>
  if (!user) return <LoginPage onLogin={setUser}/>
  const pages = {
    dashboard: <DashboardPage/>,
    people: <PeoplePage user={user}/>,
    assign: <AssignPage/>,
    history: <HistoryPage user={user}/>,
    stats: <StatsPage/>,
    settings: <SettingsPage user={user} onPasswordChanged={()=>api('/auth/me').then(setUser)}/>,
    users: user.role === 'admin' ? <UsersPage/> : <DashboardPage/>
  }
  return <Layout user={user} page={page} setPage={setPage} onLogout={()=>{clearToken();setUser(null)}}>{pages[page]}</Layout>
}
