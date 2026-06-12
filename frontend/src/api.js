function normalizeApiBase(value) {
  const raw = (value || 'http://localhost:8000/api').trim().replace(/\/+$/, '')
  return raw.endsWith('/api/api') ? raw.slice(0, -4) : raw
}

const API_BASE = normalizeApiBase(import.meta.env.VITE_API_BASE_URL)

function endpoint(path) {
  const cleanPath = path.startsWith('/') ? path : `/${path}`
  if (API_BASE.endsWith('/api') && cleanPath.startsWith('/api/')) {
    return `${API_BASE}${cleanPath.slice(4)}`
  }
  return `${API_BASE}${cleanPath}`
}

export function getToken() {
  return localStorage.getItem('c358_token')
}

export function setToken(token) {
  localStorage.setItem('c358_token', token)
}

export function clearToken() {
  localStorage.removeItem('c358_token')
}

export async function api(path, options = {}) {
  if (!navigator.onLine && options.method && options.method !== 'GET') {
    throw new Error('Mất kết nối server. Vui lòng kiểm tra Internet.')
  }
  const headers = { ...(options.headers || {}) }
  if (!(options.body instanceof FormData)) headers['Content-Type'] = 'application/json'
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  let res
  try {
    res = await fetch(endpoint(path), { ...options, headers })
  } catch (error) {
    throw new Error(`Không kết nối được server. Backend có thể chưa chạy, VITE_API_BASE_URL có thể sai (${API_BASE}), hoặc trình duyệt đang chặn CORS.`)
  }
  if (!res.ok) {
    let message = 'Có lỗi xảy ra'
    try { message = (await res.json()).detail || message } catch {}
    if (res.status === 401 && !message) message = 'Sai tài khoản hoặc mật khẩu'
    if (res.status === 403 && !message) message = 'Tài khoản bị khóa hoặc không đủ quyền'
    throw new Error(message)
  }
  const type = res.headers.get('content-type') || ''
  return type.includes('application/json') ? res.json() : res.text()
}

export { API_BASE }
