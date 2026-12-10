# Bot xavfsizlik — foydalanuvchi qadamlari (BotFather)

1. Telegramda **@BotFather** → `/mybots` → **@sklad_nazoratchi_bot** → **API Token** → **Revoke current token** (eski token boshqa joyda ishlamasligi uchun).
2. Yangi token chiqgach, uni faqat **Railway** → loyiha **bubbly-manifestation** → servis **insightful-fascination** → **Variables** → `BOT_TOKEN` ga qo‘ying; chat yoki GitHubga yozmang.
3. Boshqa joylardagi eski nusxa (kompyuter, BOT-MARKET) o‘chirilganini tekshiring; productionda faqat Railway **webhook** instansiyasi ishlashi kerak ([TOKEN-PROTECTION.md](./TOKEN-PROTECTION.md)).
4. Agar bot yana reklama yuborsa yoki ism o‘zgarsa, darhol qayta **Revoke** qiling va faqat Railway tokenini yangilang.
5. `EXPECTED_BOT_USERNAME=sklad_nazoratchi_bot` Railwayda qolsin; ishga tushganda noto‘g‘ri bot bo‘lsa servis to‘xtaydi.