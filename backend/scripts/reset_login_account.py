import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.auth import hash_password
from app.database import SessionLocal, create_all
from app.models import User


USERNAME = "DTYNS"
PASSWORD = "040820044@"
FULL_NAME = "DTYNS"


def main():
    create_all()
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == USERNAME).first()
        if user is None:
            user = User(username=USERNAME)
            db.add(user)
        user.full_name = FULL_NAME
        user.password_hash = hash_password(PASSWORD)
        user.role = "admin"
        user.is_active = True
        user.must_change_password = False
        db.commit()
        print("Đã tạo/reset tài khoản DTYNS thành công.")
        print("Tên đăng nhập: DTYNS")
        print("Mật khẩu: 040820044@")
    finally:
        db.close()


if __name__ == "__main__":
    main()
