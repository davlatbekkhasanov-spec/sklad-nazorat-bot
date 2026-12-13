# Folder assignment drift (2026-12-13)

## Cause

`main` shipped **178 folders / 6 employees** from legacy `ASSIGNMENTS_CURRENT.txt` plus `scripts/build_groups_xlsx.py` `MANUAL_TRANSFERS` (post–REDISTRIBUTION overrides). The user source of truth **Номенклатура.0.2 (4).xlsx** defines **184 folders / 7 employees** (incl. Shodiboev Shuxrat).

Branch `cursor/folders-sync-c1dc` already matched Excel exactly; that work never merged to `main`. Production SQLite (`assignments`) mirrored stale `groups.xlsx` on deploy (startup `sync_assignments_from_excel`).

## Pre-fix diff (Excel vs repo/DB snapshot)

| Source | Folders | Employees |
|--------|---------|-----------|
| Excel | 184 | 7 |
| main groups.xlsx / ASSIGNMENTS_CURRENT | 178 | 6 |
| SQLite (178 rows, old layout) | 178 | 6 |

135 folder→employee mismatches; 9 missing; 3 extra (renamed folders).

## Fix

- Restore `groups.xlsx`, `ASSIGNMENTS_CURRENT.txt`, `scripts/import_nomenclature_xlsx.py` from nomenclature Excel.
- Add `CANONICAL_SHUXRAT` to `ACTIVE_SKLAD_EMPLOYEE_NAMES` + default password (otherwise `_migrate_deactivate_legacy_staff` would deactivate Shuxrat after sync).
- Copy Excel to `tools/Номенклатура.0.2 (4).xlsx`.
- Deploy `0ab233d2-bfbc-4776-bf99-79fcdb20925d` (SUCCESS) → startup `sync_assignments_from_excel`.
- Post-deploy SSH verify: `tools/diff_assignments_db.py` → 184 assignments, 0 mismatches vs `groups.xlsx`.