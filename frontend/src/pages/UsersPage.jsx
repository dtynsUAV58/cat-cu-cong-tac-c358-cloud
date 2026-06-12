import { useEffect, useState } from 'react'
import { api } from '../api.js'
import DataTable from '../components/DataTable.jsx'

export default function UsersPage() {
  const [rows,setRows]=useState([])
  async function load(){ setRows(await api('/users')) }
  useEffect(()=>{load()},[])
  async function create(){ const username=prompt('Username'); const password=prompt('Mật khẩu'); if(!username||!password)return; await api('/users',{method:'POST',body:JSON.stringify({username,password,full_name:username,role:'viewer',is_active:true})}); load() }
  async function reset(row){ const new_password=prompt('Mật khẩu mới'); if(new_password){ await api(`/users/${row.id}/reset-password`,{method:'POST',body:JSON.stringify({new_password})}); load() } }
  return <section><h2>Tài khoản</h2><button onClick={create}>Tạo tài khoản</button><DataTable rows={rows} columns={[{key:'username',label:'Username'},{key:'full_name',label:'Họ tên'},{key:'role',label:'Role'},{key:'is_active',label:'Hoạt động'}]} renderActions={row=><button onClick={()=>reset(row)}>Reset mật khẩu</button>}/></section>
}
