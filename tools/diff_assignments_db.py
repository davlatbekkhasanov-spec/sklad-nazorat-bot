"""Compare prod/local SQLite assignments to groups.xlsx. No secrets."""

from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from persist_data import resolve_db_path

EXCEL = ROOT / "groups.xlsx"
DB = Path(resolve_db_path(default_filename="sklad_bot.db"))


def load_excel() -> dict[str, str]:
    df = pd.read_excel(EXCEL)
    return {
        str(r["Наименование"]).strip(): str(r["Центральный склад"]).strip()
        for _, r in df.iterrows()
    }


def load_db() -> dict[str, str]:
    if not DB.is_file():
        raise SystemExit(f"DB not found: {DB}")
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    cur = conn.execute(
        """
        SELECT f.name AS folder_name, e.name AS employee_name
        FROM assignments a
        JOIN folders f ON f.id = a.folder_id
        JOIN employees e ON e.id = a.employee_id
        ORDER BY f.name
        """
    )
    rows = {r["folder_name"]: r["employee_name"] for r in cur.fetchall()}
    conn.close()
    return rows


def main() -> None:
    excel = load_excel()
    db = load_db()
    print(f"DB path: {DB}")
    print(f"Excel: {len(excel)} folders, {len(set(excel.values()))} employees")
    print(f"DB:    {len(db)} assignments, {len(set(db.values()))} employees")
    only_excel = set(excel) - set(db)
    only_db = set(db) - set(excel)
    wrong = [(f, excel[f], db[f]) for f in set(excel) & set(db) if excel[f] != db[f]]
    print(f"missing in DB: {len(only_excel)}")
    print(f"extra in DB: {len(only_db)}")
    print(f"wrong employee: {len(wrong)}")
    if only_excel:
        for x in sorted(only_excel)[:10]:
            print(f"  + {x} -> {excel[x]}")
    if only_db:
        for x in sorted(only_db)[:10]:
            print(f"  - {x} -> {db[x]}")
    if wrong:
        for t in wrong[:10]:
            print(f"  ! {t[0]} | excel: {t[1]} | db: {t[2]}")
    from collections import Counter

    print("\nDB counts:")
    for k, v in sorted(Counter(db.values()).items()):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()