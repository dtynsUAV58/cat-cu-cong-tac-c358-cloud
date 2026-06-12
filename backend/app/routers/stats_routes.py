from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import crud
from ..auth import require_roles
from ..database import get_db
from ..models import User


router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/overview")
def overview(db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager", "viewer"))):
    return crud.overview_stats(db)


@router.get("/by-class")
def by_class(db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager", "viewer"))):
    return crud.stats_by_class(db)


@router.get("/warnings")
def warnings(db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager", "viewer"))):
    data = crud.tick_warnings(db)
    return {
        "high": [{"id": p.id, "name": p.name, "class_name": p.class_name, "tick_count": p.tick_count} for p in data["high"]],
        "low": [{"id": p.id, "name": p.name, "class_name": p.class_name, "tick_count": p.tick_count} for p in data["low"]],
    }
