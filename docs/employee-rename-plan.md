# Employee roster change plan (IDs pending)

**Status:** **implemented** 2026-12-08 — IDs applied, pushed, Railway deploy per coordinator run.

**Spelling note:** user confirmed **Rajabov Asadbek** (not Radjabov) and **Shodiboev Shuxrat** (not Shukhrat).

| Person | TG ID | Sklad password |
|--------|-------|----------------|
| Davronov Davrbek | 6510829704 | 540927 (unchanged slot) |
| Rajabov Asadbek | 2051507685 | 431205 |
| Shodiboev Shuxrat | 2053863653 | **718304** (new separate row; not Yunus slot) |
| Sagdullaev Yunus (restored) | **6991673998** | hub PIN **1111**; sklad inactive (no folders) |

**Correction (2026-12-08):** Yunus must **not** be replaced on row `6991673998`. Shuxrat is a **separate** `employees` row / registry entry.

**Prepared:** 2026-12-08 (Asia/Tashkent)

## Summary of roster changes

| Slot | Outgoing (current) | Incoming (new) | Keep folder assignments |
|------|-------------------|----------------|-------------------------|
| 1 | Mustafoev Abdullo | **Davronov Davrbek** | Yes — 28 sklad folders (Abdullo block) |
| 2 | Rajabboev Pulat (+ Pulat / Tuvalov-Farrux aliases) | **Radjabov Asadbek** (Раджабов Асадбек) | Yes — 29 sklad folders (Pulat block) |
| 3 | Reclaim inactive account **or** new row | **Shodiboev Shukhrat** | TBD — see [Third slot](#third-slot-shodiboev-shukhrat) |

Naming convention (match existing codebase):

- **Hub / bots / SQLite metrics:** Latin canonical `Family Given` (e.g. `Radjabov Asadbek`).
- **Sklad Excel + DB display:** Cyrillic where others use it — e.g. `Давронов Дарвбек`, `Раджабов Асадбек` (mirror `Мустафоев Абдулло` / `Ражаббоев Пулат`).

---

## Current Telegram IDs (before user supplies new IDs)

### Mustafoev Abdullo → Davronov Davrbek

| Field | Value |
|-------|--------|
| **Current canonical TG** | `6931958983` (`ABDULLO_TG_ID`) |
| **Legacy TG mapped → current** | `5603088321` → `6931958983` (in `sklad-nazorat-bot` / hub `LEGACY_TG_ID_MAP`) |
| **Canonical name constant** | `CANONICAL_ABDULLO = "Mustafoev Abdullo"` |
| **Sklad DB / xlsx name** | `Мустафоев Абдулло` |
| **Default sklad password** | `540927` |

### Rajabboev Pulat → Radjabov Asadbek

| Field | Value |
|-------|--------|
| **Current canonical TG** | `7987730795` (`PULAT_TG_ID`) |
| **Legacy TG mapped → current** | `7703650930` → `7987730795` |
| **Canonical name constant** | `CANONICAL_PULAT = "Rajabboev Pulat"` |
| **Sklad DB / xlsx name** | `Ражаббоев Пулат` |
| **Default sklad password** | `431205` |
| **Aliases to retire (keep as legacy keys only)** | `Rahabboev Pulat`, `Rajabboev Pulat`, `Tuvalov Farrux`, `Тувалов Фаррух`, `pulat`, `farrux`, … |

### Pending from user (block deploy)

Send in chat, in order:

1. Davronov Davrbek — `telegram_id`
2. Radjabov Asadbek — `telegram_id`
3. Shodiboev Shukhrat — `telegram_id`

After receipt: put each new ID on the **same logical slot** (reuse row / constants), add **old** IDs to `LEGACY_TG_ID_MAP` pointing at the new canonical ID (same pattern as Shoxijaxon / Pulat migrations).

---

## Third slot: Shodiboev Shukhrat

### Recommended: reuse **Sagdullaev Yunus** row

| Evidence | Detail |
|----------|--------|
| Sklad | `bot.py` comment: *«Sagdullaev — papka yo'q, ro'yxatdan chiqarilgan»*; not in `ACTIVE_SKLAD_EMPLOYEE_NAMES` (6 active counters). |
| Sklad DB migration | `LEGACY_INACTIVE_EMPLOYEE_NAMES` includes `Sagdullaev Yunus` / `Сагдуллаев Юнус` → `is_active=0`, `telegram_id=NULL`. |
| Hub registry | `TG_EMPLOYEE[6991673998] = "Sagdullaev Yunus"` still present; listed in `hub_reports_sync.EMPLOYEES`, `davlat-yordamchi-bot/bot.py` team lists, `analytics_queries.py`, `dmboard_watch.py`. |
| Face-ID | `face-id-bot/data/employees.json` key `6991673998` — Yunus Sagdullaev (active staff file; separate update needed). |

**Plan A (preferred):** On deploy, **reactivate** the existing `employees` row whose name is `Sagdullaev Yunus` / `Сагдуллаев Юнус` (or the single inactive row with no folders): `UPDATE` name → `Shodiboev Shukhrat` (and Cyrillic sklad label if used), `is_active=1`, `telegram_id=<new_id>`, new password in `DEFAULT_PASSWORDS`. Remove Yunus from active hub employee lists; add Shukhrat. **No folder redistribution** unless product assigns folders later.

### Alternate inactive rows (sklad SQLite only)

| Name | Notes |
|------|--------|
| **Ruziboev Sindor** (+ variants) | Deactivated by `_migrate_dilnoza_replaces_sindor`; assignments merged into Dilnoza. Row exists with `is_active=0`, `telegram_id=NULL`. Reuse only if product accepts “Sindor slot” semantics (historical hub scores tied to Sindor / Dilnoza legacy). |
| **Legacy English/Latin duplicates** | Tuvalov, Umid, Ozodbek, Diyorbek, Oxunjon, etc. — already in `LEGACY_INACTIVE_EMPLOYEE_NAMES`. Poor choice for a new person (messy history). |

### Plan B (if no reusable row in production DB)

Insert new `employees` row: `name` = `Shodiboev Shukhrat`, `role=employee`, `is_active=1`, `telegram_id=<new_id>`, `password` = new random default; **0 folders** until `ASSIGNMENTS_CURRENT.txt` / admin assigns. Add to `ACTIVE_SKLAD_EMPLOYEE_NAMES`, `TG_EMPLOYEE`, and hub `EMPLOYEES` lists.

**Pre-deploy check (Railway / persisted volume):** run read-only SQL on production sklad DB:

```sql
SELECT id, name, is_active, telegram_id FROM employees
WHERE name LIKE '%Yunus%' OR name LIKE '%Sindor%' OR name LIKE '%Юнус%' OR name LIKE '%Синдор%'
ORDER BY id;
```

---

## Repositories and files to change

Source of truth for IDs and canonical names: **`davlat-yordamchi-bot/employee_registry.py`** (richest: hub history, `is_female_employee`, sklad migrate helpers). Other bots carry **copies** — they must stay in sync (today there is no automated sync script in-repo; either copy manually or add a one-off sync step).

### `employee_registry.py` (11 copies)

Update constants, `TG_EMPLOYEE`, `EMPLOYEE_NAME_ALIASES`, `SHORT_NAME_ALIASES`, legacy name sets, `canonical_employee_name` / `sklad_employee_name`, and `LEGACY_TG_ID_MAP` when IDs arrive.

| Repository | Path |
|------------|------|
| davlat-yordamchi-bot | `employee_registry.py` |
| sklad-nazorat-bot | `employee_registry.py` |
| OmborgaKiritishBot | `employee_registry.py` |
| ombor_service_bot | `employee_registry.py` |
| ishxona-nazorat-bot | `employee_registry.py` |
| martekovka-bot | `employee_registry.py` |
| yuk-jarayoni-bot | `employee_registry.py` |
| inventarizatsiya | `bot/employee_registry.py` |
| mesta-nazorat-bot | `bot/employee_registry.py` |
| -navbatchi_control_bot | `employee_registry.py` |
| kanstik_tekshiruv_bot | `app/employee_registry.py` (**verify** — historically mapped Abdullo to `DIYORBEK_TG_ID`; align with hub before deploy) |

Suggested constant renames (implementation detail when coding):

- `CANONICAL_ABDULLO` / `ABDULLO_TG_ID` → `CANONICAL_DAVRBEK` / `DAVRBEK_TG_ID` (keep old names as legacy aliases → same TG).
- `CANONICAL_PULAT` / `PULAT_TG_ID` → `CANONICAL_ASADBEK` / `ASADBEK_TG_ID`.
- New: `CANONICAL_SHUKHRAT` / `SHUKHRAT_TG_ID` (slot from Yunus or new row).

### sklad-nazorat-bot (DB + UI + xlsx)

| File | Changes |
|------|---------|
| `groups.xlsx` | Replace employee column names: `Мустафоев Абдулло` → `Давронов Дарвбек`, `Ражаббоев Пулат` → `Раджабов Асадбек`. |
| `ASSIGNMENTS_CURRENT.txt` | Same header renames for the two blocks; add Shukhrat section if folders assigned. |
| `scripts/build_groups_xlsx.py` | Update `FARRUX` / `PULAT` labels and any `MANUAL_TRANSFERS` keys if display names change. |
| `bot.py` | `ACTIVE_SKLAD_EMPLOYEE_NAMES`, `DEFAULT_PASSWORDS`, `SKLAD_DB_CANONICAL_NAMES`, `LEGACY_INACTIVE_EMPLOYEE_NAMES` (append old Abdullo/Pulat/Yunus names). |
| `bot.py` migrations | New startup migrations (mirror `_migrate_shoxijaxon_telegram` / `_migrate_canonical_db_names`): rename active rows, set new `telegram_id`, deactivate duplicate legacy name rows. |
| `REDISTRIBUTION.md` | Document roster change (optional but useful). |
| `employee_registry.py` | `SKLAD_*` display strings, `migrate_sqlite_employee_row` if Pulat rename path is reused for Asadbek. |

Persisted SQLite on Railway: migrations run on bot start — no manual SQL required if migrations are correct.

### davlat-yordamchi-bot (hub)

| File | Changes |
|------|---------|
| `employee_registry.py` | Primary registry update + `LEGACY_TG_ID_MAP`. |
| `hub_reports_sync.py` | `EMPLOYEES` list: replace three names; ensure `employee_for_tg` resolves. |
| `analytics_queries.py` | Employee name lists. |
| `bot.py` | Team rosters, demo passwords map, help examples (optional text). |
| `dmboard_watch.py` / `dmboard_parse.py` | Display maps if keyed by old names. |
| `employee_photos.py` | Photo filename map entries. |
| `employee_tg_map.py` | Uses registry — usually no hardcoded names. |
| `hub_ingest.py` / `cross_bot_hub.py` | TG canonicalization via registry. |
| `tools/parse_paste_bulk.py` | Short-name → employee maps. |
| `tests/*` | Update fixtures referencing Abdullo/Pulat/Yunus (`test_hub_reports_sync.py`, `test_dmboard_*.py`, etc.). |

### Other bots (import `employee_registry` only)

After registry sync, redeploy Railway services for each repo that bundles its own copy:

- **OmborgaKiritishBot**, **ombor_service_bot**, **martekovka-bot**, **yuk-jarayoni-bot**, **ishxona-nazorat-bot**, **-navbatchi_control_bot**, **inventarizatsiya**, **mesta-nazorat-bot**, **kanstik_tekshiruv_bot**

No code changes beyond `employee_registry.py` unless grep finds hardcoded `Mustafoev` / `Rajabboev` / `Sagdullaev` strings.

### face-id-bot

| File | Changes |
|------|---------|
| `data/employees.json` | Rename staff keys or add new entries for three TG IDs; update `deviceName`, `photoFile`, `legacyStaffKeys` (old IDs → new). |
| `lib/legacy-staff.mjs` | If Abdullo/Pulat keys referenced for attendance merge. |

### Reference: hub bot audit doc

Project doc `docs/khub-bots-audit.md` (store `bc-021aa541-9498-4a72-ac86-eac489c974c0`) was **not available on the prep machine**; the table above was rebuilt from local `C:\Users\E-MaxPCShop\Documents\GitHub\*` clones. Reconcile with that audit before deploy.

---

## Implementation sequence (after 3 IDs received)

1. **Registry:** Update `davlat-yordamchi-bot/employee_registry.py`; propagate to all 10 other copies; run grep for hardcoded old names.
2. **Legacy map:** For each person, `LEGACY_TG_ID_MAP[old_current_id] = new_id` (and any prior legacy IDs already on that slot).
3. **sklad-nazorat-bot:** Code + `ASSIGNMENTS_CURRENT.txt` + regenerate `groups.xlsx`; commit on feature branch.
4. **Hub lists:** `hub_reports_sync.EMPLOYEES`, `analytics_queries`, `bot.py` rosters, face-id JSON.
5. **Tests:** `davlat-yordamchi-bot` / `sklad-nazorat-bot` test suites locally or CI.
6. **Railway:** Deploy hub first, then sklad, then satellite bots (order avoids TG mismatch during a live cycle). **Railway-only — no local bot server.**
7. **Verify:** Each employee logs in with existing password (or reset via admin); sklad group report shows new Cyrillic names; hub daily card shows new Latin names; `get_employee_by_tg(new_id)` returns one active row each.

---

## Out of scope until IDs arrive

- No git push, no Railway deploy, no production DB writes.
- Folder redistribution for Shukhrat (unless user specifies folders).
- Disabling old Telegram accounts (user may still have old phones until cutover).

---

## Quick grep commands (pre-flight before PR)

Run from `Documents\GitHub`:

```powershell
rg -l "Mustafoev Abdullo|Rajabboev Pulat|Sagdullaev Yunus|Мустафоев|Ражаббоев|CANONICAL_ABDULLO|CANONICAL_PULAT" --glob "!**/.git/**"
```

Replace hits intentionally: production strings → new names; tests → updated fixtures; legacy alias tables → keep old spellings mapping to new canonical names.