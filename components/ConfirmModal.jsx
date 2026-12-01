// components/ConfirmModal.jsx
export default function ConfirmModal({ message, onConfirm, onClose, confirmLabel = 'Xóa', confirmClass = 'btn-danger' }) {
  return (
    <div className="modal show d-block" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}>
      <div className="modal-dialog modal-dialog-centered modal-sm">
        <div className="modal-content">
          <div className="modal-body text-center py-4">
            <i className="bi bi-exclamation-triangle-fill text-warning fs-1 d-block mb-3" />
            <p className="mb-0">{message}</p>
          </div>
          <div className="modal-footer justify-content-center gap-2">
            <button className="btn btn-secondary" onClick={onClose}>Hủy</button>
            <button className={`btn ${confirmClass}`} onClick={onConfirm}>{confirmLabel}</button>
          </div>
        </div>
      </div>
    </div>
  )
}
