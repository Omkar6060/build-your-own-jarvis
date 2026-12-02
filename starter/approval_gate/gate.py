"""Approval gate: risky actions wait for a human "yes".

    gate = Gate("data/gate.json", approvers={"123456789"})

    @risky(gate, "Send an email")
    def send_email(to, subject, body): ...

    req = send_email(to="a@b.com", subject="Hi", body="...")   # queued, NOT sent
    gate.approve(req.id, approver="123456789")                 # runs once

Guarantees: random unguessable IDs, expiry, single use, approver allowlist,
exact preview of what will run, append-only decision log, 0600 files.
Standard library only.
"""
from __future__ import annotations

import json
import os
import secrets
import threading
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O/1/I confusion


class GateError(Exception):
    """Raised when an approval is refused (unknown, expired, used, not allowed)."""


@dataclass
class Request:
    id: str
    action: str
    description: str
    args: dict[str, Any]
    created: float
    expires: float
    status: str = "pending"  # pending | approved | denied | expired | failed
    decided_by: str | None = None
    result: Any = None
    preview: str = field(default="")


def _preview(description: str, args: dict[str, Any], limit: int = 600) -> str:
    lines = [f"🔐 {description}?"]
    for k, v in args.items():
        s = str(v).replace("\n", " ⏎ ")
        lines.append(f"• {k}: {s[:200]}{'…' if len(s) > 200 else ''}")
    out = "\n".join(lines)
    return out[:limit]


def _write_private(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)  # atomic
    os.chmod(path, 0o600)


class Gate:
    def __init__(self, store: str | Path, approvers: set[str] | None = None, ttl_seconds: int = 1800,
                 clock: Callable[[], float] = time.time):
        self.store = Path(store)
        self.log = self.store.with_name(self.store.stem + "_log.jsonl")
        self.approvers = {str(a) for a in (approvers or set())}
        if not self.approvers:
            raise ValueError("Give at least one approver (your Telegram chat ID).")
        self.ttl = ttl_seconds
        self.clock = clock
        self.actions: dict[str, Callable[..., Any]] = {}
        self._lock = threading.Lock()

    # ---------- storage
    def _load(self) -> dict[str, dict]:
        if not self.store.exists():
            return {}
        try:
            return json.loads(self.store.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            raise GateError(f"{self.store} is corrupted; fix or move it before continuing")

    def _save(self, data: dict[str, dict]) -> None:
        _write_private(self.store, json.dumps(data, indent=2, default=str))

    def _audit(self, event: str, req: Request, who: str | None = None) -> None:
        # Log the decision, not the arguments (they may contain private text).
        entry = {"t": round(self.clock(), 3), "event": event, "id": req.id, "action": req.action, "by": who}
        self.log.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.log, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    # ---------- API
    def register(self, name: str, fn: Callable[..., Any]) -> None:
        self.actions[name] = fn

    def request(self, action: str, description: str, **args: Any) -> Request:
        if action not in self.actions:
            raise GateError(f"Unknown action {action!r}; register it first")
        now = self.clock()
        with self._lock:
            data = self._load()
            rid = "".join(secrets.choice(ALPHABET) for _ in range(6))
            while rid in data:
                rid = "".join(secrets.choice(ALPHABET) for _ in range(6))
            req = Request(rid, action, description, args, now, now + self.ttl)
            req.preview = _preview(description, args) + f"\n\nApprove: /approve {rid}   Deny: /deny {rid}"
            data[rid] = asdict(req)
            self._save(data)
        self._audit("requested", req)
        return req

    def pending(self) -> list[Request]:
        now = self.clock()
        return [Request(**r) for r in self._load().values() if r["status"] == "pending" and r["expires"] > now]

    def _take(self, rid: str, who: str) -> tuple[dict, Request]:
        who = str(who)
        if who not in self.approvers:
            raise GateError("You are not allowed to approve requests.")
        data = self._load()
        raw = data.get(str(rid).strip().upper())
        if raw is None:
            raise GateError("No such request.")
        req = Request(**raw)
        if req.status != "pending":
            raise GateError(f"Request {req.id} is already {req.status}.")
        if self.clock() > req.expires:
            req.status = "expired"
            data[req.id] = asdict(req)
            self._save(data)
            self._audit("expired", req)
            raise GateError(f"Request {req.id} expired. Ask again.")
        return data, req

    def approve(self, rid: str, approver: str) -> Any:
        with self._lock:
            data, req = self._take(rid, approver)
            req.status, req.decided_by = "approved", str(approver)
            data[req.id] = asdict(req)
            self._save(data)  # mark used BEFORE running: no double execution
        self._audit("approved", req, str(approver))
        try:
            result = self.actions[req.action](**req.args)
        except Exception as e:  # report, don't crash the bot
            self._finish(req.id, "failed", f"{type(e).__name__}: {e}")
            self._audit("failed", req, str(approver))
            raise
        self._finish(req.id, "approved", result)
        return result

    def deny(self, rid: str, approver: str) -> None:
        with self._lock:
            data, req = self._take(rid, approver)
            req.status, req.decided_by = "denied", str(approver)
            data[req.id] = asdict(req)
            self._save(data)
        self._audit("denied", req, str(approver))

    def _finish(self, rid: str, status: str, result: Any) -> None:
        with self._lock:
            data = self._load()
            if rid in data:
                data[rid]["status"] = status
                data[rid]["result"] = str(result)[:500] if result is not None else None
                self._save(data)


def risky(gate: Gate, description: str):
    """Decorator: calling the function queues a request instead of running it."""
    def wrap(fn: Callable[..., Any]):
        gate.register(fn.__name__, fn)

        def queued(**kwargs: Any) -> Request:
            return gate.request(fn.__name__, description, **kwargs)
        queued.__name__ = fn.__name__
        queued.__doc__ = f"[RISKY, needs approval] {fn.__doc__ or ''}"
        return queued
    return wrap
