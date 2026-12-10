"""Private-chat gate, spam slash filtering, startup bot identity verification."""
from __future__ import annotations

import logging
import os
import re
from typing import Any, Awaitable, Callable, Dict, Optional, Set

from aiogram import BaseMiddleware, Bot
from aiogram.types import CallbackQuery, Message, TelegramObject
from aiogram.enums import ChatType
from aiogram.fsm.context import FSMContext

log = logging.getLogger(__name__)

SPAM_CMD_RE = re.compile(
    r"(casino|казино|bet|slot|promo|вирус|earning|mining|crypto|@|http|t\.me/)",
    re.IGNORECASE,
)

KNOWN_PRIVATE_COMMANDS: frozenset[str] = frozenset(
    {
        "start",
        "menu",
        "sanash",
        "holat",
        "qolgan",
        "reimport",
        "help",
    }
)

KNOWN_GROUP_COMMANDS: frozenset[str] = frozenset(
    {"hisobot", "hodimlar", "papkalar", "qolgan"}
)


def _parse_allowed_admin_ids(raw: str) -> frozenset[int]:
    ids: set[int] = set()
    for part in (raw or "").split(","):
        part = part.strip()
        if part.isdigit():
            ids.add(int(part))
    return frozenset(ids)


def load_security_config(
    *,
    admin_id: int,
    allowed_raw: Optional[str] = None,
) -> dict[str, Any]:
    allowed_raw = allowed_raw if allowed_raw is not None else os.getenv("ALLOWED_ADMIN_IDS", "").strip()
    allowed = _parse_allowed_admin_ids(allowed_raw)
    expected_username = (
        os.getenv("EXPECTED_BOT_USERNAME", "sklad_nazoratchi_bot").strip().lstrip("@").lower()
    )
    if allowed and admin_id not in allowed:
        raise ValueError(
            f"ADMIN_ID={admin_id} is not in ALLOWED_ADMIN_IDS ({','.join(map(str, sorted(allowed)))})"
        )
    return {
        "admin_id": admin_id,
        "allowed_admin_ids": allowed,
        "expected_username": expected_username,
    }


def make_is_admin(cfg: dict[str, Any]):
    admin_id = int(cfg["admin_id"])
    allowed: frozenset[int] = cfg["allowed_admin_ids"]

    def is_admin_user(user_id: int) -> bool:
        if user_id != admin_id:
            return False
        if allowed and user_id not in allowed:
            return False
        return True

    return is_admin_user


async def verify_bot_identity(bot: Bot, *, expected_username: str) -> None:
    """Read-only check: getMe + getMyShortDescription (no profile writes)."""
    me = await bot.get_me()
    short_desc = ""
    try:
        short_desc = (await bot.get_my_short_description()).short_description or ""
    except Exception:
        log.exception("getMyShortDescription failed")
    uname = (me.username or "").lower()
    expected = expected_username.lower()
    if uname != expected:
        log.critical(
            "BOT IDENTITY MISMATCH: getMe @%s != EXPECTED_BOT_USERNAME @%s (id=%s)",
            me.username,
            expected,
            me.id,
        )
        raise RuntimeError(f"wrong bot username: @{me.username}, expected @{expected}")
    log.info(
        "Bot identity OK: @%s id=%s first_name=%r short_description_len=%s",
        me.username,
        me.id,
        me.first_name,
        len(short_desc),
    )


class SpamSlashMiddleware(BaseMiddleware):
    """Drop unknown /commands that look like spam (non-admins only)."""

    def __init__(self, is_admin_user) -> None:
        self._is_admin = is_admin_user
        super().__init__()

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message) or not event.text:
            return await handler(event, data)
        text = event.text.strip()
        if not text.startswith("/"):
            return await handler(event, data)
        uid = event.from_user.id if event.from_user else 0
        if self._is_admin(uid):
            return await handler(event, data)
        cmd = text.split()[0].split("@")[0][1:].lower()
        payload = text.split(maxsplit=1)[1] if " " in text else ""
        if cmd == "start" and payload and ("@" in payload or SPAM_CMD_RE.search(payload)):
            log.warning("Dropped spam /start payload uid=%s", uid)
            return None
        if cmd in KNOWN_PRIVATE_COMMANDS or cmd in KNOWN_GROUP_COMMANDS:
            return await handler(event, data)
        if SPAM_CMD_RE.search(cmd) or SPAM_CMD_RE.search(text):
            log.warning("Dropped spam slash command uid=%s cmd=%r", uid, cmd)
            return None
        if cmd not in KNOWN_PRIVATE_COMMANDS:
            log.warning("Dropped unknown slash command uid=%s cmd=%r", uid, cmd)
            return None
        return await handler(event, data)


class PrivateAccessMiddleware(BaseMiddleware):
    """Ignore private messages from strangers except login flow (/start, Войти, password)."""

    def __init__(
        self,
        is_admin_user,
        *,
        login_state_key: str,
        login_buttons: Set[str],
        group_id: int,
        has_employee_access,
    ) -> None:
        self._is_admin = is_admin_user
        self._login_state_key = login_state_key
        self._login_buttons = login_buttons
        self._group_id = group_id
        self._has_employee_access = has_employee_access
        super().__init__()

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message):
            return await handler(event, data)
        if event.chat.type != ChatType.PRIVATE:
            return await handler(event, data)
        uid = event.from_user.id if event.from_user else 0
        if self._is_admin(uid):
            return await handler(event, data)
        if self._has_employee_access(uid):
            return await handler(event, data)
        state: FSMContext | None = data.get("state")
        if state is not None:
            current = await state.get_state()
            if current == self._login_state_key:
                return await handler(event, data)
        text = (event.text or "").strip()
        if text in self._login_buttons:
            return await handler(event, data)
        if text.startswith("/start"):
            return await handler(event, data)
        if text.startswith("/menu"):
            return await handler(event, data)
        log.warning("Blocked private message from unregistered uid=%s", uid)
        return None


class PrivateCallbackMiddleware(BaseMiddleware):
    def __init__(self, is_admin_user, has_employee_access) -> None:
        self._is_admin = is_admin_user
        self._has_employee_access = has_employee_access
        super().__init__()

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if not isinstance(event, CallbackQuery):
            return await handler(event, data)
        uid = event.from_user.id if event.from_user else 0
        if self._is_admin(uid) or self._has_employee_access(uid):
            return await handler(event, data)
        log.warning("Blocked callback from unregistered uid=%s data=%r", uid, event.data)
        try:
            await event.answer()
        except Exception:
            pass
        return None