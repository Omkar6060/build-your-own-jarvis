# 04 · Telegram: your remote control

## 1. Make a bot

1. In Telegram, open **@BotFather** → `/newbot` → pick a name.
2. It gives you a **token**. That token *is* your bot: anyone who has it controls it.
3. Put it in `.env` as `TELEGRAM_BOT_TOKEN=...`. Never in code, never in a screenshot.

## 2. Find your chat ID

Send your bot any message, then on the server:

```bash
python starter/telegram_bot/bot.py --whoami
```

It prints the chat IDs that messaged the bot. Put yours in `.env` as `TELEGRAM_ALLOWED_CHAT_IDS=123456789` (comma-separate more than one).

## 3. Run the private bot

```bash
python starter/telegram_bot/bot.py
```

[`bot.py`](../starter/telegram_bot/bot.py):

- **Ignores everyone not on the allowlist**, silently. Strangers get no reply, so they learn nothing.
- Handles `/approve <id>` and `/deny <id>` for the [approval gate](05-approval-gate.md), plus inline buttons.
- Lists what's waiting with `/pending`.
- Uses long polling, so it needs **no open port and no webhook**.

## Gotchas I hit

- **One token, one poller.** If two programs poll the same bot token (say your agent's gateway *and* a script), Telegram returns `409 Conflict` and they fight. Use one bot per program, or route everything through one.
- A bot can't message you until **you press Start** in its chat first.
- Group chats have negative IDs. Keep the bot out of groups unless you need it there.

Next: [05 – Approval gate](05-approval-gate.md)
