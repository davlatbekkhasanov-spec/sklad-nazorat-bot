"""Folder owner + submission count snapshot. No secrets."""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from persist_data import resolve_db_path

DB = resolve_db_path(default_filename="sklad_bot.db")
NAMES = ["Микрофибры/тряпки", "Обучающие карточки"]


def main() -> None:
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    print("db", DB)
    for n in NAMES:
        c.execute("SELECT id, name FROM folders WHERE name=?", (n,))
        f = c.fetchone()
        if not f:
            c.execute(
                "SELECT id, name FROM folders WHERE name LIKE ? OR name LIKE ?",
                (f"%{n}%", f"%{n.split('/')[0]}%"),
            )
            print("MISSING", n, "candidates", [dict(r) for r in c.fetchall()])
            continue
        fid = int(f["id"])
        c.execute(
            """
            SELECT e.name FROM assignments a
            JOIN employees e ON e.id = a.employee_id
            WHERE a.folder_id = ?
            """,
            (fid,),
        )
        owners = [r[0] for r in c.fetchall()]
        c.execute("SELECT COUNT(*) AS n FROM submissions WHERE folder_id=?", (fid,))
        sc = int(c.fetchone()["n"])
        print(f"folder_id={fid} name={f['name']!r} owner={owners} submissions={sc}")


if __name__ == "__main__":
    main()
    sys.exit(0)