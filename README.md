# Build Your Own JARVIS 🤖

**One AI brain. Many small agents. Nothing happens without your OK.**

This is everything I learned building my personal AI system, **Hermes**, after work and over many late nights. It is written for someone who wants to build their own version, from an empty cloud server to a voice assistant that talks back.

> I'm [Omkar Behera](https://github.com/Omkar6060), a security engineer. So this guide is opinionated about one thing above all: **your agents must ask before they act.**

---

## What you'll build

```mermaid
flowchart LR
  you([You]) -- text --> tg[Telegram bot]
  you -- voice --> voice[Voice assistant<br/>on your laptop]
  tg --> brain{{"🧠 The brain<br/>(agent + LLM)"}}
  voice --> brain
  brain --> gate[/"🔐 Approval gate"/]
  gate -- you approve --> hands["Hands:<br/>send · post · spend · delete"]
  brain --> agents["Scheduled agents:<br/>news digest · reel ideas · job hunt"]
  agents --> tg
  web[Website form] --> leads[Leads inbox] --> tg
  brain --> dash[Dashboard<br/>'Hermesville']
```

| Part | What it does | Chapter |
|---|---|---|
| Cloud server | Runs 24/7 on a free tier, locked down | [02](docs/02-server.md) |
| The brain | An agent framework + an LLM that plans and uses tools | [03](docs/03-brain.md) |
| Telegram bot | Your remote control, only answers you | [04](docs/04-telegram.md) |
| Approval gate | Risky actions wait for your "yes" | [05](docs/05-approval-gate.md) |
| Scheduled agents | Daily jobs: AI news digest, ideas, reminders | [06](docs/06-scheduled-agents.md) |
| Voice assistant | Speak to it, it speaks back (local speech-to-text) | [07](docs/07-voice.md) |
| Meeting copilot | Notes + follow-ups from your calls | [08](docs/08-meeting-copilot.md) |
| Website leads | Contact-form leads land on your phone instantly | [09](docs/09-website-leads.md) |
| Dashboard | See every agent at a glance (mine is a cartoon city) | [10](docs/10-dashboard.md) |

## Start here

1. Read **[00 – How to think about it](docs/00-mindset.md)** (5 min). It saves you weeks.
2. Read **[01 – Architecture](docs/01-architecture.md)** to see how the parts connect.
3. Then build in order. **One working piece per weekend** beats a half-built everything.

## The starter kit

Small, readable code you can copy. No secrets inside: you add yours in a `.env` file that git ignores.

```
starter/
├── server/harden.sh          # lock down a fresh Ubuntu/Oracle Linux server
├── approval_gate/gate.py     # the "ask before you act" core, with tests
├── telegram_bot/bot.py       # private bot: only your chat ID, /approve and /deny
├── agents/news_digest.py     # first agent: daily AI news summary to Telegram
├── systemd/                  # run it all as services and timers
└── voice/voice_server.py     # local speech-to-text + text-to-speech, 127.0.0.1 only
```

Quick start (on your server, after [chapter 02](docs/02-server.md)):

```bash
git clone https://github.com/Omkar6060/build-your-own-jarvis.git
cd build-your-own-jarvis
cp .env.example .env && chmod 600 .env    # fill in your own values
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q starter               # the approval gate tests
python starter/agents/news_digest.py --dry-run
```

## Security, in one screen

- **Secrets live in `.env` on the server, never in code, chat or screenshots.** See [SECURITY.md](SECURITY.md).
- **The bot answers one person: you.** Allowlist your Telegram chat ID.
- **Anything that sends, posts, deletes or spends goes through the approval gate.**
- **Local services listen on `127.0.0.1` only.** Reach them through SSH or Tailscale, not open ports.
- **Spending caps on every AI API key.** Agents loop; your card shouldn't.
- Full list: **[11 – Security checklist](docs/11-security-checklist.md)**.

## Real bugs I hit (so you don't)

[12 – Lessons and bugs](docs/12-lessons.md): two copies of a server fighting over one port, a config file that quietly reset my limits, a build script that tried to delete its own mounted folder, and more.

## Credits

- My brain runs on **[Hermes Agent](https://hermes-agent.nousresearch.com/)** by Nous Research (open source). Any agent framework works with this guide.
- Speech: [faster-whisper](https://github.com/SYSTRAN/faster-whisper) and [edge-tts](https://github.com/rany2/edge-tts).

## License

MIT. Use it, fork it, build something better, and tag me when you do.

⭐ If this helped, star the repo. I post the build story on Instagram and LinkedIn.
