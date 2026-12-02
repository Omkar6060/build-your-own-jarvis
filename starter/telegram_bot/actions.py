"""Your risky actions live here. Each one is queued by the gate and runs only after /approve.

The demo action just writes a file into data/outbox/, so you can try the whole
approve flow safely. Replace it with real ones (send email, post, etc.) later.
"""
from __future__ import annotations

import time

from starter.approval_gate.gate import Gate, risky
from starter.common import DATA, allowed_chats, tg_send

gate = Gate(DATA / "gate.json", approvers=allowed_chats() or {"set-TELEGRAM_ALLOWED_CHAT_IDS"}, ttl_seconds=1800)


def ask(req) -> None:
    """Send an approval request to every approver, with buttons."""
    for chat in allowed_chats():
        tg_send(chat, req.preview, buttons=[[("✅ Approve", f"approve:{req.id}"), ("❌ Deny", f"deny:{req.id}")]])


@risky(gate, "Publish a note to the outbox")
def publish_note(title: str, text: str) -> str:
    out = DATA / "outbox"
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"{time.strftime('%Y%m%d-%H%M%S')}-{''.join(c for c in title if c.isalnum())[:30] or 'note'}.md"
    f.write_text(f"# {title}\n\n{text}\n", encoding="utf-8")
    return f"saved {f.name}"
