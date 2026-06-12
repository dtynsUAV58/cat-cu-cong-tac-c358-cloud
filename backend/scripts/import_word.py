import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal, create_all
from app.importer import import_word_to_db


def main():
    if len(sys.argv) < 2:
        print('Cách dùng: python scripts/import_word.py "../../data/danh sách các lớp c358.docx"')
        raise SystemExit(1)
    create_all()
    db = SessionLocal()
    try:
        print(import_word_to_db(db, sys.argv[1]))
    finally:
        db.close()


if __name__ == "__main__":
    main()
