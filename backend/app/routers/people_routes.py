import tempfile

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session

from .. import crud, importer, schemas
from ..auth import audit_log, get_current_user, require_roles
from ..database import get_db
from ..models import Person, User


router = APIRouter(prefix="/people", tags=["people"])


@router.get("", response_model=schemas.PeopleList)
def list_people(search: str = "", class_name: str = "Tất cả", status: str = "Tất cả", page: int = 1, page_size: int = 50, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items, total = crud.get_people(db, search, class_name, status, page, page_size)
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/classes")
def classes(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return crud.class_names(db)


@router.post("", response_model=schemas.PersonOut)
def create_person(data: schemas.PersonCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    person = crud.create_person(db, data)
    audit_log(db, request, user, "create_person", "person", person.id, person.name)
    db.commit()
    return person


@router.put("/{person_id}", response_model=schemas.PersonOut)
def update_person(person_id: int, data: schemas.PersonUpdate, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    person = crud.update_person(db, person_id, data)
    audit_log(db, request, user, "update_person", "person", person_id, person.name)
    db.commit()
    return person


@router.delete("/{person_id}")
def delete_person(person_id: int, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    crud.delete_person(db, person_id)
    audit_log(db, request, user, "delete_person", "person", person_id)
    db.commit()
    return {"message": "Đã xóa người"}


@router.patch("/{person_id}/status")
def patch_status(person_id: int, data: schemas.StatusPatch, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    person = db.get(Person, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Không tìm thấy người")
    person.status = data.status
    audit_log(db, request, user, "change_person_status", "person", person_id, data.status)
    db.commit()
    return {"message": "Đã đổi trạng thái"}


@router.patch("/{person_id}/tick")
def patch_tick(person_id: int, data: schemas.TickPatch, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    person = db.get(Person, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Không tìm thấy người")
    person.tick_count = data.tick_count
    audit_log(db, request, user, "change_person_tick", "person", person_id, str(data.tick_count))
    db.commit()
    return {"message": "Đã sửa tick"}


@router.post("/import-word")
async def import_word(request: Request, file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    result = importer.import_word_to_db(db, tmp_path)
    audit_log(db, request, user, "import_people_word", "people", "", str(result))
    db.commit()
    return result
