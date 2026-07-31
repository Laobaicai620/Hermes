"""A prompt that lands mid-turn is redirected or queued, never dropped.

Before this, ``prompt.submit`` on a running session returned ``session busy``,
forcing clients into a deadline-bounded busy-retry. When turn teardown outlived
the deadline — e.g. a slow, non-interruptible tool (``web_search``) still
running when the user hit stop — the resubmitted message was silently dropped
("it just doesn't listen"). The gateway now applies the ``busy_input_mode``
policy: redirect the live turn by default, with the legacy interrupt + queue
path retained as a compatibility fallback.
"""

import threading
import time
import types

import tools.async_delegation as ad
from tui_gateway import server


def _session(agent=None, **extra):
    return {
        "agent": agent if agent is not None else types.SimpleNamespace(),
        "session_key": "session-key",
        "history": [],
        "history_lock": threading.Lock(),
        "history_version": 0,
        "running": False,
        "transport": None,
        "attached_images": [],
        **extra,
    }


# ── _enqueue_prompt ────────────────────────────────────────────────────────

def test_enqueue_pins_text_and_transport():
    session = _session()
    server._enqueue_prompt(session, "hello", "ws-1")
    assert session["queued_prompt"] == {"text": "hello", "transport": "ws-1"}


def test_goal_resume_never_displaces_an_older_real_user_prompt():
    session = _session(queued_prompt={"text": "older user", "transport": "ws-user"})

    server._enqueue_prompt(
        session,
        "[Continuing toward your standing goal]\nGoal: finish safely",
        "ws-goal",
        display_kind="goal_resume",
        display_metadata={"display_text": "/goal resume"},
    )

    assert session["queued_prompt"] == {
        "text": "older user",
        "transport": "ws-user",
    }


def test_real_user_prompt_displaces_a_queued_synthetic_goal_resume():
    session = _session(
        queued_prompt={
            "text": "[Continuing toward your standing goal]\nGoal: finish safely",
            "transport": "ws-goal",
            "display_kind": "goal_resume",
            "display_metadata": {"display_text": "/goal resume"},
        }
    )

    server._enqueue_prompt(session, "new real user", "ws-user")

    assert session["queued_prompt"] == {
        "text": "new real user",
        "transport": "ws-user",
    }


# ── _handle_busy_submit (policy) ───────────────────────────────────────────

def test_busy_interrupt_mode_redirects_active_turn(monkeypatch):
    monkeypatch.setattr(server, "_load_busy_input_mode", lambda: "interrupt")
    seen = []
    agent = types.SimpleNamespace(
        _supports_active_turn_redirect=True,
        redirect=lambda text: seen.append(text) or True,
        interrupt=lambda *a, **k: (_ for _ in ()).throw(
            AssertionError("redirect must not hard-interrupt")
        ),
    )
    session = _session(agent=agent, running=True)
    session["inflight_turn"] = {"user": "original request", "assistant": "partial reply"}

    resp = server._handle_busy_submit("r1", "sid", session, "redirect", "ws-1")

    assert resp["result"]["status"] == "redirected"
    assert seen == ["redirect"]
    # Appended, not overwritten: the original prompt must stay recoverable.
    assert session["inflight_turn"]["user"] == "original request"
    assert session["inflight_turn"]["corrections"] == ["redirect"]
    assert session.get("queued_prompt") is None








def test_busy_goal_resume_is_queued_with_projection_not_redirected(monkeypatch):
    monkeypatch.setattr(server, "_load_busy_input_mode", lambda: "interrupt")
    redirected = []
    agent = types.SimpleNamespace(
        _supports_active_turn_redirect=True,
        redirect=lambda text: redirected.append(text) or True,
        interrupt=lambda *a, **k: None,
    )
    session = _session(agent=agent, running=True)
    canonical = "[Continuing toward your standing goal]\nGoal: finish safely"

    resp = server._handle_busy_submit(
        "r1",
        "sid",
        session,
        canonical,
        "ws-1",
        display_kind="goal_resume",
        display_metadata={"display_text": "/goal resume"},
    )

    assert resp is not None
    assert resp["result"]["status"] == "queued"
    assert redirected == []
    assert session["queued_prompt"] == {
        "text": canonical,
        "transport": "ws-1",
        "display_kind": "goal_resume",
        "display_metadata": {"display_text": "/goal resume"},
    }


def test_busy_interrupt_mode_ignores_completed_background_delegation(monkeypatch):
    """A terminal delegation must not suppress normal busy-turn interruption."""
    monkeypatch.setattr(server, "_load_busy_input_mode", lambda: "interrupt")
    calls = {"interrupt": 0}
    agent = types.SimpleNamespace(
        interrupt=lambda *a, **k: calls.__setitem__("interrupt", calls["interrupt"] + 1)
    )
    session = _session(agent=agent, running=True)

    with ad._records_lock:
        ad._records["deleg_completed"] = {
            "delegation_id": "deleg_completed",
            "status": "completed",
            "session_key": "session-key",
            "origin_ui_session_id": "sid",
        }

    try:
        resp = server._handle_busy_submit("r1", "sid", session, "continue", "ws-1")
    finally:
        with ad._records_lock:
            ad._records.clear()

    assert resp["result"]["status"] == "queued"
    assert calls["interrupt"] == 1
    assert session["queued_prompt"]["text"] == "continue"




def test_busy_steer_mode_injects_when_accepted(monkeypatch):
    monkeypatch.setattr(server, "_load_busy_input_mode", lambda: "steer")
    agent = types.SimpleNamespace(steer=lambda text: True, interrupt=lambda *a, **k: None)
    session = _session(agent=agent, running=True)

    resp = server._handle_busy_submit("r1", "sid", session, "nudge", "ws-1")

    assert resp["result"]["status"] == "steered"
    assert session.get("queued_prompt") is None






def test_busy_helper_retries_when_turn_finished(monkeypatch):
    monkeypatch.setattr(server, "_load_busy_input_mode", lambda: "interrupt")
    session = _session(running=False)

    assert server._handle_busy_submit("r1", "sid", session, "run now", "ws-1") is None
    assert session.get("queued_prompt") is None






def test_busy_interrupt_mode_queues_multimodal_payload_instead_of_redirect(monkeypatch):
    monkeypatch.setattr(server, "_load_busy_input_mode", lambda: "interrupt")
    seen = []
    rich = [
        {"type": "text", "text": "caption"},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64,abc"}},
    ]
    agent = types.SimpleNamespace(
        _supports_active_turn_redirect=True,
        redirect=lambda text: seen.append(text) or True,
        interrupt=lambda *a, **k: None,
    )
    session = _session(agent=agent, running=True)

    resp = server._handle_busy_submit("r1", "sid", session, rich, "ws-1")

    assert resp["result"]["status"] == "queued"
    assert seen == []
    assert session["queued_prompt"]["text"] == rich


# ── _drain_queued_prompt ───────────────────────────────────────────────────

def test_drain_fires_queued_prompt_and_claims_running(monkeypatch):
    fired = {}
    monkeypatch.setattr(
        server, "_run_prompt_submit",
        lambda rid, sid, session, text: fired.update(rid=rid, sid=sid, text=text),
    )
    session = _session(queued_prompt={"text": "go", "transport": "ws-9"})

    assert server._drain_queued_prompt("r1", "sid", session) is True
    assert fired == {"rid": "r1", "sid": "sid", "text": "go"}
    assert session["running"] is True
    assert session["queued_prompt"] is None
    assert session["transport"] == "ws-9"






def test_drain_carries_goal_resume_projection(monkeypatch):
    fired = {}
    monkeypatch.setattr(server, "_goal_continuation_active", lambda *_args: True)

    def _run(rid, sid, session, text, **kwargs):
        fired.update(rid=rid, sid=sid, text=text, **kwargs)

    monkeypatch.setattr(server, "_run_prompt_submit", _run)
    canonical = "[Continuing toward your standing goal]\nGoal: finish safely"
    session = _session(
        queued_prompt={
            "text": canonical,
            "transport": "ws-9",
            "display_kind": "goal_resume",
            "display_metadata": {"display_text": "/goal resume"},
        }
    )

    assert server._drain_queued_prompt("r1", "sid", session) is True
    assert fired == {
        "rid": "r1",
        "sid": "sid",
        "text": canonical,
        "display_kind": "goal_resume",
        "display_metadata": {"display_text": "/goal resume"},
    }


def test_drain_drops_goal_resume_after_pause(monkeypatch):
    fired = []
    monkeypatch.setattr(server, "_goal_continuation_active", lambda *_args: False)
    monkeypatch.setattr(
        server,
        "_run_prompt_submit",
        lambda *args, **kwargs: fired.append((args, kwargs)),
    )
    session = _session(
        queued_prompt={
            "text": "[Continuing toward your standing goal]\nGoal: finish safely",
            "transport": "ws-9",
            "display_kind": "goal_resume",
        }
    )

    assert server._drain_queued_prompt("r1", "sid", session) is False
    assert fired == []
    assert session["queued_prompt"] is None
    assert session["running"] is False


def test_run_prompt_submit_drops_stale_direct_goal_followup(monkeypatch):
    monkeypatch.setattr(server, "_goal_continuation_active", lambda *_args: False)
    session = _session(running=True, inflight_turn={"user": "synthetic"})

    server._run_prompt_submit(
        "r1",
        "sid",
        session,
        "[Continuing toward your standing goal]\nGoal: finish safely",
        display_kind="goal_continue",
    )

    assert session["running"] is False
    assert session.get("inflight_turn") is None


def test_drain_releases_running_on_dispatch_failure(monkeypatch):
    def _boom(*a, **k):
        raise RuntimeError("dispatch failed")
    monkeypatch.setattr(server, "_run_prompt_submit", _boom)
    session = _session(queued_prompt={"text": "go", "transport": None})

    assert server._drain_queued_prompt("r1", "sid", session) is True
    # Failure must not leave the session wedged as running.
    assert session["running"] is False


