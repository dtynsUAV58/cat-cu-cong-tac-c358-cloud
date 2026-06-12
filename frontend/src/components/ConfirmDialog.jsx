import Modal from './Modal.jsx'

export default function ConfirmDialog({ title, message, onConfirm, onClose }) {
  return <Modal title={title} onClose={onClose}><p>{message}</p><div className="row"><button className="danger" onClick={onConfirm}>Xác nhận</button><button onClick={onClose}>Hủy</button></div></Modal>
}
