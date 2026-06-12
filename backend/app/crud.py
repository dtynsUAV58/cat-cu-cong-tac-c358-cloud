from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session

from . import models, schemas
from .auth import hash_password
from .constants import VALID_STATUSES


ROLES = {"admin", "manager", "viewer"}


def ensure_default_admin(db: Session, username: str, password: str, full_name: str):
    """Create or reset the configured admin account without touching business data."""
    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        db.add(
            models.User(
                username=username,
                full_name=full_name or username,
                password_hash=hash_password(password),
                role="admin",
                is_active=True,
                must_change_password=False,
            )
        )
    else:
        user.full_name = user.full_name or full_name or username
        user.password_hash = hash_password(password)
        user.role = "admin"
        user.is_active = True
        user.must_change_password = False
    db.commit()


def create_default_admin_if_needed(db: Session, username: str, password: str, full_name: str):
    ensure_default_admin(db, username, password, full_name)


def get_people(db: Session, search="", class_name="Tất cả", status="Tất cả", page=1, page_size=50):
    query = db.query(models.Person)
    if search:
        query = query.filter(models.Person.name.ilike(f"%{search.strip()}%"))
    if class_name and class_name != "Tất cả":
        query = query.filter(models.Person.class_name == class_name)
    if status and status != "Tất cả":
        if status not in VALID_STATUSES:
            raise HTTPException(status_code=400, detail="Trạng thái không hợp lệ")
        query = query.filter(models.Person.status == status)
    total = query.count()
    items = (
        query.order_by(models.Person.class_name, models.Person.tick_count, models.Person.stt, models.Person.name)
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return items, total


def create_person(db: Session, data: schemas.PersonCreate):
    exists = db.query(models.Person).filter(models.Person.name == data.name, models.Person.class_name == data.class_name).first()
    if exists:
        raise HTTPException(status_code=409, detail="Người này đã tồn tại trong lớp")
    person = models.Person(**data.model_dump())
    db.add(person)
    db.commit()
    db.refresh(person)
    return person


def update_person(db: Session, person_id: int, data: schemas.PersonUpdate):
    person = db.get(models.Person, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Không tìm thấy người")
    for key, value in data.model_dump().items():
        setattr(person, key, value)
    person.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(person)
    return person


def delete_person(db: Session, person_id: int):
    person = db.get(models.Person, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Không tìm thấy người")
    db.delete(person)
    db.commit()


def class_names(db: Session):
    return [r[0] for r in db.query(models.Person.class_name).distinct().order_by(models.Person.class_name).all()]


def history_query(db: Session, from_date=None, to_date=None, class_name="Tất cả", mission_name="", person_name=""):
    query = (
        db.query(
            models.MissionAssignment.assigned_at,
            models.Mission.mission_name,
            models.Mission.mission_type,
            models.MissionAssignment.person_name,
            models.MissionAssignment.class_name,
            models.MissionAssignment.tick_before,
            models.MissionAssignment.tick_after,
            models.Mission.created_by_username,
        )
        .join(models.Mission, models.Mission.id == models.MissionAssignment.mission_id)
    )
    if from_date:
        query = query.filter(models.MissionAssignment.assigned_at >= from_date)
    if to_date:
        query = query.filter(models.MissionAssignment.assigned_at <= to_date)
    if class_name and class_name != "Tất cả":
        query = query.filter(models.MissionAssignment.class_name == class_name)
    if mission_name:
        query = query.filter(models.Mission.mission_name.ilike(f"%{mission_name}%"))
    if person_name:
        query = query.filter(models.MissionAssignment.person_name.ilike(f"%{person_name}%"))
    return query.order_by(models.MissionAssignment.assigned_at.desc(), models.MissionAssignment.id.asc())


def overview_stats(db: Session):
    total_people = db.query(models.Person).count()
    total_ticks = db.query(func.coalesce(func.sum(models.Person.tick_count), 0)).scalar() or 0
    avg_tick = db.query(func.coalesce(func.avg(models.Person.tick_count), 0)).scalar() or 0
    ready = db.query(models.Person).filter(models.Person.status == "Sẵn sàng").count()
    not_ready = total_people - ready
    max_person = db.query(models.Person).order_by(models.Person.tick_count.desc(), models.Person.name).first()
    min_person = db.query(models.Person).order_by(models.Person.tick_count.asc(), models.Person.name).first()
    return {
        "total_people": total_people,
        "total_ticks": int(total_ticks),
        "avg_tick": float(avg_tick),
        "ready_count": ready,
        "not_ready_count": not_ready,
        "max_person": f"{max_person.name} ({max_person.tick_count})" if max_person else "",
        "min_person": f"{min_person.name} ({min_person.tick_count})" if min_person else "",
    }


def stats_by_class(db: Session):
    classes = class_names(db)
    rows = []
    for cls in classes:
        people = db.query(models.Person).filter(models.Person.class_name == cls)
        total = people.count()
        total_ticks = people.with_entities(func.coalesce(func.sum(models.Person.tick_count), 0)).scalar() or 0
        avg_tick = people.with_entities(func.coalesce(func.avg(models.Person.tick_count), 0)).scalar() or 0
        most = people.order_by(models.Person.tick_count.desc(), models.Person.name).first()
        least = people.order_by(models.Person.tick_count.asc(), models.Person.name).first()
        rows.append(
            {
                "class_name": cls,
                "total_people": total,
                "total_ticks": int(total_ticks),
                "avg_tick": float(avg_tick),
                "most_person": f"{most.name} ({most.tick_count})" if most else "",
                "least_person": f"{least.name} ({least.tick_count})" if least else "",
            }
        )
    return rows


def tick_warnings(db: Session, delta=2):
    avg_tick = db.query(func.coalesce(func.avg(models.Person.tick_count), 0)).scalar() or 0
    high = db.query(models.Person).filter(models.Person.tick_count > avg_tick + delta).order_by(models.Person.tick_count.desc()).all()
    low = db.query(models.Person).filter(models.Person.tick_count < max(avg_tick - delta, 0)).order_by(models.Person.tick_count.asc()).all()
    return {"high": high, "low": low}
