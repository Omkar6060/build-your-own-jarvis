# 10 · Dashboard (mine is a city 🏙️)

I wanted to *see* my agents working, so I built **Hermesville**: every automation is a building, every agent a little worker, and the lights show what ran today.

You don't need a city. You need **one status file** and a page that reads it.

## 1. Every agent writes a status line

```json
{"agent": "news_digest", "last_run": "2026-12-02T07:30:05Z", "ok": true, "summary": "Sent 5 stories"}
```

Write it to `data/status/<agent>.json` at the end of each run. That's it.

## 2. Serve it safely

- **Private by default.** Serve the dashboard on `127.0.0.1` and open it over Tailscale/SSH tunnel, or put it behind a login (password + 2FA).
- **Public demo ≠ real data.** If you publish a demo (like my GitHub Pages city), feed it **fake sample data**. Never expose real logs, chat text, IPs or server paths.
- Make it a **PWA** (manifest + service worker) and it installs on your phone like an app.

## 3. Make it fun

Things that made mine worth opening:

- Buildings light up when their agent ran today, and go dark when it failed.
- A "construction site" for the next agent you're building (good motivation).
- Click a building to see the last 5 runs.

Next: [11 – Security checklist](11-security-checklist.md)
