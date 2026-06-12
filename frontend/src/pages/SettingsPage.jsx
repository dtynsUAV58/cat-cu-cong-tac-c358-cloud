import { api } from '../api.js'

export default function SettingsPage({ user, onPasswordChanged }) {
  async function changePassword(){ const old_password=prompt('Mật khẩu cũ'); const new_password=prompt('Mật khẩu mới'); if(!old_password||!new_password)return; await api('/auth/change-password',{method:'POST',body:JSON.stringify({old_password,new_password})}); alert('Đã đổi mật khẩu'); onPasswordChanged?.() }
  async function resetTicks(){ const password=prompt('Nhập lại mật khẩu admin'); if(password) await api('/admin/reset-ticks',{method:'POST',body:JSON.stringify({password})}) }
  return <section><h2>Cài đặt</h2>{user.must_change_password && <div className="warning">Bạn đang dùng mật khẩu mặc định. Hãy đổi mật khẩu ngay.</div>}<div className="panel"><h3>Bảo mật</h3><button onClick={changePassword}>Đổi mật khẩu</button></div><div className="panel"><h3>Dữ liệu</h3><button onClick={()=>api('/admin/backup',{method:'POST'}).then(()=>alert('Đã tạo backup'))}>Sao lưu dữ liệu</button>{user.role==='admin' && <button className="danger" onClick={resetTicks}>Reset tick</button>}</div></section>
}
