"""Telegram transport: production webhook (+ secret) or dev-only polling.

Production (Railway, default):
  - ``WEBHOOK_BASE_URL`` + ``WEBHOOK_SECRET`` (Telegram ``secret_token``)
  - Boot: ``setWebhook`` to our URL, ``getMe`` + webhook URL checks
  - HTTP handler validates ``X-Telegram-Bot-Api-Secret-Token`` (no ``getUpdates`` → no 409)

Dev only (local):
  - ``TELEGRAM_USE_POLLING=1`` → clear foreign webhooks, ``start_polling``
"""
from __future__ import annotations

import asyncio
import logging
import os
import secrets
from typing import Any
from urllib.parse import urlparse

log = logging.getLogger(__name__)

WEBHOOK_PATH = "/telegram/webhook"
WEBHOOK_WATCH_INTERVAL_SEC = 300
_SECRET_TOKEN_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"


class WebhookLockdownError(RuntimeError):
    """Foreign webhook could not be cleared (polling mode)."""


class WebhookSetupError(RuntimeError):
    """Production webhook could not be registered or verified."""


def use_polling_mode() -> bool:
    return os.getenv("TELEGRAM_USE_POLLING", "").strip().lower() in ("1", "true", "yes", "on")


def _resolve_webhook_base_url() -> str:
    explicit = os.getenv("WEBHOOK_BASE_URL", "").strip().rstrip("/")
    if explicit:
        return explicit
    railway_domain = os.getenv("RAILWAY_PUBLIC_DOMAIN", "").strip()
    if railway_domain:
        return f"https://{railway_domain}".rstrip("/")
    return ""


def load_transport_config() -> dict[str, Any]:
    """Env for webhook mode. Raises ValueError when misconfigured."""
    port_raw = os.getenv("PORT", "8080").strip()
    try:
        port = int(port_raw)
    except ValueError as exc:
        raise ValueError(f"PORT must be an integer, got {port_raw!r}") from exc

    if use_polling_mode():
        return {"mode": "polling", "port": port}

    base_url = _resolve_webhook_base_url()
    secret = os.getenv("WEBHOOK_SECRET", "").strip()
    if not base_url:
        raise ValueError(
            "Webhook mode requires WEBHOOK_BASE_URL or RAILWAY_PUBLIC_DOMAIN "
            "(set TELEGRAM_USE_POLLING=1 only for local dev)."
        )
    parsed = urlparse(base_url if "://" in base_url else f"https://{base_url}")
    if parsed.scheme not in ("https", "http") or not parsed.netloc:
        raise ValueError(f"Invalid WEBHOOK_BASE_URL: {base_url!r}")
    if parsed.scheme != "https" and not os.getenv("WEBHOOK_ALLOW_HTTP", "").strip():
        raise ValueError(
            "WEBHOOK_BASE_URL must use https in production "
            "(or set WEBHOOK_ALLOW_HTTP=1 for local tunnel tests)."
        )
    if not secret:
        raise ValueError(
            "WEBHOOK_SECRET is required in webhook mode (Telegram secret_token). "
            "Generate with: python -c \"import secrets; print(secrets.token_urlsafe(32))\""
        )
    if len(secret) > 256 or any(c not in _SECRET_TOKEN_ALPHABET for c in secret):
        raise ValueError(
            "WEBHOOK_SECRET must be 1–256 chars and only A-Za-z0-9_- (Telegram secret_token rules)."
        )
    normalized = f"{parsed.scheme}://{parsed.netloc}".rstrip("/")
    return {
        "mode": "webhook",
        "port": port,
        "webhook_base_url": normalized,
        "webhook_secret": secret,
        "webhook_url": webhook_full_url(normalized),
    }


def webhook_full_url(base_url: str) -> str:
    return f"{base_url.rstrip('/')}{WEBHOOK_PATH}"


async def ensure_polling_mode(bot, *, drop_pending: bool = True) -> None:
    """Clear webhook and assert empty URL. Raises WebhookLockdownError on boot failure."""
    me = await bot.get_me()
    wh = await bot.get_webhook_info()
    foreign = (wh.url or "").strip()
    log.info(
        "Telegram bot: @%s (id=%s) webhook=%s pending=%s",
        me.username,
        me.id,
        foreign or "(yoq)",
        wh.pending_update_count,
    )
    if foreign:
        log.critical(
            "FOREIGN WEBHOOK on @%s: %s — deleting (BOT-MARKET/konstruktor hijack)",
            me.username,
            foreign,
        )
    await bot.delete_webhook(drop_pending_updates=drop_pending)
    wh2 = await bot.get_webhook_info()
    after = (wh2.url or "").strip()
    log.info("Webhook after delete: url=%s pending=%s", after or "(yoq)", wh2.pending_update_count)
    if after:
        log.critical("WEBHOOK STILL SET after delete_webhook: %s — refusing polling start", after)
        raise WebhookLockdownError(f"webhook not cleared: {after}")
    if foreign:
        log.warning("Foreign webhook removed — polling-only mode restored")
    else:
        log.info("Webhook yo'q — polling rejimi")


async def ensure_production_webhook(
    bot,
    *,
    webhook_url: str,
    secret: str,
    drop_pending: bool = True,
) -> None:
    """Register our webhook and verify Telegram reports the same URL."""
    me = await bot.get_me()
    wh = await bot.get_webhook_info()
    current = (wh.url or "").strip()
    log.info(
        "Telegram bot: @%s (id=%s) webhook_before=%s pending=%s target=%s",
        me.username,
        me.id,
        current or "(yoq)",
        wh.pending_update_count,
        webhook_url,
    )
    if current and current != webhook_url:
        log.warning(
            "Replacing foreign or stale webhook on @%s: %s → %s",
            me.username,
            current,
            webhook_url,
        )

    await bot.set_webhook(
        url=webhook_url,
        secret_token=secret,
        drop_pending_updates=drop_pending,
    )
    wh2 = await bot.get_webhook_info()
    after = (wh2.url or "").strip()
    if after != webhook_url:
        log.critical(
            "WEBHOOK MISMATCH after set_webhook: got %r expected %r",
            after,
            webhook_url,
        )
        raise WebhookSetupError(f"webhook url mismatch: {after!r} != {webhook_url!r}")
    if wh2.last_error_message:
        log.warning("Webhook last_error_message=%r", wh2.last_error_message)
    log.info(
        "Production webhook OK: @%s url=%s has_custom_certificate=%s pending=%s",
        me.username,
        after,
        wh2.has_custom_certificate,
        wh2.pending_update_count,
    )


async def verify_webhook_endpoint(bot, *, expected_url: str) -> None:
    wh = await bot.get_webhook_info()
    current = (wh.url or "").strip()
    if current != expected_url:
        raise WebhookSetupError(f"webhook verify failed: {current!r} != {expected_url!r}")


async def webhook_watchdog(bot, *, interval_sec: int = WEBHOOK_WATCH_INTERVAL_SEC) -> None:
    """Polling mode only: if BOT-MARKET re-attaches a webhook, clear it and log CRITICAL."""
    while True:
        await asyncio.sleep(interval_sec)
        try:
            wh = await bot.get_webhook_info()
            if (wh.url or "").strip():
                log.critical(
                    "WEBHOOK REAPPEARED at runtime: %s — auto-clearing (BOT-MARKET?)",
                    wh.url,
                )
                await ensure_polling_mode(bot, drop_pending=False)
        except WebhookLockdownError:
            log.critical("webhook_watchdog: could not clear webhook — manual revoke/token check")
        except Exception:
            log.exception("webhook_watchdog xato")


def suggested_webhook_secret() -> str:
    """Return a Telegram-safe secret_token (for docs/ops; do not log in production)."""
    return secrets.token_urlsafe(32)[:64]