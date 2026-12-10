"""One-shot: deleteWebhook, assert empty, getMe username (no token output)."""

from __future__ import annotations

import asyncio
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from aiogram import Bot
from dotenv import load_dotenv

from telegram_polling_guard import WebhookLockdownError, ensure_polling_mode

load_dotenv()


async def main() -> None:
    token = os.getenv("BOT_TOKEN", "").strip()
    expected = os.getenv("EXPECTED_BOT_USERNAME", "sklad_nazoratchi_bot").strip().lstrip("@").lower()
    if not token:
        print("BOT_TOKEN missing")
        sys.exit(1)
    bot = Bot(token=token)
    try:
        await ensure_polling_mode(bot, drop_pending=True)
        me = await bot.get_me()
        uname = (me.username or "").lower()
        ok = uname == expected
        print(f"getMe: @{me.username} id={me.id} identity_ok={ok}")
        if not ok:
            sys.exit(2)
    except WebhookLockdownError:
        print("webhook_not_cleared")
        sys.exit(3)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())