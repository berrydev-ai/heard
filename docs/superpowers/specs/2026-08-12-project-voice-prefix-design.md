# Project Voice Prefix Design

**Date:** 2026-08-12
**Status:** Approved
**Scope:** Opt-in spoken prefix configured per project

## Objective

Let a project prepend an exact, user-authored phrase to every project-scoped
Heard utterance by setting `voice_prefix` in the nearest `.heard.yaml` file.
For example:

```yaml
voice_prefix: "In Metis Mastra"
```

produces narration such as:

> In Metis Mastra, running the tests.

Heard owns the separator: it trims surrounding whitespace and trailing comma
characters from the configured phrase, then inserts `, ` before the existing
narration.
The narration text after that separator remains unchanged.

## Configuration contract

Add `voice_prefix: ""` to `config.DEFAULTS`. The empty string disables the
feature and preserves current behavior.

Configuration continues to use the existing precedence order:

1. Heard defaults.
2. Global user configuration.
3. The nearest `.heard.yaml`, walking upward from the event's working
   directory.

The intended project-local form is a top-level `.heard.yaml` key:

```yaml
voice_prefix: "In Metis Mastra"
```

Nested `.heard.yaml` files may override the phrase for a more specific area.
The prefix is treated as an exact spoken phrase; Heard does not derive,
title-case, or otherwise rewrite a project name.

A value is usable only when it is a string containing non-whitespace
characters after normalization. Empty, null, boolean, list, mapping, and other
non-string values are ignored so malformed project configuration cannot break
speech.

## Speech-path behavior

Apply the prefix at the speech-drain layer, immediately before `_speak`. This is
the only point shared by fast-path templates, harness narration, the no-LLM
floor, focus alerts, recaps, Q&A answers, and project-channel summaries, and it
reflects actual playback order after priority reordering.

The helper accepts the queued text, resolved config snapshot, and history
metadata. It adds the normalized prefix only when both conditions hold:

- `voice_prefix` is a usable string; and
- the utterance carries project context through its history metadata.

Project context is represented by a non-empty `cwd` in history metadata. The
event path already supplies it. Project-scoped command paths and batched
project summaries must also include their cwd when queued. This explicit gate
keeps greetings, resume prompts, referral/account announcements, previews, and
legacy plain-speak requests unprefixed even if a global prefix is present.

The output transform is:

```text
normalized_prefix = configured_prefix.strip().rstrip(",").rstrip()
spoken_text = normalized_prefix + ", " + original_text
```

Prefixing happens exactly once, after queueing and deferral, so replaying a
mic-deferred queue item cannot accumulate a second prefix.

## Existing project-switch tag

Heard currently adds `Now on <project>.` only when narration switches between
two or more active projects. A configured `voice_prefix` replaces that tag for
the utterance: the drain layer applies the custom prefix and skips
`_with_project_tag`. This prevents output such as:

> Now on metis-mastra. In Metis Mastra, running the tests.

When no custom prefix is configured, the existing project-switch behavior and
`announce_project_switch` setting remain unchanged.

## Project summaries and commands

Normal hook events already call `config.load(cwd=...)` and attach cwd to history
metadata. The remaining project-scoped callers must follow the same contract:

- `ask` and `recap` add their request cwd to history metadata.
- Periodic and resume-time project flushes resolve the speaker session's cwd,
  load that project's config snapshot, and attach the cwd when queueing.

This preserves the nearest-`.heard.yaml` rule for narration that is generated
after the original event. Projectless callers continue using daemon-global
configuration and metadata without cwd.

Project summary content is otherwise unchanged. The custom phrase is an output
prefix, not an instruction to the narration model, so provider availability and
model wording cannot affect whether it appears.

## Spoken history and observability

History continues to record the final text that reached `_speak`; therefore its
`spoken` field includes the custom prefix. Neutral source text remains
unchanged.

Emit a structured log event when a custom prefix is applied, with the existing
safe metadata style and no narration body. Do not send the prefix to product
analytics: it is user-authored, project-local text.

## Validation

Follow red-green-refactor. Tests must prove:

1. A project event with `voice_prefix: "In Metis Mastra"` becomes
   `In Metis Mastra, <original>`.
2. Every consecutive project utterance receives the prefix, including repeated
   utterances from the same project.
3. Whitespace and trailing commas are normalized without changing the
   original narration.
4. Empty and non-string values leave narration unchanged.
5. An unconfigured project retains the existing multi-agent project-switch
   behavior.
6. A configured prefix suppresses the automatic `Now on ...` tag.
7. Projectless greetings, resume prompts, announcements, and plain-speak
   requests remain unprefixed.
8. `ask`, `recap`, periodic project flushes, and resume-time project flushes
   retain the project cwd/config needed to apply the prefix.
9. Spoken history stores the final prefixed text.
10. Config layering selects the nearest `.heard.yaml` value for nested working
    directories.

Run the repository gate after the focused tests:

```bash
ruff check heard/ tests/
pytest -q
```

## Documentation

Add the option and a minimal example to the user-facing `.heard.yaml`
configuration guidance. Update the `AGENTS.md` daemon/config module-map rows if
their responsibilities change during implementation.

## Out of scope

- Automatically deriving a name from a project path or Git remote.
- Rewriting or translating the configured phrase.
- Adding a Settings-window control for the option.
- Prefixing speech that has no project context.
- Changing TTS provider selection, voices, personas, or narration content.
