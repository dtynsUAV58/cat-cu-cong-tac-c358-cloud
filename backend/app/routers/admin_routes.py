import shutil
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from .. import schemas
from ..auth import audit_log, require_admin_password, require_roles
from ..database import get_db
from ..models import AuditLog, Person, User


router = APIRouter(prefix="/admin", tags=["admin"])
BACKUP_DIR = Path(__file__).resolve().parents[3] / "backups"


@router.post("/reset-ticks")
def reset_ticks(data: schemas.AdminPasswordRequest, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    require_admin_password(db, user, data.password)
    db.query(Person).update({Person.tick_count: 0})
    audit_log(db, request, user, "reset_ticks", "people", "")
    db.commit()
    return {"message": "Đã reset tick"}


@router.get("/audit-logs")
def audit_logs(db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(500).all()
    return [
        {
            "id": r.id,
            "username": r.username,
            "action": r.action,
            "target_type": r.target_type,
            "target_id": r.target_id,
            "detail": r.detail,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.post("/backup")
def backup(db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    path = BACKUP_DIR / f"backup_note_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.txt"
    path.write_text("Với PostgreSQL online, hãy dùng backup managed của nhà cung cấp hoặc pg_dump.\n", encoding="utf-8")
    return {"message": "Đã tạo ghi chú backup", "path": str(path)}


@router.get("/export-all")
def export_all(db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    return {"message": "Có thể xuất CSV lịch sử và sao lưu PostgreSQL bằng pg_dump trên môi trường deploy"}
