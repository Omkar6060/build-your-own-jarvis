# 00 · How to think about it

Before any code, five ideas. Everything else in this guide follows from them.

## 1. One brain, many small hands

Don't build eight separate bots. Build **one brain** (an agent with an LLM and memory) and give it **small, boring tools**: "send a Telegram message", "read this RSS feed", "save a note". Each new feature is a new tool or a new scheduled job, not a new system.

## 2. Your phone is the control room

You won't open a dashboard every day. You *will* read Telegram. So everything reports to one private chat: digests, alerts, approval requests. The dashboard comes later, for fun and for showing people.

## 3. Ask before acting

An agent that can send email can send the wrong email to the wrong person 50 times. Split every tool into:

- **Read / think / draft**: free to run.
- **Send / post / delete / spend / apply**: waits in a queue until you tap **Approve**.

This single rule is the difference between a toy and something you trust. See [05 – Approval gate](05-approval-gate.md).

## 4. Boring infrastructure wins

A cheap Linux server, `systemd` services, cron-style timers, plain JSON or SQLite files. You can debug these at 2 a.m. from your phone over SSH. Kubernetes can wait.

## 5. Ship one piece per weekend

| Week | Ship this | You'll know it works when… |
|---|---|---|
| 1 | Server + SSH keys + firewall | You can log in with a key and the password login is off |
| 2 | Telegram bot that only answers you | A friend messages it and gets nothing |
| 3 | The brain answering in Telegram | You ask it something and it replies |
| 4 | First scheduled agent (news digest) | It arrives every morning without you |
| 5 | Approval gate | A "send" waits for your tap |
| 6+ | Voice, meetings, leads, dashboard | Pick whichever you'll use most |

Each week you have something working, which keeps you going.

## What this costs

- **Server:** free-tier cloud VMs exist (I use Oracle Cloud's Always Free tier). Check current limits, they change.
- **LLM:** pay-per-use APIs, a subscription, or a local model. **Set a monthly spending cap** on any key.
- **Everything else** in this guide is free and open source.

Next: [01 – Architecture](01-architecture.md)
