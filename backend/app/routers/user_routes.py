from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .. import schemas
from ..auth import audit_log, hash_password, require_roles
from ..database import get_db
from ..models import User


router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[schemas.UserOut])
def list_users(db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    return db.query(User).order_by(User.id).all()


@router.post("", response_model=schemas.UserOut)
def create_user(data: schemas.UserCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    if data.role not in {"admin", "manager", "viewer"}:
        raise HTTPException(status_code=400, detail="Role không hợp lệ")
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=409, detail="Username đã tồn tại")
    obj = User(username=data.username, full_name=data.full_name, password_hash=hash_password(data.password), role=data.role, is_active=data.is_active)
    db.add(obj)
    db.flush()
    audit_log(db, request, user, "create_user", "user", obj.id, obj.username)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{user_id}", response_model=schemas.UserOut)
def update_user(user_id: int, data: schemas.UserUpdate, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    obj = db.get(User, user_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Không tìm thấy user")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, key, value)
    audit_log(db, request, user, "update_user", "user", obj.id)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{user_id}")
def delete_user(user_id: int, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    obj = db.get(User, user_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Không tìm thấy user")
    if obj.role == "admin" and db.query(User).filter(User.role == "admin").count() <= 1:
        raise HTTPException(status_code=400, detail="Không được xóa admin cuối cùng")
    db.delete(obj)
    audit_log(db, request, user, "delete_user", "user", user_id)
    db.commit()
    return {"message": "Đã xóa user"}


@router.patch("/{user_id}/role")
def change_role(user_id: int, role: str, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    obj = db.get(User, user_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Không tìm thấy user")
    obj.role = role
    audit_log(db, request, user, "change_user_role", "user", user_id, role)
    db.commit()
    return {"message": "Đã đổi role"}


@router.patch("/{user_id}/active")
def change_active(user_id: int, is_active: bool, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    obj = db.get(User, user_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Không tìm thấy user")
    obj.is_active = is_active
    audit_log(db, request, user, "change_user_active", "user", user_id, str(is_active))
    db.commit()
    return {"message": "Đã cập nhật trạng thái"}


@router.post("/{user_id}/reset-password")
def reset_password(user_id: int, data: schemas.ResetPasswordRequest, request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    obj = db.get(User, user_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Không tìm thấy user")
    obj.password_hash = hash_password(data.new_password)
    obj.must_change_password = True
    audit_log(db, request, user, "reset_password", "user", user_id)
    db.commit()
    return {"message": "Đã reset mật khẩu"}
