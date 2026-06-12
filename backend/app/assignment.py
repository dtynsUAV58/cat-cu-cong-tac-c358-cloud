import random
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from . import models, schemas
from .constants import READY_STATUS


BLOCK_NOTE_WORDS = ("ốm", "nghỉ", "bận", "miễn")


def _classes(class_names):
    if not class_names or "Tất cả" in class_names:
        return []
    return [c for c in class_names if c and c != "Tất cả"]


def last_assigned_ids(db: Session):
    last_mission_id = db.query(models.MissionAssignment.mission_id).order_by(models.MissionAssignment.mission_id.desc()).limit(1).scalar()
    if not last_mission_id:
        return set()
    return {r[0] for r in db.query(models.MissionAssignment.person_id).filter(models.MissionAssignment.mission_id == last_mission_id).all()}


def auto_select_people(db: Session, req: schemas.AssignmentPreviewRequest):
    classes = _classes(req.class_names)
    last_ids = last_assigned_ids(db) if req.avoid_last_assigned else set()
    query = db.query(models.Person).filter(models.Person.status == READY_STATUS)
    if classes:
        query = query.filter(models.Person.class_name.in_(classes))
    candidates = []
    for person in query.all():
        if person.id in last_ids:
            continue
        note = (person.note or "").lower()
        if req.ignore_unavailable_notes and any(word in note for word in BLOCK_NOTE_WORDS):
            continue
        candidates.append(person)
    if len(candidates) < req.number_of_people:
        raise HTTPException(status_code=400, detail=f"Chỉ có {len(candidates)} người đủ điều kiện")
    selected = []
    remaining = candidates[:]
    while len(selected) < req.number_of_people:
        min_tick = min(p.tick_count or 0 for p in remaining)
        same_tick = [p for p in remaining if (p.tick_count or 0) == min_tick]
        random.shuffle(same_tick)
        chosen = same_tick[: req.number_of_people - len(selected)]
        selected.extend(chosen)
        chosen_ids = {p.id for p in chosen}
        remaining = [p for p in remaining if p.id not in chosen_ids]
    return selected


def confirm_assignment(db: Session, req: schemas.AssignmentConfirmRequest, user):
    if not req.selected_person_ids:
        raise HTTPException(status_code=400, detail="Chưa chọn người")
    mission = models.Mission(
        mission_name=req.mission_name.strip(),
        mission_type=req.mission_type,
        tick_value=req.tick_value,
        created_by_user_id=user.id,
        created_by_username=user.username,
        note=req.note,
    )
    db.add(mission)
    db.flush()
    people = (
        db.query(models.Person)
        .filter(models.Person.id.in_(req.selected_person_ids))
        .with_for_update()
        .all()
    )
    if len(people) != len(set(req.selected_person_ids)):
        raise HTTPException(status_code=404, detail="Có người được chọn không còn tồn tại")
    now = datetime.utcnow()
    for person in people:
        tick_before = person.tick_count or 0
        tick_after = tick_before + req.tick_value
        db.add(
            models.MissionAssignment(
                mission_id=mission.id,
                person_id=person.id,
                person_name=person.name,
                class_name=person.class_name,
                tick_before=tick_before,
                tick_after=tick_after,
                assigned_at=now,
            )
        )
        person.tick_count = tick_after
        person.updated_at = now
    return mission
