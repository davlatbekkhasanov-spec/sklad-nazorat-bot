"""Backward-compatible imports — prefer ``telegram_token_protection``."""

from telegram_token_protection import (
    WEBHOOK_WATCH_INTERVAL_SEC,
    WebhookLockdownError,
    ensure_polling_mode,
    webhook_watchdog,
)

__all__ = [
    "WEBHOOK_WATCH_INTERVAL_SEC",
    "WebhookLockdownError",
    "ensure_polling_mode",
    "webhook_watchdog",
]