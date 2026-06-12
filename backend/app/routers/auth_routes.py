from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .. import schemas
from ..auth import audit_log, create_access_token, get_current_user, hash_password, verify_password
from ..database import get_db
from ..models import User


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=schemas.Token)
def login(data: schemas.LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user:
        raise HTTPException(status_code=401, detail="Sai tài khoản hoặc mật khẩu")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Tài khoản bị khóa")
    if not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Sai tài khoản hoặc mật khẩu")
    token = create_access_token({"sub": user.username, "role": user.role})
    audit_log(db, request, user, "login", "user", user.id)
    db.commit()
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.post("/change-password")
def change_password(data: schemas.ChangePasswordRequest, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not verify_password(data.old_password, user.password_hash):
        from fastapi import HTTPException

        raise HTTPException(status_code=400, detail="Mật khẩu cũ không đúng")
    user.password_hash = hash_password(data.new_password)
    user.must_change_password = False
    audit_log(db, request, user, "change_password", "user", user.id)
    db.commit()
    return {"message": "Đã đổi mật khẩu"}


@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    audit_log(db, request, user, "logout", "user", user.id)
    db.commit()
    return {"message": "Đã đăng xuất"}
