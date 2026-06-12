import { useState } from 'react'
import { api, setToken } from '../api.js'

export default function LoginPage({ onLogin }) {
  const [username, setUsername] = useState('DTYNS')
  const [password, setPassword] = useState('040820044@')
  const [error, setError] = useState('')
  async function submit(e) {
    e.preventDefault()
    setError('')
    try {
      const token = await api('/auth/login', { method: 'POST', body: JSON.stringify({ username, password }) })
      setToken(token.access_token)
      const me = await api('/auth/me')
      onLogin(me)
    } catch (err) { setError(err.message || 'Sai tài khoản hoặc mật khẩu') }
  }
  return <div className="login-page"><form className="login-card" onSubmit={submit}><h1>Cắt cử công tác C358</h1><label>Username<input value={username} onChange={e=>setUsername(e.target.value)} /></label><label>Password<input type="password" value={password} onChange={e=>setPassword(e.target.value)} /></label>{error && <p className="error">{error}</p>}<button className="primary">Đăng nhập</button></form></div>
}
