# 05 · The approval gate (the most important chapter)

An agent with hands will eventually do the wrong thing: a misread instruction, a prompt injection hidden in an email, a loop. The gate makes sure a wrong thing **can't happen without you**.

## The rule

| Tool kind | Examples | Runs |
|---|---|---|
| **Safe** | read, search, summarise, draft, save a note to *its own* folder | immediately |
| **Risky** | send email/message to others, post publicly, delete, pay, apply, change settings | **only after you approve** |

## How it works

```mermaid
sequenceDiagram
  participant A as Agent
  participant G as Gate
  participant Y as You (Telegram)
  A->>G: request("send_email", {to, subject, body})
  G->>G: store as pending, id=K7Q2, expires in 30 min
  G->>Y: "Send email to rahul@…?" [Approve K7Q2] [Deny]
  Y->>G: /approve K7Q2
  G->>G: check: exists? not expired? not used? approver allowed?
  G->>A: run send_email once, log result
```

Design choices in [`gate.py`](../starter/approval_gate/gate.py) and why:

- **Short random IDs** (`secrets`, not `random`), so nobody can guess one.
- **Expiry** (default 30 min): an old approval request can't be approved by accident next week.
- **Single use**: approving twice doesn't send twice.
- **Approver allowlist**: only your chat ID can approve.
- **Exact preview**: you approve *the actual recipient and text*, not "send the email?".
- **Append-only log** of every request and decision (`gate_log.jsonl`).
- **Stored with `0600` permissions**: the queue can contain drafts of private messages.

## Use it

```python
from starter.approval_gate.gate import Gate, risky

gate = Gate("data/gate.json", approvers={"123456789"})

@risky(gate, "Send an email")
def send_email(to, subject, body):
    ...  # your real sending code

req = send_email(to="a@b.com", subject="Hi", body="...")   # does NOT send
print(req.id, req.preview)        # forward this to Telegram
# later, when you tap Approve:
gate.approve(req.id, approver="123456789")                 # now it sends, once
```

Run the tests: `python -m pytest -q starter`

## Rules of thumb

- If you're unsure whether a tool is risky, **it's risky**.
- Never let the agent approve its own requests: approvals only come from your chat.
- **Spending:** also set a hard cap at the provider (API keys, cards). The gate is one layer, not the only one.
- Log the *decision*, not the secrets: don't write tokens or passwords into the log.

Next: [06 – Scheduled agents](06-scheduled-agents.md)
