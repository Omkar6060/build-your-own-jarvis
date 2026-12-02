"""Shared helpers: load .env, talk to Telegram, call an OpenAI-compatible LLM.

No secrets live in this file. Everything comes from the .env file at the repo root
(or real environment variables, which win).
"""
from __future__ import annotations

import json
import os
import stat
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load_env(path: Path | None = None) -> None:
    """Minimal .env loader (KEY=VALUE lines). Warns if the file is readable by others."""
    path = path or ROOT / ".env"
    if not path.exists():
        return
    if os.name == "posix" and stat.S_IMODE(path.stat().st_mode) & 0o077:
        print(f"⚠️  {path} is readable by other users. Run: chmod 600 {path}", file=sys.stderr)
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def env(name: str, default: str | None = None, required: bool = False) -> str:
    val = os.environ.get(name, default)
    if required and not val:
        sys.exit(f"Missing {name}. Add it to .env (see .env.example).")
    return val or ""


def allowed_chats() -> set[str]:
    return {c.strip() for c in env("TELEGRAM_ALLOWED_CHAT_IDS").split(",") if c.strip()}


def _post_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 60, retries: int = 2) -> dict:
    data = json.dumps(payload).encode()
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            # Never print the URL: Telegram URLs contain the bot token.
            body = e.read().decode(errors="replace")[:300]
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(2 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code}: {body}") from None
        except urllib.error.URLError as e:
            if attempt < retries:
                time.sleep(2 * (attempt + 1))
                continue
            raise RuntimeError(f"Network error: {e.reason}") from None
    raise RuntimeError("unreachable")


# ---------------- Telegram
def tg(method: str, **params) -> dict:
    token = env("TELEGRAM_BOT_TOKEN", required=True)
    return _post_json(f"https://api.telegram.org/bot{token}/{method}", params, timeout=70)


def tg_send(chat_id: str, text: str, buttons: list[list[tuple[str, str]]] | None = None) -> None:
    params: dict = {"chat_id": chat_id, "text": text[:4000], "disable_web_page_preview": True}
    if buttons:
        params["reply_markup"] = {"inline_keyboard": [[{"text": t, "callback_data": d} for t, d in row] for row in buttons]}
    tg("sendMessage", **params)


# ---------------- LLM (OpenAI-compatible: OpenAI, OpenRouter, Groq, Ollama, ...)
def llm(system: str, user: str, max_tokens: int = 700) -> str:
    base = env("LLM_BASE_URL", "http://127.0.0.1:11434/v1").rstrip("/")
    key = env("LLM_API_KEY", "ollama")
    model = env("LLM_MODEL", required=True)
    out = _post_json(f"{base}/chat/completions",
                     {"model": model, "max_tokens": max_tokens, "temperature": 0.3,
                      "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
                     headers={"Authorization": f"Bearer {key}"}, timeout=120)
    return out["choices"][0]["message"]["content"].strip()


def write_status(agent: str, ok: bool, summary: str) -> None:
    """One status file per agent, for your dashboard (chapter 10)."""
    d = DATA / "status"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{agent}.json").write_text(json.dumps(
        {"agent": agent, "last_run": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ok": ok, "summary": summary[:200]}))
