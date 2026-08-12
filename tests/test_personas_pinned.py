"""Pin every bundled persona and its curated voice mappings.

The original four brand personas and the private ElevenLabs roster ship
together. A deleted file, renamed persona, malformed prompt, or voice ID typo
must fail the build rather than silently changing narration.

Update intentionally: when a voice changes or a persona is added, update the
EXPECTED dict in the same commit.
"""

from __future__ import annotations

from pathlib import Path

import pytest

PERSONAS_DIR = Path(__file__).resolve().parent.parent / "heard" / "personas"
ORIGINAL_PERSONAS = frozenset({"aria", "atlas", "friday", "jarvis"})

# The pinned contract. Keys are persona names; values are the
# ElevenLabs voice_id (or alias) and Kokoro fallback voice_id.
EXPECTED = {
    "aria": {
        "voice": "rachel",
        "kokoro_voice": "af_nova",
    },
    "atlas": {
        "voice": "sBObXMSU6qeIkKldMgv0",
        "kokoro_voice": "bm_lewis",
    },
    "friday": {
        "voice": "g6xIsTj2HwM6VR4iXFCw",
        "kokoro_voice": "af_bella",
    },
    "jarvis": {
        "voice": "Fahco4VZzobUeiPqni1S",
        "kokoro_voice": "bm_george",
    },
    "adam": {"voice": "pNInz6obpgDQGcFmaJgB", "kokoro_voice": "am_adam"},
    "alice": {"voice": "Xb7hH8MSUJpSbSDYk0k2", "kokoro_voice": "bf_alice"},
    "bill": {"voice": "pqHfZKP75CvOlQylNhV4", "kokoro_voice": "bm_lewis"},
    "brian": {"voice": "nPczCjzI2devNBz1zQrb", "kokoro_voice": "am_onyx"},
    "charlotte": {
        "voice": "XB0fDUnXU5powFXDhCwa",
        "kokoro_voice": "bf_isabella",
    },
    "daniel": {"voice": "onwK4e9ZLuTAKqWW03F9", "kokoro_voice": "bm_daniel"},
    "eric": {"voice": "cjVigY5qzO86Huf0OWal", "kokoro_voice": "am_eric"},
    "matilda": {"voice": "XrExE9yKIg1WjnnlVkGX", "kokoro_voice": "af_kore"},
    "sarah": {"voice": "EXAVITQu4vr4xnSDxMaL", "kokoro_voice": "af_sarah"},
    "callum": {"voice": "N2lVS1w4EtoT3dr4eOWO", "kokoro_voice": "am_puck"},
    "charlie": {"voice": "IKne3meq5aSn9XLyUdCD", "kokoro_voice": "am_fenrir"},
    "harry": {"voice": "SOYHLrjzK2X1ezoPC6cr", "kokoro_voice": "am_fenrir"},
    "jessica": {"voice": "cgSgspJ2msm6clMCkdW9", "kokoro_voice": "af_jessica"},
    "laura": {"voice": "FGY2WhTYpPnrIDTdsKH5", "kokoro_voice": "af_aoede"},
    "liam": {"voice": "TX3LPaxmHKxFdv7VOQHJ", "kokoro_voice": "am_liam"},
    "michael": {"voice": "LjNqOSdRGIUUmAcEINh7", "kokoro_voice": "bm_george"},
    "radio": {"voice": "lSwNJYjOkM4Mguggy3YY", "kokoro_voice": "bm_fable"},
    "spuds": {"voice": "NOpBlnGInO9m6vDvFkFC", "kokoro_voice": "bm_lewis"},
    "bella": {"voice": "hpp4J3VqNfWAUOO0d1Us", "kokoro_voice": "af_bella"},
    "chris": {"voice": "iP95p4xoKVk53GoZ742B", "kokoro_voice": "am_echo"},
    "george": {"voice": "JBFqnCBsd6RMkjVDRZzb", "kokoro_voice": "bm_george"},
    "lily": {"voice": "pFZP5JQG7iQjIQuC4Bku", "kokoro_voice": "bf_lily"},
    "martin": {"voice": "9pRpxWU0T7UFt2oEMH6n", "kokoro_voice": "bm_lewis"},
    "mia": {"voice": "uNsWM1StCcpydKYOjKyu", "kokoro_voice": "bf_emma"},
    "river": {"voice": "SAz9YHcvj6GT2YYXdXww", "kokoro_voice": "af_river"},
    "roger": {"voice": "CwhRBWXzGAHq8TQ4Fs17", "kokoro_voice": "am_michael"},
    "will": {"voice": "bIHbv24MWmeRgasZH58o", "kokoro_voice": "am_echo"},
}

ACCESSIBLE_VOICE_IDS = frozenset(
    {
        "21m00Tcm4TlvDq8ikWAM",
        "9pRpxWU0T7UFt2oEMH6n",
        "CwhRBWXzGAHq8TQ4Fs17",
        "EXAVITQu4vr4xnSDxMaL",
        "Fahco4VZzobUeiPqni1S",
        "FGY2WhTYpPnrIDTdsKH5",
        "IKne3meq5aSn9XLyUdCD",
        "JBFqnCBsd6RMkjVDRZzb",
        "LjNqOSdRGIUUmAcEINh7",
        "N2lVS1w4EtoT3dr4eOWO",
        "NOpBlnGInO9m6vDvFkFC",
        "SAz9YHcvj6GT2YYXdXww",
        "SOYHLrjzK2X1ezoPC6cr",
        "TX3LPaxmHKxFdv7VOQHJ",
        "XB0fDUnXU5powFXDhCwa",
        "Xb7hH8MSUJpSbSDYk0k2",
        "XrExE9yKIg1WjnnlVkGX",
        "bIHbv24MWmeRgasZH58o",
        "cgSgspJ2msm6clMCkdW9",
        "cjVigY5qzO86Huf0OWal",
        "hpp4J3VqNfWAUOO0d1Us",
        "iP95p4xoKVk53GoZ742B",
        "lSwNJYjOkM4Mguggy3YY",
        "nPczCjzI2devNBz1zQrb",
        "onwK4e9ZLuTAKqWW03F9",
        "pFZP5JQG7iQjIQuC4Bku",
        "pNInz6obpgDQGcFmaJgB",
        "pqHfZKP75CvOlQylNhV4",
        "uNsWM1StCcpydKYOjKyu",
    }
)


def _parse_frontmatter(text: str) -> dict[str, str]:
    """Tiny YAML-frontmatter reader. Persona MDs always start with
    ``---\\n…---\\n``; we only care about scalar key:value pairs."""
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    block = text[3:end].strip()
    out: dict[str, str] = {}
    for line in block.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, _, v = line.partition(":")
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def _persona_body(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path.name} must start with frontmatter"
    _frontmatter, separator, body = text[4:].partition("\n---\n")
    assert separator, f"{path.name} must close its frontmatter"
    return body.strip()


@pytest.mark.parametrize("name", sorted(EXPECTED.keys()))
def test_persona_file_exists(name: str) -> None:
    path = PERSONAS_DIR / f"{name}.md"
    assert path.exists(), (
        f"Persona file is missing: {path}. "
        "These personas ship with every release; a deleted file would "
        "break a brand promise. Restore it or update the EXPECTED "
        "dict in this test if the deletion is intentional."
    )


@pytest.mark.parametrize("name", sorted(EXPECTED.keys()))
def test_persona_voice_mapping_pinned(name: str) -> None:
    path = PERSONAS_DIR / f"{name}.md"
    fm = _parse_frontmatter(path.read_text(encoding="utf-8"))
    expected = EXPECTED[name]
    for field, want in expected.items():
        got = fm.get(field, "")
        assert got == want, (
            f"Persona '{name}': frontmatter '{field}' is {got!r}, "
            f"expected {want!r}. The voice IDs were hand-picked; if "
            "this change is intentional, update EXPECTED in this test."
        )


def test_accessible_voice_catalog_is_fully_covered() -> None:
    from heard.tts.elevenlabs import _VOICE_ALIASES

    mapped_ids = {
        _VOICE_ALIASES.get(fields["voice"], fields["voice"])
        for fields in EXPECTED.values()
    }
    preserved_out_of_catalog = {
        EXPECTED["atlas"]["voice"],
        EXPECTED["friday"]["voice"],
    }

    assert len(ACCESSIBLE_VOICE_IDS) == 29
    assert len(EXPECTED) == 31
    assert len(mapped_ids) == 31
    assert ACCESSIBLE_VOICE_IDS <= mapped_ids
    assert mapped_ids - ACCESSIBLE_VOICE_IDS == preserved_out_of_catalog


def test_persona_loader_returns_complete_roster() -> None:
    """Beyond the file shape, the daemon loader must discover and load every
    pinned persona so a valid file cannot disappear from selection surfaces."""
    from heard.persona import list_bundled, load

    names = set(list_bundled())
    missing = set(EXPECTED) - names
    assert not missing, (
        f"Persona loader missing {sorted(missing)}. Files exist on "
        "disk but list_bundled() doesn't return them — likely a "
        "bug in the loader."
    )

    # And each one should actually load (parse + dataclass init).
    for name in EXPECTED:
        p = load(name)
        assert p.name == name, f"Persona {name!r} loaded with wrong name {p.name!r}"


def test_new_personas_follow_markdown_contract() -> None:
    from heard.persona import load_meta

    for name in sorted(set(EXPECTED) - ORIGINAL_PERSONAS):
        path = PERSONAS_DIR / f"{name}.md"
        meta = load_meta(name)
        assert meta["name"] == name
        assert meta["verbosity"] == "normal"
        assert meta["narrate_tools"] is True
        assert meta["address"] == ""
        assert 0.90 <= float(meta["speed"]) <= 1.08

        body = _persona_body(path)
        assert body
        for heading in ("## Tone", "## Address", "## Stylistic anchors"):
            assert heading in body, f"{path.name} missing {heading}"
