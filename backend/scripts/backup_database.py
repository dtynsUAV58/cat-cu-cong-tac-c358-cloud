import os
import subprocess
from datetime import datetime
from pathlib import Path


def main():
    database_url = os.getenv("DATABASE_URL")
    backup_dir = Path(__file__).resolve().parents[2] / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    if not database_url:
        print("Thiếu DATABASE_URL")
        return
    out = backup_dir / f"postgres_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql"
    subprocess.run(["pg_dump", database_url, "-f", str(out)], check=True)
    print(f"Đã backup: {out}")


if __name__ == "__main__":
    main()
