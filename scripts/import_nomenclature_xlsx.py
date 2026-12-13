"""Номенклатура Excel → groups.xlsx + ASSIGNMENTS_CURRENT.txt."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT_XLSX = ROOT / "groups.xlsx"
OUT_TXT = ROOT / "ASSIGNMENTS_CURRENT.txt"

SHORT_TO_SKLAD: dict[str, str] = {
    "асадбек": "Ражабов Асадбек",
    "даврбек": "Давронов Дарвбек",
    "дильноза": "Azatova Dilnoza",
    "зиёд": "Равшанов Зиёдулло",
    "зиед": "Равшанов Зиёдулло",
    "муслим": "Тохиров Муслимбек",
    "шохжахон": "Ibodullaev Shoxijaxon",
    "шухрат": "Shodiboev Shuxrat",
}


def strip_folder_name(raw: str) -> str:
    s = (raw or "").strip()
    if not s or s.lower() == "nan":
        return ""
    s = re.sub(r"^\d+\.", "", s).strip()
    return s


def resolve_assignee(raw: str) -> str | None:
    key = (raw or "").strip().lower()
    if not key or key == "nan":
        return None
    return SHORT_TO_SKLAD.get(key)


def is_skip_folder(name: str) -> bool:
    if not name:
        return True
    if name.endswith(":"):
        return True
    if name.lower().startswith("процессные"):
        return True
    return False


def parse_nomenclature(path: Path) -> dict[str, str]:
    df = pd.read_excel(path)
    if df.shape[1] < 2:
        raise SystemExit("Expected at least 2 columns (folder, assignee)")
    mapping: dict[str, str] = {}
    for _, row in df.iterrows():
        folder = strip_folder_name(str(row.iloc[0]))
        if is_skip_folder(folder):
            continue
        emp = resolve_assignee(str(row.iloc[1]) if pd.notna(row.iloc[1]) else "")
        if not emp:
            continue
        mapping[folder] = emp
    return mapping


def write_summary(mapping: dict[str, str], path: Path) -> None:
    by_emp: dict[str, list[str]] = {}
    for folder, emp in sorted(mapping.items(), key=lambda x: x[0]):
        by_emp.setdefault(emp, []).append(folder)
    lines = [
        "SKLAD — HOZIRGI PAPKA TAQSIMOTI (groups.xlsx)",
        "=" * 60,
        "",
    ]
    total = 0
    for emp in sorted(by_emp.keys()):
        folders = by_emp[emp]
        total += len(folders)
        lines.append(f"{emp} — {len(folders)} ta papka")
        lines.append("-" * 40)
        for i, f in enumerate(folders, 1):
            lines.append(f"  {i:2d}. {f}")
        lines.append("")
    lines.append(f"JAMI: {len(by_emp)} xodim, {total} papka")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if not src or not src.is_file():
        raise SystemExit("Usage: import_nomenclature_xlsx.py <path-to-nomenclature.xlsx>")

    mapping = parse_nomenclature(src)
    if not mapping:
        raise SystemExit(f"No folder assignments parsed from {src}")

    rows = [
        {"Наименование": folder, "Центральный склад": emp}
        for folder, emp in sorted(mapping.items(), key=lambda x: x[0])
    ]
    pd.DataFrame(rows).to_excel(OUT_XLSX, index=False)
    write_summary(mapping, OUT_TXT)
    print(f"Wrote {OUT_XLSX} ({len(rows)} folders)")
    for emp in sorted({r["Центральный склад"] for r in rows}):
        n = sum(1 for r in rows if r["Центральный склад"] == emp)
        print(f"  {emp}: {n}")


if __name__ == "__main__":
    main()