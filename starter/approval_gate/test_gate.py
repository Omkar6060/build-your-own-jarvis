import os
import stat

import pytest

from starter.approval_gate.gate import Gate, GateError, risky

ME = "111"


class Clock:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


@pytest.fixture
def setup(tmp_path):
    clock = Clock()
    gate = Gate(tmp_path / "gate.json", approvers={ME}, ttl_seconds=60, clock=clock)
    sent = []

    @risky(gate, "Send an email")
    def send_email(to, body):
        sent.append((to, body))
        return "sent"

    return gate, send_email, sent, clock, tmp_path


def test_request_does_not_run(setup):
    gate, send_email, sent, *_ = setup
    req = send_email(to="a@b.com", body="hi")
    assert sent == []
    assert req.status == "pending"
    assert "a@b.com" in req.preview and req.id in req.preview


def test_approve_runs_exactly_once(setup):
    gate, send_email, sent, *_ = setup
    req = send_email(to="a@b.com", body="hi")
    assert gate.approve(req.id, ME) == "sent"
    assert sent == [("a@b.com", "hi")]
    with pytest.raises(GateError):
        gate.approve(req.id, ME)
    assert len(sent) == 1


def test_only_allowed_approvers(setup):
    gate, send_email, sent, *_ = setup
    req = send_email(to="a@b.com", body="hi")
    with pytest.raises(GateError):
        gate.approve(req.id, "999")
    assert sent == []


def test_expiry(setup):
    gate, send_email, sent, clock, _ = setup
    req = send_email(to="a@b.com", body="hi")
    clock.t += 61
    with pytest.raises(GateError, match="expired"):
        gate.approve(req.id, ME)
    assert sent == []
    assert gate.pending() == []


def test_deny(setup):
    gate, send_email, sent, *_ = setup
    req = send_email(to="a@b.com", body="hi")
    gate.deny(req.id, ME)
    with pytest.raises(GateError):
        gate.approve(req.id, ME)
    assert sent == []


def test_ids_case_insensitive_and_unknown(setup):
    gate, send_email, sent, *_ = setup
    req = send_email(to="a@b.com", body="hi")
    gate.approve(req.id.lower(), ME)
    with pytest.raises(GateError, match="No such"):
        gate.approve("ZZZZZZ", ME)


def test_files_are_private_and_log_has_no_args(setup):
    gate, send_email, sent, _, tmp = setup
    req = send_email(to="secret@x.com", body="private text")
    gate.approve(req.id, ME)
    for f in (tmp / "gate.json", tmp / "gate_log.jsonl"):
        mode = stat.S_IMODE(os.stat(f).st_mode)
        assert mode == 0o600, oct(mode)
    log = (tmp / "gate_log.jsonl").read_text()
    assert "private text" not in log and "secret@x.com" not in log


def test_failure_is_recorded(tmp_path):
    gate = Gate(tmp_path / "g.json", approvers={ME})

    @risky(gate, "Explode")
    def boom():
        raise RuntimeError("nope")

    req = boom()
    with pytest.raises(RuntimeError):
        gate.approve(req.id, ME)
    with pytest.raises(GateError, match="already failed"):
        gate.approve(req.id, ME)


def test_needs_an_approver(tmp_path):
    with pytest.raises(ValueError):
        Gate(tmp_path / "g.json", approvers=set())
