import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.auth import hash_password
from app.database import SessionLocal, create_all
from app.models import User


def main():
    username = input("Username admin: ").strip() or "DTYNS"
    full_name = input("Họ tên: ").strip() or "DTYNS"
    password = input("Mật khẩu: ").strip() or "040820044@"
    create_all()
    db = SessionLocal()
    try:
        if db.query(User).filter(User.username == username).first():
            print("Username đã tồn tại")
            return
        db.add(User(username=username, full_name=full_name, role="admin", password_hash=hash_password(password), must_change_password=True))
        db.commit()
        print("Đã tạo admin")
    finally:
        db.close()


if __name__ == "__main__":
    main()
