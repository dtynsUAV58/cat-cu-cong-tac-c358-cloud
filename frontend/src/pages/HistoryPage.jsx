import { useEffect, useState } from 'react'
import { api } from '../api.js'
import DataTable from '../components/DataTable.jsx'

export default function HistoryPage({ user }) {
  const [rows, setRows] = useState([])
  const [filters, setFilters] = useState({ from_date:'', to_date:'', class_name:'Tất cả', mission_name:'', person_name:'' })
  async function load(){ setRows(await api(`/history?${new URLSearchParams(filters)}`)) }
  useEffect(()=>{ load() },[])
  async function clear(){ const password=prompt('Nhập lại mật khẩu admin'); if(!password)return; await api('/history',{method:'DELETE',body:JSON.stringify({password})}); load() }
  async function csv(){
    const content = await api(`/history/export-csv?${new URLSearchParams(filters)}`)
    const blob = new Blob([content], { type: 'text/csv;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'lich_su_c358.csv'
    a.click()
    URL.revokeObjectURL(url)
  }
  return <section><h2>Lịch sử</h2><div className="toolbar">{Object.keys(filters).map(k=><input key={k} placeholder={k} value={filters[k]} onChange={e=>setFilters({...filters,[k]:e.target.value})}/>) }<button onClick={load}>Tải lại</button><button onClick={csv}>Xuất CSV</button>{user.role==='admin' && <button className="danger" onClick={clear}>Xóa lịch sử</button>}</div><DataTable columns={[{key:'assigned_at',label:'Thời gian'},{key:'mission_name',label:'Nhiệm vụ'},{key:'mission_type',label:'Loại'},{key:'person_name',label:'Họ tên'},{key:'class_name',label:'Lớp'},{key:'tick_before',label:'Tick trước'},{key:'tick_after',label:'Tick sau'},{key:'created_by_username',label:'Người tạo'}]} rows={rows}/></section>
}
