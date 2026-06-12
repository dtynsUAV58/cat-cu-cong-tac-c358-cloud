import { useEffect, useState } from 'react'
import { api } from '../api.js'
import DataTable from '../components/DataTable.jsx'
import Modal from '../components/Modal.jsx'

const STATUSES = ['Sẵn sàng', 'Ốm', 'Nghỉ phép', 'Bận', 'Miễn công tác']
const EMPTY_FORM = { stt: 0, name: '', class_name: 'Thông tin', tick_count: 0, status: 'Sẵn sàng', note: '' }
const STATUS_CLASS = {
  'Sẵn sàng': 'ready',
  'Ốm': 'sick',
  'Nghỉ phép': 'leave',
  'Bận': 'busy',
  'Miễn công tác': 'exempt'
}

export default function PeoplePage({ user }) {
  const [rows, setRows] = useState([])
  const [classes, setClasses] = useState([])
  const [filters, setFilters] = useState({ search: '', class_name: 'Tất cả', status: 'Tất cả' })
  const [personForm, setPersonForm] = useState(null)
  const [statusTarget, setStatusTarget] = useState(null)
  const canEdit = ['admin', 'manager'].includes(user.role)
  async function load() {
    const qs = new URLSearchParams({ ...filters, page_size: 500 })
    setRows((await api(`/people?${qs}`)).items)
    setClasses(await api('/people/classes'))
  }
  useEffect(() => { load() }, [])
  async function importWord(e) {
    const file = e.target.files[0]
    if (!file) return
    const fd = new FormData(); fd.append('file', file)
    await api('/people/import-word', { method: 'POST', body: fd, headers: {} }); load()
  }
  function openAdd() {
    setPersonForm({ mode: 'add', data: { ...EMPTY_FORM } })
  }
  function openEdit(row) {
    setPersonForm({ mode: 'edit', id: row.id, data: { stt: row.stt || 0, name: row.name, class_name: row.class_name, tick_count: row.tick_count || 0, status: STATUSES.includes(row.status) ? row.status : 'Sẵn sàng', note: row.note || '' } })
  }
  async function savePerson(e) {
    e.preventDefault()
    const data = { ...personForm.data, stt: Number(personForm.data.stt || 0), tick_count: Number(personForm.data.tick_count || 0) }
    if (personForm.mode === 'add') await api('/people', { method: 'POST', body: JSON.stringify(data) })
    else await api(`/people/${personForm.id}`, { method: 'PUT', body: JSON.stringify(data) })
    setPersonForm(null)
    load()
  }
  async function changeStatus(status) {
    await api(`/people/${statusTarget.id}/status`, { method: 'PATCH', body: JSON.stringify({ status }) })
    setStatusTarget(null)
    load()
  }
  async function del(row) { if (confirm('Xóa người này?')) { await api(`/people/${row.id}`, { method: 'DELETE' }); load() } }
  return <section>
    <h2>Danh sách</h2>
    <div className="toolbar">
      <input placeholder="Tìm tên" value={filters.search} onChange={e=>setFilters({...filters, search:e.target.value})}/>
      <select value={filters.class_name} onChange={e=>setFilters({...filters, class_name:e.target.value})}><option>Tất cả</option>{classes.map(c=><option key={c}>{c}</option>)}</select>
      <select value={filters.status} onChange={e=>setFilters({...filters, status:e.target.value})}>{['Tất cả', ...STATUSES].map(s=><option key={s}>{s}</option>)}</select>
      <button onClick={load}>Lọc</button>
      {canEdit && <button onClick={openAdd}>Thêm người</button>}
      {user.role==='admin' && <label className="file-btn">Import Word<input type="file" accept=".docx" onChange={importWord}/></label>}
    </div>
    <DataTable
      columns={[
        {key:'stt',label:'STT'},
        {key:'name',label:'Họ tên'},
        {key:'class_name',label:'Lớp'},
        {key:'tick_count',label:'Số lần'},
        {key:'status',label:'Trạng thái', render: row => <span className={`status-chip status-${STATUS_CLASS[row.status] || 'unknown'}`}>{row.status}</span>},
        {key:'note',label:'Ghi chú'}
      ]}
      rows={rows}
      renderActions={canEdit ? row => <div className="actions"><button onClick={()=>openEdit(row)}>Sửa</button><button onClick={()=>setStatusTarget(row)}>Đổi trạng thái</button>{user.role === 'admin' && <button className="danger" onClick={()=>del(row)}>Xóa</button>}</div> : null}
    />
    {personForm && <Modal title={personForm.mode === 'add' ? 'Thêm người' : 'Sửa người'} onClose={()=>setPersonForm(null)}>
      <form className="form-grid" onSubmit={savePerson}>
        <label>STT<input type="number" value={personForm.data.stt} onChange={e=>setPersonForm({...personForm, data:{...personForm.data, stt:e.target.value}})}/></label>
        <label>Họ tên<input required value={personForm.data.name} onChange={e=>setPersonForm({...personForm, data:{...personForm.data, name:e.target.value}})}/></label>
        <label>Lớp<input required value={personForm.data.class_name} onChange={e=>setPersonForm({...personForm, data:{...personForm.data, class_name:e.target.value}})}/></label>
        <label>Số lần<input type="number" min="0" value={personForm.data.tick_count} onChange={e=>setPersonForm({...personForm, data:{...personForm.data, tick_count:e.target.value}})}/></label>
        <label>Trạng thái<select value={personForm.data.status} onChange={e=>setPersonForm({...personForm, data:{...personForm.data, status:e.target.value}})}>{STATUSES.map(s=><option key={s}>{s}</option>)}</select></label>
        <label>Ghi chú<input value={personForm.data.note} onChange={e=>setPersonForm({...personForm, data:{...personForm.data, note:e.target.value}})}/></label>
        <div className="row"><button className="primary">Lưu</button><button type="button" onClick={()=>setPersonForm(null)}>Hủy</button></div>
      </form>
    </Modal>}
    {statusTarget && <Modal title={`Đổi trạng thái: ${statusTarget.name}`} onClose={()=>setStatusTarget(null)}>
      <div className="status-picker">{STATUSES.map(status => <button key={status} className={`status-chip status-${STATUS_CLASS[status]}`} onClick={()=>changeStatus(status)}>{status}</button>)}</div>
    </Modal>}
  </section>
}
