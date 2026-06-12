import { useEffect, useState } from 'react'
import { api } from '../api.js'
import StatCard from '../components/StatCard.jsx'

export default function DashboardPage() {
  const [data, setData] = useState({})
  useEffect(() => { api('/stats/overview').then(setData).catch(console.error) }, [])
  return <section><h2>Tổng quan</h2><div className="stats-grid"><StatCard label="Tổng quân số" value={data.total_people}/><StatCard label="Tổng lượt công tác" value={data.total_ticks}/><StatCard label="Tick trung bình" value={data.avg_tick?.toFixed?.(2) || 0}/><StatCard label="Sẵn sàng" value={data.ready_count}/><StatCard label="Không sẵn sàng" value={data.not_ready_count}/><StatCard label="Tick cao nhất" value={data.max_person}/><StatCard label="Tick thấp nhất" value={data.min_person}/></div></section>
}
