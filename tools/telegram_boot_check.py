"""Telegram getMe + polling rejimini tekshirish (Railway diagnostika)."""

from __future__ import annotations

import asyncio
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from aiogram import Bot
from dotenv import load_dotenv

from telegram_polling_guard import ensure_polling_mode

load_dotenv()


async def main() -> None:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        print("BOT_TOKEN yo'q")
        sys.exit(1)
    bot = Bot(token=token)
    try:
        me = await bot.get_me()
        print(f"getMe OK: @{me.username} id={me.id}")
        wh = await bot.get_webhook_info()
        print(f"webhook_before: {wh.url or '(yoq)'} pending={wh.pending_update_count}")
        await ensure_polling_mode(bot)
        wh2 = await bot.get_webhook_info()
        print(f"webhook_after: {wh2.url or '(yoq)'} pending={wh2.pending_update_count}")
        print("BOOT_CHECK_OK")
    except Exception as e:
        err = str(e)
        if "Unauthorized" in err:
            print("Unauthorized — BOT_TOKEN noto'g'ri yoki bekor qilingan")
        elif "Conflict" in err or "409" in err:
            print("Conflict — boshqa polling instansiyasi ishlayapti")
        else:
            print(f"BOOT_CHECK_FAIL: {type(e).__name__}: {e}")
        sys.exit(1)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())