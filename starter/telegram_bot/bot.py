"""Private Telegram bot: answers only allowlisted chats, runs the approval flow.

    python starter/telegram_bot/bot.py --whoami   # print chat IDs that messaged the bot
    python starter/telegram_bot/bot.py            # run the bot (long polling, no open ports)

Commands (allowlisted chats only):
    /pending            list requests waiting for you
    /approve <ID>       approve and run once
    /deny <ID>          deny
    /demo               create a harmless test request to try the flow
Plus ✅/❌ buttons under each request.
Anything else you type is passed to handle_text(), which is where you plug in your brain.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # run from anywhere

from starter.common import allowed_chats, env, load_env, tg, tg_send  # noqa: E402

load_env()
from starter.approval_gate.gate import GateError  # noqa: E402
from starter.telegram_bot import actions  # noqa: E402


def handle_text(chat: str, text: str) -> str:
    """Plug your brain in here (Hermes Agent, your own loop, ...). Echo for now."""
    return f"🧠 (brain not connected yet) You said: {text[:300]}"


def handle_command(chat: str, text: str) -> str:
    cmd, *rest = text.strip().split(maxsplit=1)
    arg = rest[0].strip() if rest else ""
    cmd = cmd.split("@")[0].lower()
    try:
        if cmd in ("/start", "/help"):
            return __doc__.split("Commands", 1)[1] if "Commands" in __doc__ else "Hi!"
        if cmd == "/pending":
            p = actions.gate.pending()
            return "\n\n".join(r.preview for r in p) if p else "Nothing waiting. ✨"
        if cmd == "/approve":
            return f"✅ Done: {actions.gate.approve(arg, chat)}"
        if cmd == "/deny":
            actions.gate.deny(arg, chat)
            return "❌ Denied."
        if cmd == "/demo":
            req = actions.publish_note(title="Hello", text="If you approved this, the gate works.")
            actions.ask(req)
            return "Sent you a test request. 👆"
    except GateError as e:
        return f"⚠️ {e}"
    except Exception as e:  # keep the bot alive, report the error type only
        return f"💥 Action failed: {type(e).__name__}"
    return "Unknown command. Try /help"


def whoami() -> None:
    upd = tg("getUpdates", timeout=0)
    seen = {}
    for u in upd.get("result", []):
        m = u.get("message") or u.get("edited_message") or {}
        c = m.get("chat") or {}
        if c:
            seen[str(c["id"])] = c.get("username") or c.get("first_name") or c.get("title", "")
    if not seen:
        print("No messages yet. Open your bot in Telegram, press Start, send 'hi', then run this again.")
    for cid, name in seen.items():
        print(f"{cid}\t{name}")
    print("\nPut YOUR id in .env as TELEGRAM_ALLOWED_CHAT_IDS=<id>")


def run() -> None:
    allow = allowed_chats()
    if not allow:
        sys.exit("Set TELEGRAM_ALLOWED_CHAT_IDS in .env first (use --whoami to find yours).")
    print(f"Bot running for {len(allow)} allowed chat(s). Ctrl+C to stop.")
    offset = 0
    while True:
        try:
            upd = tg("getUpdates", offset=offset, timeout=50, allowed_updates=["message", "callback_query"])
        except RuntimeError as e:
            print(f"getUpdates error: {e}", file=sys.stderr)
            time.sleep(5)
            continue
        for u in upd.get("result", []):
            offset = u["update_id"] + 1
            if "callback_query" in u:
                cq = u["callback_query"]
                chat = str(cq["from"]["id"])
                if chat not in allow:
                    continue  # silent for strangers
                kind, _, rid = cq.get("data", "").partition(":")
                reply = handle_command(chat, f"/{kind} {rid}") if kind in ("approve", "deny") else "?"
                tg("answerCallbackQuery", callback_query_id=cq["id"])
                tg_send(chat, reply)
                continue
            m = u.get("message") or {}
            chat, text = str(m.get("chat", {}).get("id", "")), m.get("text", "")
            if chat not in allow or not text:
                continue  # silent for strangers and non-text
            reply = handle_command(chat, text) if text.startswith("/") else handle_text(chat, text)
            tg_send(chat, reply)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--whoami", action="store_true")
    a = ap.parse_args()
    env("TELEGRAM_BOT_TOKEN", required=True)
    whoami() if a.whoami else run()
