# Project Voice Prefix Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an opt-in `voice_prefix` key to the nearest `.heard.yaml` so every project-scoped utterance starts with the exact configured phrase and Heard-managed comma.

**Architecture:** Preserve the existing layered config resolver and carry its per-event config snapshot through the speech queue. At drain time, one deterministic helper either applies the custom project prefix or delegates to the existing multi-agent `Now on <project>` behavior; projectless speech never qualifies because it has no cwd in history metadata. Extend `ProjectFlush` with its speaker cwd and use one daemon helper for normal and resume-time summary enqueueing so delayed summaries resolve the same nearest `.heard.yaml` as live events.

**Tech Stack:** Python 3.11-3.14, PyYAML, pytest, Ruff, the existing `Daemon` speech queue and `MultiAgentRouter`.

## Global Constraints

- The configured phrase is exact user-authored speech; do not derive, title-case, translate, or send it to a narration model.
- Normalize with `configured_prefix.strip().rstrip(",").rstrip()` and add exactly `, ` before the original text.
- Only a non-empty string is usable; nulls and non-string YAML values are ignored without disrupting speech.
- Apply the prefix to every consecutive project-scoped utterance, exactly once, at playback order.
- Projectless onboarding, resume, referral/account, preview, and legacy plain-speak output stays unprefixed.
- A custom prefix replaces the existing `Now on <project>.` tag for that utterance; without one, existing behavior is byte-for-byte unchanged.
- Spoken history stores the final prefixed output; neutral source text stays unchanged.
- Never include the user-authored prefix in analytics.
- Keep every file read/write explicit about `encoding="utf-8"`.

---

### Task 1: Configured prefix at the speech output boundary

**Files:**
- Modify: `heard/config.py:33-64`
- Modify: `heard/daemon.py:2633-2695`
- Modify: `tests/test_config.py:1-60`
- Modify: `tests/test_project_tag.py:1-105`
- Modify: `tests/test_speech_queue.py:57-95`

**Interfaces:**
- Consumes: `config.load(cwd: str | Path | None) -> dict[str, Any]`, queue `cfg` snapshots, and `history_meta["cwd"]`.
- Produces: `config.DEFAULTS["voice_prefix"] == ""` and `Daemon._with_project_prefix(text: str, cfg: dict | None, hmeta: dict | None) -> str`.

- [ ] **Step 1: Write failing config-layering tests**

Add tests with literal expectations to `tests/test_config.py`:

```python
def test_voice_prefix_defaults_to_disabled(tmp_path):
    with patch.object(config, "CONFIG_PATH", tmp_path / "missing.yaml"):
        assert config.load()["voice_prefix"] == ""


def test_nearest_project_voice_prefix_wins(tmp_path):
    root = tmp_path / "metis-mastra"
    nested = root / "services" / "api"
    nested.mkdir(parents=True)
    (root / ".heard.yaml").write_text(
        'voice_prefix: "In Metis Mastra"\n', encoding="utf-8"
    )
    (root / "services" / ".heard.yaml").write_text(
        'voice_prefix: "In the API"\n', encoding="utf-8"
    )

    with patch.object(config, "CONFIG_PATH", tmp_path / "missing.yaml"):
        assert config.load(cwd=nested)["voice_prefix"] == "In the API"
```

- [ ] **Step 2: Run the config tests and verify RED**

Run:

```bash
PYTHONPATH=. ../../.venv/bin/pytest -q \
  tests/test_config.py::test_voice_prefix_defaults_to_disabled \
  tests/test_config.py::test_nearest_project_voice_prefix_wins
```

Expected: the default assertion fails with `KeyError: 'voice_prefix'`; the nearest-file test already exercises the real resolver and may pass.

- [ ] **Step 3: Add the default configuration key**

Add this documented entry near the other narration-output settings in `config.DEFAULTS`:

```python
    # Exact opt-in phrase prepended to project-scoped speech. Intended for the
    # nearest .heard.yaml; Heard adds the comma separator at playback time.
    # Empty preserves existing narration and project-switch behavior.
    "voice_prefix": "",
```

- [ ] **Step 4: Re-run the config tests and verify GREEN**

Run the command from Step 2. Expected: `2 passed`.

- [ ] **Step 5: Write failing output-transform tests**

Extend `tests/test_project_tag.py` with behavior-level cases. The production mutation each test catches is omission or unconditional application of the output prefix:

```python
@pytest.mark.parametrize(
    ("configured", "expected"),
    [
        ("In Metis Mastra", "In Metis Mastra, Running tests."),
        ("  In Metis Mastra,  ", "In Metis Mastra, Running tests."),
        ("In Metis Mastra,,,", "In Metis Mastra, Running tests."),
        ("", "Now on heard. Running tests."),
        ("   ", "Now on heard. Running tests."),
        (None, "Now on heard. Running tests."),
        (True, "Now on heard. Running tests."),
        (["In Metis Mastra"], "Now on heard. Running tests."),
    ],
)
def test_project_voice_prefix_is_normalized_and_safe(
    tmp_path, monkeypatch, configured, expected
):
    d = _make_daemon(tmp_path, monkeypatch)
    cfg = {**d.cfg, "voice_prefix": configured}
    assert d._with_project_prefix(
        "Running tests.", cfg, {"cwd": "/work/metis-mastra", "repo_name": "heard"}
    ) == expected


def test_project_voice_prefix_applies_to_every_utterance(tmp_path, monkeypatch):
    d = _make_daemon(tmp_path, monkeypatch)
    cfg = {**d.cfg, "voice_prefix": "In Metis Mastra"}
    meta = {"cwd": "/work/metis-mastra", "repo_name": "heard"}

    assert d._with_project_prefix("First.", cfg, meta) == "In Metis Mastra, First."
    assert d._with_project_prefix("Second.", cfg, meta) == "In Metis Mastra, Second."


def test_voice_prefix_requires_project_cwd(tmp_path, monkeypatch):
    d = _make_daemon(tmp_path, monkeypatch)
    cfg = {**d.cfg, "voice_prefix": "In Metis Mastra"}

    assert d._with_project_prefix("Welcome back.", cfg, {}) == "Welcome back."
    assert d._with_project_prefix("Account updated.", cfg, None) == "Account updated."
```

- [ ] **Step 6: Run the transform tests and verify RED**

Run:

```bash
PYTHONPATH=. ../../.venv/bin/pytest -q tests/test_project_tag.py
```

Expected: new tests fail with `AttributeError: 'Daemon' object has no attribute '_with_project_prefix'`; existing project-tag tests pass.

- [ ] **Step 7: Implement the minimal central transform**

Add this method beside `_with_project_tag`, and route `_drain_queue` through it:

```python
    def _with_project_prefix(
        self,
        text: str,
        cfg: dict | None,
        hmeta: dict | None,
    ) -> str:
        """Apply an explicit project voice prefix, else preserve the
        automatic multi-agent project-switch tag."""
        meta = hmeta or {}
        cwd = meta.get("cwd")
        raw = (cfg or {}).get("voice_prefix")
        if cwd and isinstance(raw, str):
            prefix = raw.strip().rstrip(",").rstrip()
            if prefix:
                _log("voice_prefix_applied", has_project=True)
                return f"{prefix}, {text}"
        return self._with_project_tag(text, hmeta)
```

Replace the drain transform with:

```python
            text = self._with_project_prefix(text, cfg, hmeta)
```

Do not add the prefix in `_start_speech`: mic-deferred items re-enter the queue and must not accumulate prefixes.

- [ ] **Step 8: Verify transformed output and history**

First run `tests/test_project_tag.py`. Then add a queue-level regression to `tests/test_speech_queue.py` using the existing `_make_daemon`, fake `_speak`, and queue-drain wait pattern:

```python
def test_history_records_final_project_prefixed_text(tmp_path, monkeypatch):
    daemon = _make_daemon(tmp_path, monkeypatch)
    spoken = []
    recorded = []
    daemon._speak = lambda text, cancel, **kwargs: spoken.append(text)
    monkeypatch.setattr("heard.history.append", recorded.append)
    monkeypatch.setattr("heard.history.new_utterance_id", lambda: "utt-prefix")

    cfg = {**daemon.cfg, "voice_prefix": "In Metis Mastra"}
    daemon._start_speech(
        "Running tests.",
        cfg=cfg,
        history_meta={
            "kind": "tool_pre",
            "neutral": "Running tests",
            "cwd": "/work/metis-mastra",
        },
    )
    deadline = time.monotonic() + 2.0
    while time.monotonic() < deadline:
        with daemon._queue_cv:
            drained = not daemon._queue and (
                daemon._speech_worker is None or not daemon._speech_worker.is_alive()
            )
        if drained:
            break
        time.sleep(0.02)

    assert spoken == ["In Metis Mastra, Running tests."]
    assert recorded[0]["spoken"] == "In Metis Mastra, Running tests."
    assert recorded[0]["neutral"] == "Running tests"
```

Run:

```bash
PYTHONPATH=. ../../.venv/bin/pytest -q tests/test_config.py tests/test_project_tag.py tests/test_speech_queue.py
```

Expected: all selected tests pass.

- [ ] **Step 9: Commit the output-boundary behavior**

```bash
git add -- heard/config.py heard/daemon.py tests/test_config.py tests/test_project_tag.py tests/test_speech_queue.py
git commit -m "feat: prefix project voice output from yaml"
```

---

### Task 2: Preserve project context for commands and delayed summaries

**Files:**
- Modify: `heard/multi_agent.py:317-332, 850-885, 1025-1057`
- Modify: `heard/daemon.py:891-931, 2949-2990, 3997-4062`
- Modify: `tests/test_multi_agent.py:34-175, 517-545`
- Create: `tests/test_project_voice_prefix.py`

**Interfaces:**
- Consumes: `MultiAgentRouter.note_event(session_id: str, cwd: str, path_hint: str | None = None)`, `config.load(cwd: str | Path | None)`, and Task 1's drain-time transform.
- Produces: `ProjectFlush.cwd: str` and `Daemon._enqueue_project_summary(summary: str, pf: ProjectFlush, *, via: str) -> None`.

- [ ] **Step 1: Write failing router cwd tests**

Add literal assertions to the existing normal-flush and force-flush tests in
`tests/test_multi_agent.py`. In
`test_project_flush_idle_drain_aggregates_same_project`, make the two grouped
sessions retain one `repo_name` but distinct cwd values, then prove the newer
speaker's cwd wins:

```python
r._sessions["a1"].cwd = "/Users/x/projects/api/worker-one"
r._sessions["a2"].cwd = "/Users/x/projects/api/worker-two"
```

After the existing `api = by_label["api"]` line, add:

```python
assert api.speaker_session_id == "a2"
assert api.cwd == "/Users/x/projects/api/worker-two"
```

In `test_force_flush_all_returns_every_project_regardless_of_idle`, add:

```python
by_label = {pf.label: pf for pf in flushes}
assert by_label["api"].cwd == "/x/api"
assert by_label["web"].cwd == "/x/web"
```

- [ ] **Step 2: Run router tests and verify RED**

Run:

```bash
PYTHONPATH=. ../../.venv/bin/pytest -q tests/test_multi_agent.py -k "project_flush or force_flush"
```

Expected: new assertions fail because `ProjectFlush` has no `cwd` attribute.

- [ ] **Step 3: Carry speaker cwd in both flush constructors**

Extend the dataclass:

```python
    cwd: str                          # speaker session cwd for project config resolution
```

Set it in `collect_project_flushes` and `force_flush_all`:

```python
                        cwd=speaker.cwd,
```

Do not re-derive a path from `repo_name`; the session already owns the source cwd.

- [ ] **Step 4: Re-run router tests and verify GREEN**

Run the command from Step 2. Expected: all selected tests pass.

- [ ] **Step 5: Write failing command and summary enqueue tests**

Create `tests/test_project_voice_prefix.py`. Reuse the daemon isolation fixture style from `tests/test_project_tag.py`. Patch `_start_speech` with a recorder and external answer/recap functions only at the network/LLM boundary.

For `ask`:

```python
def test_ask_speech_keeps_project_cwd(tmp_path, monkeypatch):
    daemon = _make_daemon(tmp_path, monkeypatch)
    calls = []
    daemon._start_speech = lambda text, **kwargs: calls.append((text, kwargs))
    monkeypatch.setattr("heard.project_memory.answer", lambda *args, **kwargs: "The tests pass.")

    daemon._handle(json.dumps({
        "cmd": "ask",
        "question": "Are tests green?",
        "cwd": "/work/metis-mastra",
        "speak": True,
    }))

    assert calls[0][1]["history_meta"]["cwd"] == "/work/metis-mastra"
```

Add the recap case with a literal result and cwd assertion:

```python
def test_recap_speech_keeps_project_cwd(tmp_path, monkeypatch):
    daemon = _make_daemon(tmp_path, monkeypatch)
    calls = []
    daemon._start_speech = lambda text, **kwargs: calls.append((text, kwargs))
    monkeypatch.setattr(
        "heard.project_memory.recap",
        lambda *args, **kwargs: "Work is complete.",
    )

    daemon._handle(json.dumps({
        "cmd": "recap",
        "cwd": "/work/metis-mastra",
        "speak": True,
    }))

    assert calls[0][1]["history_meta"]["cwd"] == "/work/metis-mastra"
```

For summaries, instantiate a real `ProjectFlush` and test the new helper:

```python
def test_project_summary_resolves_speaker_project_config(tmp_path, monkeypatch):
    daemon = _make_daemon(tmp_path, monkeypatch)
    calls = []
    loads = []
    daemon._start_speech = lambda text, **kwargs: calls.append((text, kwargs))
    monkeypatch.setattr(
        "heard.config.load",
        lambda cwd=None: loads.append(cwd) or {**daemon.cfg, "voice_prefix": "In Metis Mastra"},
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
```

Call the helper a second time and assert the resume route exactly:

```python
daemon._enqueue_project_summary("Caught up.", pf, via="resume_catch_up")
assert calls[1][1]["history_meta"]["via"] == "resume_catch_up"
assert calls[1][1]["history_meta"]["cwd"] == "/work/metis-mastra"
```

Add a projectless transform assertion using the Task 1 helper; config may
contain a global phrase, but an empty cwd cannot qualify:

```python
def test_summary_without_cwd_cannot_use_global_voice_prefix(tmp_path, monkeypatch):
    daemon = _make_daemon(tmp_path, monkeypatch)
    cfg = {**daemon.cfg, "voice_prefix": "Globally configured"}
    assert daemon._with_project_prefix(
        "Account updated.", cfg, {"kind": "project_summary", "cwd": ""}
    ) == "Account updated."
```

- [ ] **Step 6: Run the new integration tests and verify RED**

Run:

```bash
PYTHONPATH=. ../../.venv/bin/pytest -q tests/test_project_voice_prefix.py
```

Expected: ask/recap cwd assertions fail; summary tests fail because `_enqueue_project_summary` does not exist.

- [ ] **Step 7: Implement one summary enqueue boundary**

Add beside `_drain_pending_as_summary`:

```python
    def _enqueue_project_summary(
        self,
        summary: str,
        pf: multi_agent_mod.ProjectFlush,
        *,
        via: str,
    ) -> None:
        cfg = config.load(cwd=pf.cwd)
        self.router.note_flush_spoken(pf.speaker_session_id)
        self._start_speech(
            summary,
            cfg=cfg,
            persona=self.persona,
            session_id=pf.speaker_session_id,
            voice_override=pf.voice_override,
            coexists=True,
            history_meta={
                "kind": "project_summary",
                "tag": "project_summary",
                "neutral": "",
                "profile": cfg.get("verbosity", "normal"),
                "repo_name": pf.label,
                "cwd": pf.cwd,
                "via": via,
            },
        )
```

Replace both duplicated `note_flush_spoken` plus `_start_speech` blocks with:

```python
self._enqueue_project_summary(summary, pf, via="project_flush")
```

and:

```python
self._enqueue_project_summary(summary, pf, via="resume_catch_up")
```

Keep summary generation on `self.persona` so this change only affects prefix configuration and metadata, not narration wording or persona selection.

- [ ] **Step 8: Add cwd to ask and recap history metadata**

In both project-scoped command dictionaries add:

```python
"cwd": cwd or "",
```

No cwd is synthesized when the caller did not supply one.

- [ ] **Step 9: Verify all project-prefix paths**

Run:

```bash
PYTHONPATH=. ../../.venv/bin/pytest -q \
  tests/test_project_voice_prefix.py \
  tests/test_project_tag.py \
  tests/test_multi_agent.py \
  tests/test_project_memory.py \
  tests/test_speech_queue.py
```

Expected: all selected tests pass, including normal and resume summary paths.

- [ ] **Step 10: Commit project-context propagation**

```bash
git add -- heard/multi_agent.py heard/daemon.py tests/test_multi_agent.py tests/test_project_voice_prefix.py
git commit -m "fix: retain project config for delayed speech"
```

---

### Task 3: User and contributor documentation, then full verification

**Files:**
- Modify: `README.md:106-116`
- Modify: `AGENTS.md:125-145`

**Interfaces:**
- Consumes: the final `.heard.yaml` key and speech behavior from Tasks 1-2.
- Produces: a copyable user configuration example and current daemon/config module-map contracts.

- [ ] **Step 1: Document the user-facing option**

Expand the README tuning section with this concise example:

````markdown
To give every utterance from one project a fixed spoken lead, add this at the
project root:

```yaml
# .heard.yaml
voice_prefix: "In Metis Mastra"
```

Heard adds the comma automatically: “In Metis Mastra, running the tests.”
Projects without `voice_prefix` keep the normal narration behavior.
````

- [ ] **Step 2: Keep the canonical module map current**

Update the `heard/daemon.py` row to say the speech drain applies an opt-in
project `voice_prefix` before TTS and otherwise retains switch tagging. Update
the `heard/config.py` row to identify `voice_prefix` as a layered, project-local
spoken phrase that defaults empty and is never analytics metadata.

- [ ] **Step 3: Run documentation and diff hygiene checks**

Run:

```bash
git diff --check
rg -n "voice_prefix|In Metis Mastra" README.md AGENTS.md heard tests
```

Expected: `git diff --check` exits 0; search results include the default,
implementation, tests, README example, and both relevant module-map rows.

- [ ] **Step 4: Run focused tests once more**

Run:

```bash
PYTHONPATH=. ../../.venv/bin/pytest -q \
  tests/test_config.py \
  tests/test_project_tag.py \
  tests/test_project_voice_prefix.py \
  tests/test_multi_agent.py \
  tests/test_speech_queue.py
```

Expected: all selected tests pass.

- [ ] **Step 5: Run the full repository gate**

Run:

```bash
PYTHONPATH=. ../../.venv/bin/ruff check heard/ tests/
PYTHONPATH=. ../../.venv/bin/pytest -q
```

Expected: Ruff reports `All checks passed!`; pytest reports at least the 1,014
baseline tests plus the new cases with 0 failures.

- [ ] **Step 6: Inspect the final change set**

Run:

```bash
git status --short
git diff --stat 12ec629..HEAD
git diff --check 12ec629..HEAD
git log --oneline --decorate -5
```

Expected: only the implementation, tests, README, AGENTS module-map updates,
and this plan are changed; no `uv.lock` is present in the isolated worktree.

- [ ] **Step 7: Commit documentation and plan**

```bash
git add -- README.md AGENTS.md
git commit -m "docs: explain project voice prefixes"
```

- [ ] **Step 8: Re-run the full gate after the final commit**

Run the commands from Step 5 again. Expected: both exit 0 on the committed
tree. Record the exact test count and duration in the final handoff.
