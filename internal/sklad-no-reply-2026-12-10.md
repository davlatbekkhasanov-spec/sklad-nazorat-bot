# Sklad @sklad_nazoratchi_bot — no reply on «Декабрь» (2026-12-10 ~17:38 Asia/Tashkent)

## Service

- Railway project **bubbly-manifestation**, service **insightful-fascination**, env **production**
- Deploy **SUCCESS**, instance **RUNNING** (commit `bd30fdf`, deployed **17:31 +05**)

## Log error (Декабрь)

```
ERROR:aiogram.event:Cause exception while process update id=975580240 by bot id=8590239948
NameError: name 'BTN_ACTIVE_CHECKS' is not defined. Did you mean: 'BTN_ACTIVE_CHECKS_ALL'?
  File "/app/bot.py", line 2082, in open_cycle_save
    await message.answer(f"✅ Новый цикл открыт:\n{title}", reply_markup=admin_menu())
  File "/app/bot.py", line 332, in admin_menu
    [KeyboardButton(text=BTN_MY_FOLDERS), KeyboardButton(text=BTN_ACTIVE_CHECKS)],
```

Same `NameError` in `start_handler` and `fallback_handler` (updates 975580236–238): any handler that builds `admin_menu()` crashes with no user-visible reply.

**Effect for «Декабрь»:** `open_cycle_save` ran (`INSERT INTO cycles` committed) then crashed before sending success text. Cycle may already exist in DB; user saw silence.

## Cycle prompt — our code vs hijack

| Text | Source |
|------|--------|
| «Введите название нового цикла:» | **Our code** — `bot.py` `open_cycle_start` |
| «Попробуйте бесплатно», pinned «Поисковая система. Фотографии» | **Not in repo** — BotFather profile spam / compromised token history (separate from this crash) |

## Fix

- Import `BTN_ACTIVE_CHECKS` from `texts.py` in `bot.py` (was used in `admin_menu()` but never imported).
- Pushed to `main` → Railway auto-redeploy (webhook env already configured on production; no local `railway run` without env).

## User actions after deploy

1. Send `/start` — admin menu should appear without crash.
2. **Статус цикла** — if «Декабрь» already active from failed reply, do not open again; use existing cycle or close first.
3. BotFather (spam UI): `/mybots` → @sklad_nazoratchi_bot → **Edit Bot** → clear **Description**, **About**, **Description picture**; **Bot Settings** → disable unwanted menu/pinned if any; if spam returns after token revoke, treat token as leaked.
4. `/cancel` or «Отмена» only needed if stuck in another FSM step; this incident was a handler crash, not FSM stuck.

## Identity

- Production bot id **8590239948** (from logs), expected username `sklad_nazoratchi_bot`.