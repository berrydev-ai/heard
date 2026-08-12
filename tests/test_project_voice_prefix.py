"""Project context propagation for opt-in voice prefixes."""

from __future__ import annotations

import json

import pytest

from heard.multi_agent import ProjectFlush


@pytest.fixture(autouse=True)
def _quiet_hotkey(monkeypatch):
    monkeypatch.setattr("heard.hotkey.start", lambda *args, **kwargs: None)
    monkeypatch.setattr("heard.accessibility.ensure_trusted", lambda **kwargs: True)
    yield


def _make_daemon(tmp_path, monkeypatch):
    monkeypatch.setattr("heard.config.CONFIG_DIR", tmp_path)
    monkeypatch.setattr("heard.config.MODELS_DIR", tmp_path / "models")
    monkeypatch.setattr("heard.config.SOCKET_PATH", tmp_path / "daemon.sock")
    monkeypatch.setattr("heard.config.LOG_PATH", tmp_path / "daemon.log")
    monkeypatch.setattr("heard.config.PID_PATH", tmp_path / "daemon.pid")
    real_load = __import__("heard.config", fromlist=["load"]).load

    def _load(*args, **kwargs):
        cfg = real_load(*args, **kwargs)
        cfg["onboarded"] = True
        return cfg

    monkeypatch.setattr("heard.config.load", _load)
    from heard.daemon import Daemon

    daemon = Daemon()
    daemon.cfg = _load()
    return daemon


def test_ask_speech_keeps_project_cwd(tmp_path, monkeypatch):
    daemon = _make_daemon(tmp_path, monkeypatch)
    calls = []
    daemon._start_speech = lambda text, **kwargs: calls.append((text, kwargs))
    monkeypatch.setattr(
        "heard.project_memory.answer",
        lambda *args, **kwargs: "The tests pass.",
    )

    daemon._handle(
        json.dumps(
            {
                "cmd": "ask",
                "question": "Are tests green?",
                "cwd": "/work/metis-mastra",
                "speak": True,
            }
        )
    )

    assert calls[0][1]["history_meta"]["cwd"] == "/work/metis-mastra"


def test_recap_speech_keeps_project_cwd(tmp_path, monkeypatch):
    daemon = _make_daemon(tmp_path, monkeypatch)
    calls = []
    daemon._start_speech = lambda text, **kwargs: calls.append((text, kwargs))
    monkeypatch.setattr(
        "heard.project_memory.recap",
        lambda *args, **kwargs: "Work is complete.",
    )

    daemon._handle(
        json.dumps(
            {
                "cmd": "recap",
                "cwd": "/work/metis-mastra",
                "speak": True,
            }
        )
    )

    assert calls[0][1]["history_meta"]["cwd"] == "/work/metis-mastra"


def test_project_summary_resolves_speaker_project_config(tmp_path, monkeypatch):
    daemon = _make_daemon(tmp_path, monkeypatch)
    calls = []
    loads = []
    daemon._start_speech = lambda text, **kwargs: calls.append((text, kwargs))
    monkeypatch.setattr(
        "heard.config.load",
        lambda cwd=None: loads.append(cwd)
        or {**daemon.cfg, "voice_prefix": "In Metis Mastra"},
    )
    pf = ProjectFlush(
        project_key="metis-mastra",
        label="metis-mastra",
        events=[{"tag": "tool_bash_test"}],
        member_session_ids=["agent-a"],
        speaker_session_id="agent-a",
        cwd="/work/metis-mastra",
        voice_override=None,
        is_primary=True,
    )

    daemon._enqueue_project_summary("Tests passed.", pf, via="project_flush")

    assert loads == ["/work/metis-mastra"]
    assert calls[0][1]["cfg"]["voice_prefix"] == "In Metis Mastra"
    assert calls[0][1]["history_meta"] == {
        "kind": "project_summary",
        "tag": "project_summary",
        "neutral": "",
        "profile": calls[0][1]["cfg"].get("verbosity", "normal"),
        "repo_name": "metis-mastra",
        "cwd": "/work/metis-mastra",
        "via": "project_flush",
    }

    daemon._enqueue_project_summary("Caught up.", pf, via="resume_catch_up")
    assert calls[1][1]["history_meta"]["via"] == "resume_catch_up"
    assert calls[1][1]["history_meta"]["cwd"] == "/work/metis-mastra"


def test_summary_without_cwd_cannot_use_global_voice_prefix(tmp_path, monkeypatch):
    daemon = _make_daemon(tmp_path, monkeypatch)
    cfg = {**daemon.cfg, "voice_prefix": "Globally configured"}
    assert daemon._with_project_prefix(
        "Account updated.", cfg, {"kind": "project_summary", "cwd": ""}
    ) == "Account updated."
