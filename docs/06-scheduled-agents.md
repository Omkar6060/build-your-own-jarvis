# 06 · Scheduled agents

These are the agents that make it feel alive: they work while you sleep and report to Telegram.

## First agent: daily AI news digest

[`news_digest.py`](../starter/agents/news_digest.py):

1. Reads a few RSS feeds you choose (`NEWS_FEEDS` in `.env`).
2. Keeps only items from the last 24 hours and removes duplicates.
3. Asks the LLM for a short digest: 5 bullets, why each matters, links.
4. Sends it to **your own** Telegram chat (sending to yourself is safe, no gate needed).

Try it without sending anything:

```bash
python starter/agents/news_digest.py --dry-run
```

## Run it every morning with systemd

```bash
mkdir -p ~/.config/systemd/user
cp starter/systemd/news-digest.* ~/.config/systemd/user/
# edit the paths inside if your repo isn't at ~/build-your-own-jarvis
systemctl --user daemon-reload
systemctl --user enable --now news-digest.timer
systemctl --user list-timers          # see when it runs next
journalctl --user -u news-digest -n 50 # read its logs
loginctl enable-linger "$USER"        # keep user timers running after you log out
```

Why systemd timers rather than cron: logs come for free (`journalctl`), missed runs catch up (`Persistent=true`), and you get sandboxing options.

## More agent ideas (same pattern)

| Agent | Input | Output |
|---|---|---|
| Reel/post ideas | your niche + today's news | 3 hooks + a short script, as a draft |
| Job hunter | job boards/RSS for your role | shortlist + tailored notes; **applying is risky → gate** |
| Learning coach | your study plan file | today's 1-hour task each morning |
| Weekly review | your notes + agent logs | Sunday summary of what got done |
| Site monitor | your website URL | alert only if it's down or changed |

## Make agents boring and safe

- **Idempotent:** running twice shouldn't double-send. Store "last sent" dates.
- **Timeouts and retries** on every network call.
- **Quiet by default:** only message you when there's something worth reading.
- **Budget:** cap tokens per run and count runs per day.

Next: [07 – Voice](07-voice.md)
