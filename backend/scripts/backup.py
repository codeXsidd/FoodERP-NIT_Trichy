"""Safe SQLite online backup utility for FoodERP-NITTrichy."""

import sqlite3
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "fooderp.db"
BACKUP_DIR = BASE_DIR / "data" / "backups"


def create_backup() -> Path:
    """Create a timestamped hot backup of the SQLite database using sqlite3.backup()."""
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database file not found at {DB_PATH}")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"fooderp_{timestamp}.db"

    src_conn = sqlite3.connect(str(DB_PATH))
    dst_conn = sqlite3.connect(str(backup_path))
    try:
        with dst_conn:
            src_conn.backup(dst_conn)
        print(f"Backup created successfully: {backup_path}")
        return backup_path
    finally:
        dst_conn.close()
        src_conn.close()


if __name__ == "__main__":
    create_backup()
