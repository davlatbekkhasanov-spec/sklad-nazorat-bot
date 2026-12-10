"""One-shot: transport boot checks (webhook or polling), getMe username (no token output)."""

from __future__ import annotations

import asyncio
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from aiogram import Bot
from dotenv import load_dotenv

from telegram_token_protection import (
    WebhookLockdownError,
    WebhookSetupError,
    ensure_polling_mode,
    ensure_production_webhook,
    load_transport_config,
    verify_webhook_endpoint,
)

load_dotenv()


async def main() -> None:
    token = os.getenv("BOT_TOKEN", "").strip()
    expected = os.getenv("EXPECTED_BOT_USERNAME", "sklad_nazoratchi_bot").strip().lstrip("@").lower()
    if not token:
        print("BOT_TOKEN missing")
        sys.exit(1)
    try:
        transport = load_transport_config()
    except ValueError as exc:
        print(f"transport_config_error: {exc}")
        sys.exit(4)

    bot = Bot(token=token)
    try:
        me = await bot.get_me()
        uname = (me.username or "").lower()
        ok = uname == expected
        print(f"getMe: @{me.username} id={me.id} identity_ok={ok} mode={transport['mode']}")
        if not ok:
            sys.exit(2)

        if transport["mode"] == "polling":
            await ensure_polling_mode(bot, drop_pending=True)
            print("polling_mode: webhook_empty_ok")
        else:
            await ensure_production_webhook(
                bot,
                webhook_url=transport["webhook_url"],
                secret=transport["webhook_secret"],
                drop_pending=True,
            )
            await verify_webhook_endpoint(bot, expected_url=transport["webhook_url"])
            print(f"webhook_mode: url_ok path_registered={transport['webhook_url']}")
    except WebhookLockdownError:
        print("webhook_not_cleared")
        sys.exit(3)
    except WebhookSetupError:
        print("webhook_setup_failed")
        sys.exit(5)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())