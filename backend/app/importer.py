import re
from pathlib import Path

from sqlalchemy.orm import Session

from . import models


CLASS_NAMES = ["Thông tin", "ĐTYS", "Ra đa", "TCĐT", "TBĐT", "TĐHCH", "CĐT", "TBBKNL", "KTQ", "TPTN", "Phòng hóa"]


def clean(text):
    return re.sub(r"\s+", " ", (text or "").replace("\xa0", " ")).strip()


def to_int(value, default=0):
    match = re.search(r"-?\d+", clean(value))
    return int(match.group(0)) if match else default


def read_people_from_word(path):
    try:
        from docx import Document
    except ImportError as exc:
        raise RuntimeError("Thiếu python-docx") from exc
    path = Path(path)
    doc = Document(path)
    rows_out = []
    for table in doc.tables:
        rows = [[clean(cell.text) for cell in row.cells] for row in table.rows]
        if not rows:
            continue
        headers = [h.lower() for h in rows[0]]
        if not any("họ" in h.lower() or "ho" in h.lower() for h in headers):
            continue
        for row in rows[1:]:
            if len(row) < 3:
                continue
            name = clean(row[1])
            class_name = clean(row[2])
            if not name or not class_name:
                continue
            rows_out.append(
                {
                    "stt": to_int(row[0], None),
                    "name": name,
                    "class_name": class_name,
                    "tick_count": to_int(row[3], 0) if len(row) > 3 else 0,
                    "note": clean(row[4]) if len(row) > 4 else "",
                    "status": "Sẵn sàng",
                }
            )
    return rows_out


def import_word_to_db(db: Session, path):
    people = read_people_from_word(path)
    imported = skipped = 0
    for item in people:
        exists = db.query(models.Person).filter(models.Person.name == item["name"], models.Person.class_name == item["class_name"]).first()
        if exists:
            skipped += 1
            continue
        db.add(models.Person(**item))
        imported += 1
    db.commit()
    return {"read": len(people), "imported": imported, "skipped": skipped}
