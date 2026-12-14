"""Active inventory cycle + submission/mark totals. No secrets."""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from persist_data import resolve_db_path

DB = resolve_db_path(default_filename="sklad_bot.db")


def main() -> None:
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute(
        "SELECT id, title, is_active, created_at FROM cycles ORDER BY id DESC LIMIT 5"
    )
    recent = [dict(r) for r in c.fetchall()]
    c.execute(
        "SELECT id, title, is_active, created_at FROM cycles WHERE is_active = 1 ORDER BY id DESC LIMIT 1"
    )
    active = c.fetchone()
    c.execute("SELECT COUNT(*) AS n FROM submissions")
    subs_total = int(c.fetchone()["n"])
    c.execute("SELECT COUNT(*) AS n FROM folder_marks")
    marks_total = int(c.fetchone()["n"])
    c.execute("SELECT COUNT(*) AS n FROM cycles")
    cycle_count = int(c.fetchone()["n"])

    if active:
        aid = int(active["id"])
        c.execute("SELECT COUNT(*) AS n FROM submissions WHERE cycle_id = ?", (aid,))
        subs_active = int(c.fetchone()["n"])
        c.execute("SELECT COUNT(*) AS n FROM folder_marks WHERE cycle_id = ?", (aid,))
        marks_active = int(c.fetchone()["n"])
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
        f"cycles={cycle_count}",
        f"submissions={subs_total}",
        f"folder_marks={marks_total}",
    )
    print("recent_cycles", recent)


if __name__ == "__main__":
    main()