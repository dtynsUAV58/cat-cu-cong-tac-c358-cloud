import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal, create_all
from app.models import Mission, MissionAssignment, Person


def main():
    old_db = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("../../cong_tac_c358.db")
    if not old_db.exists():
        print(f"Không thấy database cũ: {old_db}")
        raise SystemExit(1)
    backup_dir = Path(__file__).resolve().parents[2] / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_path = backup_dir / f"old_sqlite_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    shutil.copy2(old_db, backup_path)

    create_all()
    new = SessionLocal()
    old = sqlite3.connect(old_db)
    old.row_factory = sqlite3.Row
    people_imported = people_skipped = history_imported = 0
    try:
        for row in old.execute("SELECT * FROM people"):
            exists = new.query(Person).filter(Person.name == row["name"], Person.class_name == row["class_name"]).first()
            if exists:
                people_skipped += 1
                continue
            new.add(Person(stt=row["stt"], name=row["name"], class_name=row["class_name"], tick_count=row["tick_count"], status=row["status"], note=row["note"] or ""))
            people_imported += 1
        new.commit()

        old_missions = {r["id"]: r for r in old.execute("SELECT * FROM missions")}
        for mid, m in old_missions.items():
            mission = Mission(mission_name=m["mission_name"], mission_type=m["mission_type"], tick_value=m["tick_value"], created_by_username="migrated", note=m["note"] or "")
            new.add(mission)
            new.flush()
            for a in old.execute("SELECT * FROM mission_assignments WHERE mission_id = ?", (mid,)):
                person = new.query(Person).filter(Person.name == a["person_name"], Person.class_name == a["class_name"]).first()
                if not person:
                    continue
                new.add(MissionAssignment(mission_id=mission.id, person_id=person.id, person_name=a["person_name"], class_name=a["class_name"], tick_before=a["tick_before"], tick_after=a["tick_after"]))
                history_imported += 1
        new.commit()
    finally:
        old.close()
        new.close()
    print({"people_imported": people_imported, "people_skipped": people_skipped, "history_imported": history_imported, "backup": str(backup_path)})


if __name__ == "__main__":
    main()
