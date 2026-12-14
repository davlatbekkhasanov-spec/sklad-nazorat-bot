"""Quick SQLite row counts (no secrets)."""
import sys
from pathlib import Path

import sqlite3

ROOT = Path(__file__).resolve().parents[1]
path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sklad_bot.db"
conn = sqlite3.connect(path)
conn.row_factory = sqlite3.Row
tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print("path", path, "bytes", path.stat().st_size if path.is_file() else 0)
print("tables", tables)
for t in ("submissions", "folder_marks", "cycles", "assignments"):
    if t in tables:
        n = conn.execute(f"SELECT COUNT(*) AS n FROM {t}").fetchone()["n"]
        print(t, n)