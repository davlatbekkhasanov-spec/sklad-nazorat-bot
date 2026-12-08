"""One-off: patch employee_registry.py for Dec 2026 roster. Run from any repo root."""
from __future__ import annotations

import re
import sys
from pathlib import Path

DAVRBEK_TG = 6510829704
ASADBEK_TG = 2051507685
SHUXRAT_TG = 2053863653
OLD_ABDULLO_TG = 6931958983
OLD_PULAT_TG = 7987730795
OLD_YUNUS_TG = 6991673998

HEADER = '''"""Barcha botlar uchun yagona xodim → Telegram ID."""

from __future__ import annotations

import re

DAVRBEK_TG_ID = 6510829704
CANONICAL_DAVRBEK = "Davronov Davrbek"
ABDULLO_TG_ID = DAVRBEK_TG_ID
CANONICAL_ABDULLO = "Mustafoev Abdullo"
ABDULLO_LEGACY_TG_ID = ABDULLO_TG_ID

ASADBEK_TG_ID = 2051507685
CANONICAL_ASADBEK = "Rajabov Asadbek"
PULAT_TG_ID = ASADBEK_TG_ID
CANONICAL_PULAT = "Rajabboev Pulat"

SHUXRAT_TG_ID = 2053863653
CANONICAL_SHUXRAT = "Shodiboev Shuxrat"
YUNUS_LEGACY_TG_ID = 6991673998

SHOXIJAXON_TG_ID = 8922128075
CANONICAL_SHOXIJAXON = "Ibodullaev Shoxijaxon"
OXUNJON_TG_ID = 8663341753
SINDOR_LEGACY_TG_ID = 8547365654
DILNOZA_TG_ID = 1174833646
CANONICAL_DILNOZA = "Azatova Dilnoza"

DIYORBEK_LEGACY_TG_ID = 5603088321
DIYORBEK_TG_ID = DIYORBEK_LEGACY_TG_ID
CANONICAL_DIYORBEK = "Zaynitdinov Diyorbek"
BEHZOD_LEGACY_TG_ID = 5868453167
CANONICAL_BEHZOD = "Ganiev Behzod"
REPLACEMENT_HISTORY_FROM = "2026-08-21"
RETURN_DAY_ISO = "2026-10-27"
DAURBEK_TG_ID = 1800401851
CANONICAL_DAURBEK = "Anvarov Daurbek"
TULQIN_LEGACY_TG_ID = 6001619806

TUVALOV_FARRUX_TG_ID = PULAT_TG_ID
CANONICAL_TUVALOV = CANONICAL_ASADBEK
OZODBEK_TG_ID = SHOXIJAXON_TG_ID
CANONICAL_OZODBEK = CANONICAL_SHOXIJAXON

LEGACY_TG_ID_MAP: dict[int, int] = {
    6706402440: SHOXIJAXON_TG_ID,
    924612402: SHOXIJAXON_TG_ID,
    7844168817: SHOXIJAXON_TG_ID,
    7703650930: ASADBEK_TG_ID,
    7987730795: ASADBEK_TG_ID,
    5412958249: OXUNJON_TG_ID,
    8547365654: DILNOZA_TG_ID,
    5603088321: DAVRBEK_TG_ID,
    6931958983: DAVRBEK_TG_ID,
    6001619806: DAURBEK_TG_ID,
    6991673998: SHUXRAT_TG_ID,
}
'''


def patch_file(path: Path, *, sklad: bool = False) -> None:
    text = path.read_text(encoding="utf-8")
    # Replace from docstring through LEGACY_TG_ID_MAP closing brace
    m = re.search(
        r'"""Barcha botlar uchun yagona xodim → Telegram ID\."""\s+from __future__ import annotations\s+import re\s+.*?^LEGACY_TG_ID_MAP: dict\[int, int\] = \{.*?\n\}\n',
        text,
        re.MULTILINE | re.DOTALL,
    )
    if not m:
        raise SystemExit(f"Could not parse header in {path}")
    text = text[: m.start()] + HEADER + text[m.end() :]

    text = text.replace(
        "    ABDULLO_TG_ID: CANONICAL_ABDULLO,\n    6991673998: \"Sagdullaev Yunus\",",
        "    DAVRBEK_TG_ID: CANONICAL_DAVRBEK,\n    SHUXRAT_TG_ID: CANONICAL_SHUXRAT,",
    )
    text = text.replace(
        "    PULAT_TG_ID: CANONICAL_PULAT,",
        "    ASADBEK_TG_ID: CANONICAL_ASADBEK,",
    )
    # EMPLOYEE_NAME_ALIASES primary entries
    for old, new in [
        ("CANONICAL_ABDULLO: ABDULLO_TG_ID", "CANONICAL_DAVRBEK: DAVRBEK_TG_ID"),
        ('"Mustafoev Abdullo": ABDULLO_TG_ID', '"Mustafoev Abdullo": DAVRBEK_TG_ID'),
        ('"Abdullo Mustafoyev": ABDULLO_TG_ID', '"Abdullo Mustafoyev": DAVRBEK_TG_ID'),
        ("CANONICAL_PULAT: PULAT_TG_ID", "CANONICAL_ASADBEK: ASADBEK_TG_ID"),
        ('"Rahabboev Pulat": PULAT_TG_ID', '"Rahabboev Pulat": ASADBEK_TG_ID'),
        ('"Ражаббоев Пулат": PULAT_TG_ID', '"Ражаббоев Пулат": ASADBEK_TG_ID'),
        ('"Рахаббоев Пулат": PULAT_TG_ID', '"Рахаббоев Пулат": ASADBEK_TG_ID'),
        ('"Tuvalov Farrux": PULAT_TG_ID', '"Tuvalov Farrux": ASADBEK_TG_ID'),
        ('"Тувалов Фаррух": PULAT_TG_ID', '"Тувалов Фаррух": ASADBEK_TG_ID'),
        ('"Тувалов Farrux": PULAT_TG_ID', '"Тувалов Farrux": ASADBEK_TG_ID'),
        ('"Sagdullaev Yunus": 6991673998', "CANONICAL_SHUXRAT: SHUXRAT_TG_ID"),
        ('"Sagdullaev": 6991673998', '"Sagdullaev Yunus": YUNUS_LEGACY_TG_ID'),
    ]:
        text = text.replace(old, new)

    if "CANONICAL_DAVRBEK:" not in text.split("EMPLOYEE_NAME_ALIASES")[1][:800]:
        text = text.replace(
            '"Abdullo Mustafoyev": DAVRBEK_TG_ID,',
            '"Abdullo Mustafoyev": DAVRBEK_TG_ID,\n    "Davronov Davrbek": DAVRBEK_TG_ID,\n    "Давронов Дарвбек": DAVRBEK_TG_ID,',
        )
    if '"Rajabov Asadbek":' not in text:
        text = text.replace(
            "CANONICAL_ASADBEK: ASADBEK_TG_ID,",
            'CANONICAL_ASADBEK: ASADBEK_TG_ID,\n    "Rajabov Asadbek": ASADBEK_TG_ID,\n    "Ражабов Асадбек": ASADBEK_TG_ID,',
        )
    if '"Shodiboev Shuxrat":' not in text:
        text = text.replace(
            "CANONICAL_SHUXRAT: SHUXRAT_TG_ID,",
            'CANONICAL_SHUXRAT: SHUXRAT_TG_ID,\n    "Shodiboev Shuxrat": SHUXRAT_TG_ID,\n    "Сагдуллаев Юнус": YUNUS_LEGACY_TG_ID,',
        )

    # SHORT_NAME_ALIASES
    text = text.replace('"абдулло": CANONICAL_ABDULLO,', '"абдулло": CANONICAL_DAVRBEK,')
    text = text.replace('"mustafoev abdullo": CANONICAL_ABDULLO,', '"mustafoev abdullo": CANONICAL_DAVRBEK,')
    text = text.replace('"abdullo mustafoyev": CANONICAL_ABDULLO,', '"abdullo mustafoyev": CANONICAL_DAVRBEK,')
    text = text.replace('"mustafoyev abdullo": CANONICAL_ABDULLO,', '"mustafoyev abdullo": CANONICAL_DAVRBEK,')
    text = text.replace('"pulat": CANONICAL_PULAT,', '"pulat": CANONICAL_ASADBEK,')
    text = text.replace('"rajabboev pulat": CANONICAL_PULAT,', '"rajabboev pulat": CANONICAL_ASADBEK,')
    text = text.replace('"rahabboev pulat": CANONICAL_PULAT,', '"rahabboev pulat": CANONICAL_ASADBEK,')
    text = text.replace('"tuvalov farrux": CANONICAL_PULAT,', '"tuvalov farrux": CANONICAL_ASADBEK,')
    text = text.replace('"farrux": CANONICAL_PULAT,', '"farrux": CANONICAL_ASADBEK,')
    text = text.replace('"тувалов фаррух": CANONICAL_PULAT,', '"тувалов фаррух": CANONICAL_ASADBEK,')
    text = text.replace('"sagdullaev": "Sagdullaev Yunus",', '"sagdullaev": CANONICAL_SHUXRAT,')
    text = text.replace('"yunus": "Sagdullaev Yunus",', '"yunus": CANONICAL_SHUXRAT,')
    text = text.replace('"юнус": "Sagdullaev Yunus",', '"юнус": CANONICAL_SHUXRAT,')
    text = text.replace('"сагдуллаев юнус": "Sagdullaev Yunus",', '"сагдуллаев юнус": CANONICAL_SHUXRAT,')
    if '"rajabov asadbek":' not in text:
        text = text.replace(
            '"farrux": CANONICAL_ASADBEK,',
            '"farrux": CANONICAL_ASADBEK,\n    "rajabov asadbek": CANONICAL_ASADBEK,\n    "ражабов асадбек": CANONICAL_ASADBEK,\n    "asadbek": CANONICAL_ASADBEK,\n    "давронов дарвбек": CANONICAL_DAVRBEK,\n    "davrbek": CANONICAL_DAVRBEK,\n    "shuxrat": CANONICAL_SHUXRAT,\n    "шухрат": CANONICAL_SHUXRAT,',
        )

    if "ASADBEK_DISPLAY_NAMES" not in text:
        text = text.replace(
            "PULAT_DISPLAY_NAMES: tuple[str, ...] = (\n    CANONICAL_PULAT,",
            "ASADBEK_DISPLAY_NAMES: tuple[str, ...] = (\n    CANONICAL_ASADBEK,\n    \"Ражабов Асадбек\",\n    \"Rajabov Asadbek\",\n)\n\nPULAT_DISPLAY_NAMES: tuple[str, ...] = (\n    CANONICAL_ASADBEK,\n    CANONICAL_PULAT,",
        )

    text = text.replace(
        "    if is_abdullo_legacy(raw):\n        return CANONICAL_ABDULLO",
        "    if is_abdullo_legacy(raw) or _alias_key(raw) in DAVRBEK_NAME_KEYS:\n        return CANONICAL_DAVRBEK",
    )
    text = text.replace(
        "    if is_tuvalov_legacy(raw) or is_pulat_name(raw):\n        return CANONICAL_PULAT",
        "    if is_tuvalov_legacy(raw) or is_pulat_name(raw) or _alias_key(raw) in ASADBEK_NAME_KEYS:\n        return CANONICAL_ASADBEK",
    )
    if "YUNUS_LEGACY_NAMES" in text and "is_yunus_legacy" not in text:
        text = text.replace(
            "def is_abdullo_legacy(name: str) -> bool:",
            'YUNUS_LEGACY_NAMES: frozenset[str] = frozenset(\n    {\n        "sagdullaev yunus",\n        "сагдуллаев юнус",\n        "yunus",\n        "юнус",\n    }\n)\n\nDAVRBEK_NAME_KEYS: frozenset[str] = frozenset(\n    {\n        "davronov davrbek",\n        "давронов дарвбек",\n        "davrbek",\n        "дарвбек",\n    }\n)\n\nASADBEK_NAME_KEYS: frozenset[str] = frozenset(\n    {\n        "rajabov asadbek",\n        "ражабов асадбек",\n        "asadbek",\n        "асадбек",\n    }\n)\n\n\ndef is_yunus_legacy(name: str) -> bool:\n    return _alias_key(name) in YUNUS_LEGACY_NAMES\n\n\ndef is_abdullo_legacy(name: str) -> bool:',
        )

    if "is_yunus_legacy(raw)" not in text and "canonical_employee_name" in text:
        text = text.replace(
            "    if is_sindor_legacy(raw) or is_dilnoza_name(raw):\n        return CANONICAL_DILNOZA",
            "    if is_yunus_legacy(raw):\n        return CANONICAL_SHUXRAT\n    if is_sindor_legacy(raw) or is_dilnoza_name(raw):\n        return CANONICAL_DILNOZA",
        )

    text = text.replace(
        "        return CANONICAL_PULAT\n    if canon == CANONICAL_DIYORBEK:\n        return CANONICAL_ABDULLO",
        "        return CANONICAL_ASADBEK\n    if canon == CANONICAL_DIYORBEK:\n        return CANONICAL_DAVRBEK",
    )

    if sklad:
        text = text.replace('SKLAD_PULAT_NAME = "Ражаббоев Пулат"', 'SKLAD_ASADBEK_NAME = "Ражабов Асадбек"\nSKLAD_PULAT_NAME = SKLAD_ASADBEK_NAME')
        text = text.replace(
            "    if is_abdullo_legacy(raw) or is_diyorbek_name(raw):\n        return CANONICAL_DIYORBEK",
            "    if is_abdullo_legacy(raw) or is_diyorbek_name(raw) or _alias_key(raw) in DAVRBEK_NAME_KEYS:\n        return CANONICAL_DAVRBEK",
        )
        text = text.replace(
            "        return SKLAD_PULAT_NAME",
            "        return SKLAD_ASADBEK_NAME",
        )
        text = text.replace(
            '(SKLAD_PULAT_NAME, PULAT_TG_ID',
            '(SKLAD_ASADBEK_NAME, ASADBEK_TG_ID',
        )
        text = text.replace("PULAT_TG_ID, pulat_id", "ASADBEK_TG_ID, pulat_id")
        text = text.replace("out[display] = PULAT_TG_ID", "out[display] = ASADBEK_TG_ID")

    path.write_text(text, encoding="utf-8")
    print("patched", path)


if __name__ == "__main__":
    roots = [
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\davlat-yordamchi-bot"),
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\sklad-nazorat-bot"),
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\OmborgaKiritishBot"),
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\ombor_service_bot"),
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\ishxona-nazorat-bot"),
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\martekovka-bot"),
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\yuk-jarayoni-bot"),
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\-navbatchi_control_bot"),
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\inventarizatsiya"),
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\mesta-nazorat-bot"),
        Path(r"C:\Users\E-MaxPCShop\Documents\GitHub\kanstik_tekshiruv_bot"),
    ]
    for root in roots:
        if not root.is_dir():
            continue
        rel = Path("app/employee_registry.py") if root.name == "kanstik_tekshiruv_bot" else (
            Path("bot/employee_registry.py") if root.name in ("inventarizatsiya", "mesta-nazorat-bot") else Path("employee_registry.py")
        )
        p = root / rel
        if p.is_file():
            patch_file(p, sklad=root.name == "sklad-nazorat-bot")