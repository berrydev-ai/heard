# ElevenLabs Persona Roster Design

**Date:** 2026-08-12
**Status:** Approved
**Scope:** Private Heard fork for one user's ElevenLabs account

## Objective

Represent every ElevenLabs voice exposed by `.venv/bin/heard voices --all` as
a bundled Heard persona with a distinct character. Preserve the four existing
personas unchanged.

The live catalog contains 29 unique accessible ElevenLabs voice IDs. The
existing Jarvis persona already represents Archer, and Aria already represents
Rachel. Add 27 persona files for the remaining voices, producing 31 bundled
personas total. Atlas and Friday remain additional personas whose curated voice
IDs are outside this account catalog.

## Design principles

- Derive each character from the catalog's voice description while keeping it
  useful as a software-development companion.
- Use clean, single-token persona names so existing filename-based discovery,
  menu labels, and config values work without runtime changes.
- Store exact ElevenLabs voice IDs rather than aliases so the mappings cannot
  drift under an alias change.
- Give every persona a valid Kokoro fallback selected for the nearest available
  gender, accent, and tone. A fallback may be shared by multiple personas.
- Keep shared narration discipline in `heard/persona.py`. Persona bodies define
  character only and do not repeat global brevity or content rules.
- Treat the files as a snapshot of the live catalog on 2026-08-12. They do not
  regenerate automatically when account access changes.

## Existing persona coverage

The existing files remain byte-for-byte unchanged.

| Existing persona | ElevenLabs voice represented | Voice ID |
|---|---|---|
| `aria.md` | Rachel | `21m00Tcm4TlvDq8ikWAM` |
| `jarvis.md` | Archer | `Fahco4VZzobUeiPqni1S` |
| `atlas.md` | Existing curated voice outside the live catalog | `sBObXMSU6qeIkKldMgv0` |
| `friday.md` | Existing curated voice outside the live catalog | `g6xIsTj2HwM6VR4iXFCw` |

## New roster

All new files use `verbosity: normal`, `narrate_tools: true`, and `address: ""`.
Speeds reflect the character without leaving ElevenLabs' supported range.

| Persona file | ElevenLabs catalog voice | Voice ID | Kokoro fallback | Speed | Character direction |
|---|---|---|---|---:|---|
| `radio.md` | 1920s Radio Storyteller | `lSwNJYjOkM4Mguggy3YY` | `bm_fable` | 0.95 | Golden-age announcer; brisk suspense without parody |
| `adam.md` | Adam | `pNInz6obpgDQGcFmaJgB` | `am_adam` | 0.94 | Decisive technical commander; firm and unhedged |
| `alice.md` | Alice | `Xb7hH8MSUJpSbSDYk0k2` | `bf_alice` | 1.00 | Engaging educator; makes cause and effect clear |
| `bella.md` | Bella | `hpp4J3VqNfWAUOO0d1Us` | `af_bella` | 1.00 | Warm, polished program lead |
| `bill.md` | Bill | `pqHfZKP75CvOlQylNhV4` | `bm_lewis` | 0.94 | Seasoned staff engineer; wise and balanced |
| `brian.md` | Brian | `nPczCjzI2devNBz1zQrb` | `am_onyx` | 0.92 | Calm incident commander; reassuring under pressure |
| `callum.md` | Callum | `N2lVS1w4EtoT3dr4eOWO` | `am_puck` | 1.02 | Sly bug hunter; mischievous about hidden traps |
| `charlie.md` | Charlie | `IKne3meq5aSn9XLyUdCD` | `am_fenrir` | 1.05 | Energetic technical lead; confident momentum |
| `charlotte.md` | Charlotte | `XB0fDUnXU5powFXDhCwa` | `bf_isabella` | 0.98 | Elegant strategist; poised and perceptive |
| `chris.md` | Chris | `iP95p4xoKVk53GoZ742B` | `am_echo` | 1.00 | Down-to-earth builder; practical and plainspoken |
| `daniel.md` | Daniel | `onwK4e9ZLuTAKqWW03F9` | `bm_daniel` | 0.96 | Newsroom editor; steady, concise technical bulletins |
| `eric.md` | Eric | `cjVigY5qzO86Huf0OWal` | `am_eric` | 0.98 | Trusted adviser; smooth, risk-aware guidance |
| `george.md` | George | `JBFqnCBsd6RMkjVDRZzb` | `bm_george` | 0.96 | Architectural storyteller; explains causal arcs |
| `harry.md` | Harry | `SOYHLrjzK2X1ezoPC6cr` | `am_fenrir` | 1.02 | Battle captain; fierce but controlled |
| `jessica.md` | Jessica | `cgSgspJ2msm6clMCkdW9` | `af_jessica` | 1.05 | Bright co-pilot; playful and supportive |
| `laura.md` | Laura | `FGY2WhTYpPnrIDTdsKH5` | `af_aoede` | 1.04 | Quirky tinkerer; curious about odd details |
| `liam.md` | Liam | `TX3LPaxmHKxFdv7VOQHJ` | `am_liam` | 1.08 | High-energy maker; rapid forward momentum |
| `lily.md` | Lily | `pFZP5JQG7iQjIQuC4Bku` | `bf_lily` | 0.94 | Stage director; elegant and deliberate |
| `martin.md` | Martin | `9pRpxWU0T7UFt2oEMH6n` | `bm_lewis` | 0.95 | Minimalist systems engineer; precise and cool |
| `matilda.md` | Matilda | `XrExE9yKIg1WjnnlVkGX` | `af_kore` | 0.98 | Research lead; knowledgeable and evidence-first |
| `mia.md` | Mia Starset | `uNsWM1StCcpydKYOjKyu` | `bf_emma` | 0.96 | Understated strategist; thoughtful and crisp |
| `river.md` | River | `SAz9YHcvj6GT2YYXdXww` | `af_river` | 1.00 | Unflappable navigator; relaxed and informative |
| `roger.md` | Roger | `CwhRBWXzGAHq8TQ4Fs17` | `am_michael` | 0.95 | Laid-back veteran; casual and grounded |
| `sarah.md` | Sarah | `EXAVITQu4vr4xnSDxMaL` | `af_sarah` | 0.97 | Confident operations lead; reassuring without sugarcoating |
| `michael.md` | Sir Michael Caine (licensed ElevenLabs voice) | `LjNqOSdRGIUUmAcEINh7` | `bm_george` | 0.92 | Seasoned British raconteur; dry gravitas without celebrity imitation |
| `spuds.md` | Spuds Oxley | `NOpBlnGInO9m6vDvFkFC` | `bm_lewis` | 0.96 | Approachable workshop sage; friendly common sense |
| `will.md` | Will | `bIHbv24MWmeRgasZH58o` | `am_echo` | 1.02 | Relaxed optimist; finds the constructive next step |

## Persona file contract

Each new file follows this shape:

```markdown
---
name: <filename stem>
voice: <exact ElevenLabs voice ID>
kokoro_voice: <valid Kokoro voice ID>
speed: <0.90 through 1.08>
verbosity: normal
narrate_tools: true
address: ""
---

You are <persona>, <one-sentence role and posture>.

## Tone
- <three to five character-specific rules>

## Address
- No honorifics unless explicitly designed otherwise.

## Stylistic anchors
- "<three or four short, speakable examples>"
```

The body must create a recognizable voice without asking the model to imitate a
real person's speech. In particular, Michael uses general British gravitas and
dry understatement; it does not request impersonation, signature phrases, or
biographical references.

## Discovery and plan behavior

No runtime registration changes are needed. `heard.persona.list_bundled()`
discovers Markdown files automatically. The existing `_PERSONA_ORDER` keeps
Jarvis, Aria, Friday, and Atlas first; the 27 new names follow alphabetically.

The private fork keeps the current plan filter unchanged. Because only Atlas
and Friday are in `_PRO_PERSONAS`, every new persona is visible regardless of
plan. Direct loading and config behavior remain unchanged.

## Validation

Update `tests/test_personas_pinned.py` so its pinned contract contains all 31
persona files and exact ElevenLabs/Kokoro mappings. Rename assertions and
docstrings that refer to "all four" so they describe the complete roster.

Add these checks:

1. The 29 unique live-catalog ElevenLabs IDs are all represented. Jarvis counts
   for Archer and Aria counts for Rachel; the 27 new files cover the rest.
2. Every new persona body is nonempty and contains `## Tone`, `## Address`, and
   `## Stylistic anchors`.
3. Every pinned persona loads through `heard.persona.load()` with its expected
   name.

The existing `tests/test_persona_kokoro_voice.py` glob already checks every
bundled Markdown file for a present, syntactically valid Kokoro voice ID.

Verification uses the repository gate:

```bash
ruff check heard/ tests/
pytest -q
```

After offline tests pass, run `.venv/bin/heard voices --all` once more and
compare its 29 unique accessible IDs with the pinned roster. This live check is
not part of automated tests because it requires account credentials and network
access.

## Failure behavior

This change adds data files and tests only. Persona parsing retains its forgiving
behavior: malformed or missing metadata cannot crash the daemon. If ElevenLabs
later removes access to a pinned premium voice, Heard's existing TTS error and
fallback behavior remains authoritative; the roster does not mask provider
errors or mutate itself.

Every stylistic anchor must be suitable for speech. Examples must not include
paths, URLs, command-line flags, code, or other text that Heard's global rules
would suppress in live narration.

## Out of scope

- Replacing or editing Aria, Atlas, Friday, or Jarvis.
- Dynamic persona generation from the ElevenLabs API.
- New persona display-name metadata or menu code.
- Changes to plan gating, provider selection, or TTS recovery.
- Audio-generation tests or committed sample audio.
