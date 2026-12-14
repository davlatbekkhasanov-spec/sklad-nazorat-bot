"""Active inventory cycle + submission/mark totals. No secrets."""
from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from persist_data import resolve_db_path

DB = resolve_db_path(default_filename="sklad_bot.db")


def counts(conn: sqlite3.Connection) -> dict[str, object]:
    c = conn.cursor()
    c.execute("SELECT COUNT(*) AS n FROM cycles")
    cycles = int(c.fetchone()["n"])
    c.execute("SELECT COUNT(*) AS n FROM submissions")
    subs = int(c.fetchone()["n"])
    c.execute("SELECT COUNT(*) AS n FROM folder_marks")
    marks = int(c.fetchone()["n"])
    c.execute(
        "SELECT id, title, is_active, created_at FROM cycles WHERE is_active = 1 ORDER BY id DESC LIMIT 1"
    )
    active = c.fetchone()
    return {"cycles": cycles, "submissions": subs, "folder_marks": marks, "active": active}


def main() -> None:
    print("db_path", os.path.abspath(DB), "bytes", os.path.getsize(DB) if os.path.isfile(DB) else 0)
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    snap = counts(conn)
    conn.close()
    active = snap["active"]
    if active:
        aid = int(active["id"])
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT COUNT(*) AS n FROM submissions WHERE cycle_id = ?", (aid,))
        subs_active = int(c.fetchone()["n"])
        c.execute("SELECT COUNT(*) AS n FROM folder_marks WHERE cycle_id = ?", (aid,))
        marks_active = int(c.fetchone()["n"])
        conn.close()
        print(
            "active_cycle",
            f"id={aid}",
            f"title={active['title']!r}",
            f"created_at={active['created_at']!r}",
            f"subs_cycle={subs_active}",
            f"marks_cycle={marks_active}",
        )
    else:
        print("active_cycle NONE")
    print(
        "totals",
        f"cycles={snap['cycles']}",
        f"submissions={snap['submissions']}",
        f"folder_marks={snap['folder_marks']}",
    )

    backup_dir = Path(os.path.dirname(os.path.abspath(DB))) / "backups"
    if backup_dir.is_dir():
        backups = sorted(backup_dir.glob("startup_*.db"), reverse=True)
        for bp in backups[:3]:
            bconn = sqlite3.connect(bp)
            bconn.row_factory = sqlite3.Row
            bs = counts(bconn)
            bconn.close()
            act = bs["active"]
            act_s = (
                f"id={act['id']} title={act['title']!r} created={act['created_at']!r}"
                if act
                else "NONE"
            )
            print(
                f"backup {bp.name}",
                f"cycles={bs['cycles']}",
                f"submissions={bs['submissions']}",
                f"marks={bs['folder_marks']}",
                f"active={act_s}",
            )


if __name__ == "__main__":
    main()