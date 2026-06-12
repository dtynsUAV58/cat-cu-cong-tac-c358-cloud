import { useEffect, useState } from 'react'
import { api } from '../api.js'
import DataTable from '../components/DataTable.jsx'

export default function StatsPage() {
  const [classes, setClasses] = useState([])
  const [warnings, setWarnings] = useState({ high: [], low: [] })
  useEffect(()=>{ api('/stats/by-class').then(setClasses); api('/stats/warnings').then(setWarnings) },[])
  return <section><h2>Thống kê</h2><DataTable rows={classes} columns={[{key:'class_name',label:'Lớp'},{key:'total_people',label:'Tổng quân số'},{key:'total_ticks',label:'Tổng lượt'},{key:'avg_tick',label:'Tick TB'},{key:'most_person',label:'Người đi nhiều nhất'},{key:'least_person',label:'Người đi ít nhất'}]}/><div className="two-col"><div className="panel"><h3>Tick cao hơn trung bình nhiều</h3>{warnings.high.map(p=><p key={p.id}>{p.name} - {p.class_name} ({p.tick_count})</p>)}</div><div className="panel"><h3>Tick thấp hơn trung bình nhiều</h3>{warnings.low.map(p=><p key={p.id}>{p.name} - {p.class_name} ({p.tick_count})</p>)}</div></div></section>
}
