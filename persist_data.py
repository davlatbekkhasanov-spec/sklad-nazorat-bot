"""Deploydan keyin SQLite yo'qolmasin — volume, migratsiya, startup zaxira."""

from __future__ import annotations

import logging
import os
import shutil
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

log = logging.getLogger(__name__)
TZ = ZoneInfo(os.getenv("TZ", "Asia/Tashkent"))

DEFAULT_DATA_DIR = "/data"
_STARTUP_BACKUP_KEEP = max(5, int(os.getenv("STARTUP_BACKUP_KEEP", "30")))


def resolve_db_path(*, env_key: str = "DB_PATH", default_filename: str = "sklad_bot.db") -> str:
    raw = (os.getenv(env_key, "") or "").strip()
    if raw:
        return raw
    mount = (os.getenv("RAILWAY_VOLUME_MOUNT_PATH", "") or "").strip()
    if mount:
        return os.path.join(mount, default_filename)
    return os.path.join(DEFAULT_DATA_DIR, default_filename)


def ensure_data_dir(db_path: str) -> str:
    directory = os.path.dirname(os.path.abspath(db_path)) or "."
    os.makedirs(directory, exist_ok=True)
    return directory


def has_railway_volume() -> bool:
    return bool((os.getenv("RAILWAY_VOLUME_MOUNT_PATH", "") or "").strip())


def _on_railway() -> bool:
    return bool((os.getenv("RAILWAY_ENVIRONMENT", "") or "").strip())


def warn_if_ephemeral_db(db_path: str) -> None:
    """Railway without a volume loses anything not under the mount path on redeploy."""
    if not _on_railway() or has_railway_volume():
        return
    abs_path = os.path.abspath(db_path)
    if abs_path.startswith("/data"):
        log.critical(
            "RAILWAY VOLUME YO'Q — deploydan keyin /data o'chadi! "
            "Railway: Service -> Volumes -> Add -> Mount path /data"
        )
        return
    log.critical(
        "Railway: SQLite %s ephemeral (volume yo'q). "
        "DB_PATH=/data/sklad_bot.db va /data volume majburiy.",
        abs_path,
    )


def _inventory_score(db_path: str) -> int:
    """Submissions + folder_marks + active-cycle rows — for picking the richest DB copy."""
    try:
        conn = sqlite3.connect(db_path)
        try:
            subs = int(conn.execute("SELECT COUNT(*) FROM submissions").fetchone()[0])
            marks = int(conn.execute("SELECT COUNT(*) FROM folder_marks").fetchone()[0])
            cycles = int(conn.execute("SELECT COUNT(*) FROM cycles").fetchone()[0])
        except sqlite3.OperationalError:
            return 0
        finally:
            conn.close()
        return subs + marks + cycles
    except sqlite3.Error:
        return 0


def _backup_dir_for(db_path: str) -> str:
    return os.path.join(os.path.dirname(os.path.abspath(db_path)), "backups")


def restore_from_best_startup_backup(db_path: str) -> str | None:
    """If live DB lost inventory rows, copy the richest startup_*.db backup over it."""
    path = os.path.abspath(db_path)
    backup_dir = _backup_dir_for(path)
    if not os.path.isdir(backup_dir):
        return None

    live_score = _inventory_score(path) if os.path.isfile(path) else 0
    best_path: str | None = None
    best_score = live_score
    try:
        names = os.listdir(backup_dir)
    except OSError:
        return None

    for name in names:
        if not (name.startswith("startup_") and name.endswith(".db")):
            continue
        candidate = os.path.join(backup_dir, name)
        score = _inventory_score(candidate)
        if score > best_score:
            best_score = score
            best_path = candidate

    if not best_path or best_score <= live_score:
        return None

    try:
        ensure_data_dir(path)
        shutil.copy2(best_path, path)
        log.warning(
            "DB tiklash (startup zaxira): %s -> %s (inventory_score %s -> %s)",
            best_path,
            path,
            live_score,
            best_score,
        )
        return best_path
    except OSError as exc:
        log.error("DB tiklash xato: %s", exc)
        return None


def migrate_legacy_db(target_path: str, *extra_legacy: str) -> str | None:
    target = os.path.abspath(target_path)
    live_score = _inventory_score(target) if os.path.isfile(target) else 0

    base = os.path.basename(target)
    candidates: list[str] = []
    for p in (*extra_legacy, base, "sklad_bot.db", os.path.join("/app", base), os.path.join("/app", "sklad_bot.db")):
        if p and p not in candidates:
            candidates.append(p)

    best_src: str | None = None
    best_score = live_score
    for src in candidates:
        src_abs = src if os.path.isabs(src) else os.path.abspath(src)
        if src_abs == target or not os.path.isfile(src_abs):
            continue
        try:
            if os.path.getsize(src_abs) < 1:
                continue
        except OSError:
            continue
        score = _inventory_score(src_abs)
        if score > best_score:
            best_score = score
            best_src = src_abs

    if not best_src:
        return None
    try:
        ensure_data_dir(target)
        shutil.copy2(best_src, target)
        log.warning("DB migratsiya: %s -> %s (inventory_score=%s)", best_src, target, best_score)
        return best_src
    except OSError as exc:
        log.warning("DB migratsiya xato %s: %s", best_src, exc)
    return None


def _prune_backups(directory: str, prefix: str, keep: int) -> None:
    try:
        names = sorted(
            (n for n in os.listdir(directory) if n.startswith(prefix) and n.endswith(".db")),
            reverse=True,
        )
    except OSError:
        return
    for old in names[keep:]:
        path = os.path.join(directory, old)
        if _inventory_score(path) > 0:
            continue
        try:
            os.remove(path)
        except OSError:
            pass


def startup_sqlite_backup(db_path: str, backup_dir: str | None = None) -> str | None:
    if not os.path.isfile(db_path):
        return None
    out = backup_dir or os.path.join(os.path.dirname(os.path.abspath(db_path)), "backups")
    os.makedirs(out, exist_ok=True)
    stamp = datetime.now(TZ).strftime("%Y%m%d_%H%M%S")
    dest = os.path.join(out, f"startup_{stamp}.db")
    try:
        shutil.copy2(db_path, dest)
        log.info("Startup zaxira: %s", dest)
        _prune_backups(out, "startup_", _STARTUP_BACKUP_KEEP)
        return dest
    except OSError as exc:
        log.error("Startup zaxira xato: %s", exc)
        return None


def bootstrap_persistence(
    db_path: str,
    *,
    legacy_names: tuple[str, ...] = ("sklad_bot.db",),
) -> dict:
    path = os.path.abspath(db_path)
    ensure_data_dir(path)
    migrated_from = migrate_legacy_db(path, *legacy_names)
    restored_from = restore_from_best_startup_backup(path)
    backup_file = startup_sqlite_backup(path)
    warn_if_ephemeral_db(path)
    volume = has_railway_volume()
    return {
        "db_path": path,
        "volume": volume,
        "migrated_from": migrated_from,
        "restored_from_backup": restored_from,
        "startup_backup": backup_file,
    }


def persistence_status_line(db_path: str) -> str:
    vol = has_railway_volume()
    mount = os.getenv("RAILWAY_VOLUME_MOUNT_PATH", "") or "—"
    size = os.path.getsize(db_path) if os.path.isfile(db_path) else 0
    return (
        f"DB: {db_path} ({size // 1024} KB) · "
        f"Volume: {'✅' if vol else '❌'} ({mount})"
    )
