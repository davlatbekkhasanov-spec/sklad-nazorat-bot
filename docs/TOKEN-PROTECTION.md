# Token himoya — webhook (production) va polling (faqat dev)

Batafsil tushuntirish: Project store `docs/token-himoya.md`.

## Maqsad

- **Production (Railway):** Telegram yangilanishlari faqat **webhook** orqali keladi; `secret_token` (`WEBHOOK_SECRET`) bilan himoyalangan. `getUpdates` / polling **ishlamaydi** — shuning uchun **HTTP 409 Conflict** (ikki polling instansiya) muammosi yo‘qoladi.
- **Dev (mahalliy):** faqat `TELEGRAM_USE_POLLING=1` bo‘lganda polling; chet webhooklar o‘chiriladi.
- **bot_security:** admin/spam qoidalari o‘zgarmaydi (`bot_security.py`).

## Bir martalik: token revoke (BotFather)

1. Telegram → **@BotFather** → `/mybots` → **@sklad_nazoratchi_bot** → **API Token** → **Revoke current token**.
2. Yangi tokenni **faqat** Railway Variables → `BOT_TOKEN` ga qo‘ying (Git, chat, GitHub issue/PR ga yozmang).
3. Eski nusxalar (kompyuter, BOT-MARKET, boshqa hosting) o‘chirilganini tekshiring.
4. Revoke qilgach: quyidagi o‘zgaruvchilarni sozlang va `railway up` / redeploy qiling.

## Railway o‘zgaruvchilari (production)

| O‘zgaruvchi | Majburiy | Izoh |
|-------------|----------|------|
| `BOT_TOKEN` | ha | BotFather yangi token |
| `WEBHOOK_SECRET` | ha | Telegram `secret_token` (1–256 belgi, `A-Za-z0-9_-`). Masalan: `python -c "import secrets; print(secrets.token_urlsafe(32))"` |
| `WEBHOOK_BASE_URL` | tavsiya | `https://<domain>.up.railway.app` (oxirida `/` yo‘q). Bo‘lmasa `RAILWAY_PUBLIC_DOMAIN` dan yig‘iladi |
| `PORT` | Railway beradi | Odatda qo‘lda qo‘ymaslik kerak |
| `EXPECTED_BOT_USERNAME` | ixtiyoriy | Default `sklad_nazoratchi_bot` |
| `ADMIN_ID`, `GROUP_ID`, `DB_PATH`, … | ha | Avvalgidek |

**Railwayda `TELEGRAM_USE_POLLING` qo‘ymang** (yoki `0`).

Webhook yo‘li: `{WEBHOOK_BASE_URL}/telegram/webhook`

## Ishga tushishda nima bo‘ladi

1. `getMe` + `EXPECTED_BOT_USERNAME` tekshiruvi
2. `setWebhook` bizning URL ga + `secret_token`
3. `getWebhookInfo` — URL mosligi
4. aiohttp server yangilanishlarni qabul qiladi; noto‘g‘ri `X-Telegram-Bot-Api-Secret-Token` tushumlar rad etiladi

## Mahalliy dev

`.env`:

```env
TELEGRAM_USE_POLLING=1
BOT_TOKEN=...
```

Polling rejimida chet webhooklar o‘chiriladi; yagona mahalliy instansiya bo‘lsin.

## Tekshirish

```bash
python tools/telegram_boot_check.py
```

## Xavfsizlik eslatmalari

- Token yoki `WEBHOOK_SECRET` ni hech qachon repoga commit qilmang.
- Spam yoki noto‘g‘ri bot nomi qaytasa: darhol BotFather **Revoke**, faqat Railway `BOT_TOKEN` ni yangilang.
- Qarang: [bot-security-lockdown.md](./bot-security-lockdown.md)