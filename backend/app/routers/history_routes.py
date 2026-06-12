from datetime import datetime

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from .. import crud, exporter, schemas
from ..auth import audit_log, require_admin_password, require_roles
from ..database import get_db
from ..models import Mission, MissionAssignment, User


router = APIRouter(prefix="/history", tags=["history"])


def parse_date(value):
    return datetime.fromisoformat(value) if value else None


@router.get("")
def history(from_date: str = "", to_date: str = "", class_name: str = "Tất cả", mission_name: str = "", person_name: str = "", db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager", "viewer"))):
    rows = crud.history_query(db, parse_date(from_date), parse_date(to_date), class_name, mission_name, person_name).all()
    return [dict(r._mapping) for r in rows]


@router.get("/export-csv")
def export_csv(from_date: str = "", to_date: str = "", class_name: str = "Tất cả", mission_name: str = "", person_name: str = "", db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager", "viewer"))):
    content = exporter.history_csv(db, from_date=parse_date(from_date), to_date=parse_date(to_date), class_name=class_name, mission_name=mission_name, person_name=person_name)
    return Response(content, media_type="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename=lich_su_c358.csv"})


@router.get("/export-xlsx")
def export_xlsx(db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager", "viewer"))):
    return {"message": "Dùng /api/admin/export-all để xuất Excel tổng hợp trên bản hiện tại"}


@router.delete("")
def delete_history(data: schemas.AdminPasswordRequest, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    require_admin_password(db, user, data.password)
    db.query(MissionAssignment).delete()
    db.query(Mission).delete()
    audit_log(db, request, user, "delete_history", "history", "")
    db.commit()
    return {"message": "Đã xóa lịch sử"}
