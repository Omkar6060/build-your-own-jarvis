# 01 · Architecture

```mermaid
flowchart TB
  subgraph Laptop["💻 Your laptop"]
    V[Voice assistant<br/>STT + TTS, 127.0.0.1]
    M[Meeting copilot]
  end
  subgraph Phone["📱 Your phone"]
    T[Telegram chat]
  end
  subgraph Server["☁️ Cloud server (always on)"]
    B{{"Brain: agent framework + LLM + memory"}}
    G[/Approval gate queue/]
    S[Scheduled agents<br/>systemd timers]
    D[Dashboard API]
    E[(.env secrets<br/>chmod 600)]
  end
  subgraph Web["🌐 Your website"]
    F[Contact form] --> L[Lead endpoint]
  end
  V -- private network --> B
  M -- private network --> B
  T <--> B
  S --> T
  B --> G -->|after you approve| X[Email · posts · payments · deletes]
  L --> T
  B --> D
  E -.read by.-> B
```

## The pieces

**Brain.** An agent framework that takes a message, decides which tools to use, and calls an LLM. I use [Hermes Agent](https://hermes-agent.nousresearch.com/). You could also use LangGraph, CrewAI, or a 200-line loop of your own. The brain keeps **memory** (notes about you, past tasks) in files or a small database.

**Channels.** How you talk to it: Telegram for text, a local voice app for speech. Each channel is a thin adapter that turns "your words" into "a message for the brain" and back.

**Tools ("hands").** Small functions the brain can call. Keep each one tiny and testable. Tag every tool as `safe` (read/draft) or `risky` (send/post/delete/spend).

**Approval gate.** Risky tool calls don't run. They become a **pending request** with a short ID, you get a Telegram message with **Approve / Deny**, and only an approval runs it. Requests expire.

**Scheduled agents.** Jobs that run on a timer without you asking: a morning AI news digest, reminders, a weekly summary. `systemd` timers are reliable and log everything.

**Dashboard.** Optional. A page that reads a status file and shows what each agent did. Mine draws them as buildings in a cartoon city.

## Where things run

| Runs on | Why |
|---|---|
| **Server:** brain, bot, timers | Needs to be awake 24/7 |
| **Laptop:** voice, meeting copilot | Needs your mic and speakers, and keeps raw audio private |
| **Website host:** lead endpoint | It's where the form lives |

Laptop ↔ server traffic goes over a **private network** (I use Tailscale) or an SSH tunnel, never a public port.

## Data flow for one request

1. You say "email Rahul the invoice" in Telegram.
2. The bot checks **it's your chat ID**, then forwards the text to the brain.
3. The brain drafts the email (safe) and calls `send_email` (risky).
4. The gate stores the request and sends you: *"Send email to rahul@…? [Approve] [Deny]"*.
5. You tap Approve. The gate checks the request is yours, unexpired and unused, then runs it **once**.
6. The result is logged and reported back to you.

Next: [02 – Server](02-server.md)
