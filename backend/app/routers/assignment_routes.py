from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from .. import assignment, schemas
from ..auth import audit_log, require_roles
from ..database import get_db
from ..models import User


router = APIRouter(prefix="/assignment", tags=["assignment"])


@router.post("/preview", response_model=list[schemas.PersonOut])
def preview(data: schemas.AssignmentPreviewRequest, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    return assignment.auto_select_people(db, data)


@router.post("/confirm")
def confirm(data: schemas.AssignmentConfirmRequest, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    try:
        mission = assignment.confirm_assignment(db, data, user)
        audit_log(db, request, user, "confirm_assignment", "mission", mission.id, data.mission_name)
        db.commit()
        return {"message": "Đã xác nhận công tác", "mission_id": mission.id}
    except Exception:
        db.rollback()
        raise
