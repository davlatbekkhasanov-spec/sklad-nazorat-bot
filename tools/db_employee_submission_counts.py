"""Per-employee submission and folder_mark counts (active cycle if any). No secrets."""
from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from persist_data import resolve_db_path

DB = resolve_db_path(default_filename="sklad_bot.db")


def main() -> None:
    path = os.path.abspath(DB)
    print("db_path", path)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT id, title, is_active FROM cycles WHERE is_active = 1 ORDER BY id DESC LIMIT 1")
    cycle = c.fetchone()
    if cycle:
        cid = int(cycle["id"])
        print("active_cycle", cid, cycle["title"], f"is_active={cycle['is_active']}")
    else:
        cid = None
        print("active_cycle NONE")
    c.execute("SELECT id, name FROM employees ORDER BY name")
    for emp in c.fetchall():
        eid = int(emp["id"])
        if cid is not None:
            subs = c.execute(
                "SELECT COUNT(*) AS n FROM submissions WHERE employee_id = ? AND cycle_id = ?",
                (eid, cid),
            ).fetchone()["n"]
            marks = c.execute(
                "SELECT COUNT(*) AS n FROM folder_marks WHERE employee_id = ? AND cycle_id = ?",
                (eid, cid),
            ).fetchone()["n"]
        else:
            subs = c.execute(
                "SELECT COUNT(*) AS n FROM submissions WHERE employee_id = ?", (eid,)
            ).fetchone()["n"]
            marks = c.execute(
                "SELECT COUNT(*) AS n FROM folder_marks WHERE employee_id = ?", (eid,)
            ).fetchone()["n"]
        print(f"employee id={eid} name={emp['name']!r} submissions={subs} folder_marks={marks}")
    conn.close()


if __name__ == "__main__":
    main()