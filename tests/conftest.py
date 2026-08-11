"""Pytest fixtures + invariants for the test suite.

Goal: make test pollution of the user's real Heard installation
*structurally impossible*. Several tests historically did not
monkeypatch `heard.config.CONFIG_DIR`, which meant they read and (in
some cases) WROTE into the user's actual
`~/Library/Application Support/heard/config.yaml`. That left the maintainer's
config.yaml in an invalid state (mixed flow+block YAML with a
half-stripped test value), which then bricked Heard.app launch — the
daemon and the UI both call `config.load()` at startup and crash on
the parse error.

The autouse fixture below monkeypatches `heard.config.CONFIG_DIR`,
`heard.config.DATA_DIR`, and `heard.config.MODELS_DIR` to subdirs of
pytest's per-test `tmp_path` for EVERY test. Tests that explicitly
isolate via their own autouse fixture still work — `monkeypatch` is
LIFO, so later patches override earlier ones cleanly.

If you find yourself wanting to OPT OUT of this for some reason
(e.g., testing that the daemon respects the user's real config),
don't. Mock the specific config value(s) you need instead — the
isolation invariant is more valuable than any one test's
convenience.
"""

from __future__ import annotations

import pytest


@pytest.fixture(scope="session", autouse=True)
def _heard_once_store_floor(tmp_path_factory):
    """Isolate notify's persistent one-shot store (~/.heard/notify-once.json) for the whole
    run. It's a module-level ~/.heard constant, not config.DATA_DIR-derived, so the per-test
    config isolation misses it. Set the ENV override (survives a heard.* module re-import)
    AND the module attr, so a NullTTS 'no voice' nudge in a test never writes the real file."""
    import os as _os

    d = tmp_path_factory.mktemp("heard-once")
    _os.environ["HEARD_NOTIFY_ONCE_PATH"] = str(d / "notify-once.json")
    from heard import notify as _notify
    _notify._ONCE_PATH = str(d / "notify-once.json")
    yield


@pytest.fixture(autouse=True)
def _heard_config_dirs_isolated(tmp_path, monkeypatch):
    """Point every test at a fresh, throwaway config + data dir."""
    cfg_dir = tmp_path / "config"
    data_dir = tmp_path / "data"
    models_dir = data_dir / "models"

    # Don't pre-create the dirs — code under test should call
    # `config.ensure_dirs()` (or accept the missing-file fallback)
    # rather than rely on the fixture's setup. Forcing that exposes
    # bugs where production code assumes the dirs already exist.

    monkeypatch.setattr("heard.config.CONFIG_DIR", cfg_dir)
    monkeypatch.setattr("heard.config.DATA_DIR", data_dir)
    monkeypatch.setattr("heard.config.MODELS_DIR", models_dir)
    # Derived path constants — patched explicitly so a stale
    # CONFIG_DIR-relative path doesn't leak through.
    monkeypatch.setattr("heard.config.CONFIG_PATH", cfg_dir / "config.yaml")
    monkeypatch.setattr("heard.config.SOCKET_PATH", data_dir / "daemon.sock")
    monkeypatch.setattr("heard.config.LOG_PATH", data_dir / "daemon.log")
    monkeypatch.setattr("heard.config.PID_PATH", data_dir / "daemon.pid")

    yield


@pytest.fixture(autouse=True)
def _no_periodic_update_check(monkeypatch):
    """Never let a test's `Daemon()` leak the background update-check thread.

    `Daemon.__init__` calls `_start_update_check()` →
    `updater.start_periodic_check(...)`, which spawns a NEVER-STOPPED daemon
    thread that sleeps 30s, hits the real GitHub releases API, and then writes
    `config.DATA_DIR / "update_check.json"`. That path is resolved at CALL
    time, and `_heard_config_dirs_isolated` re-points DATA_DIR per test — so a
    thread leaked by an early test lands its write inside whatever unrelated
    test happens to be running 30s later, clobbering
    `tests/test_updater.py`'s state file mid-assertion.

    That made the suite fail non-deterministically as a pure function of total
    runtime: while the whole run stayed under ~30s past the first `Daemon()`
    nothing fired, but a longer suite starts losing coin flips (a different
    updater test fails each run, and the leaked thread's `ev=update_available`
    line shows up in the victim's captured stdout).

    Stub the launcher out — no test exercises the periodic path; the tick's
    pieces (`check_for_update`, `mark_notified`, `should_check`) are tested
    directly.
    """
    import threading

    from heard import updater

    def _unstarted_thread(*_args, **_kwargs):
        # Same contract as the real one (a daemon Thread), just never started.
        return threading.Thread(
            target=lambda: None, daemon=True, name="heard-updater-stub"
        )

    monkeypatch.setattr(updater, "start_periodic_check", _unstarted_thread)


@pytest.fixture(autouse=True)
def _no_installed_hooks(monkeypatch):
    """Same isolation invariant, for the agent hook files.

    `onboarding.hook_installed()` reads the developer's REAL
    `~/.claude/settings.json` / `~/.codex/hooks.json` — the config-dir
    fixture above can't reach those, they're the agents' own files. The
    daemon's onboarding gate consults it (see
    `onboarding.resolve_onboarded`), so without this stub the narration
    tests would pass or fail depending on whether the machine running
    them happens to have Heard wired up.

    Default: no hooks installed. Stubbed at the ADAPTER level rather
    than at `hook_installed` itself, so the aggregator stays the real
    function under test. Tests that exercise the self-heal path
    monkeypatch these back to True — `monkeypatch` is LIFO, so a later
    patch in the test wins cleanly.
    """
    monkeypatch.setattr("heard.adapters.claude_code.is_installed", lambda: False)
    monkeypatch.setattr("heard.adapters.codex.is_installed", lambda: False)
