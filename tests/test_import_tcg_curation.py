"""Tests for tools/import_tcg_curation.py: how a candidate of the curation page becomes an entry."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import import_tcg_curation as itc  # noqa: E402
import pytest  # noqa: E402
import upstream_ids  # noqa: E402

IDS = itc.load_vocabulary()
DOMAINS = {"Physik": {"id": "Physik", "de": "Physik", "en": "Physics"}}


def candidate(**overrides: Any) -> dict[str, Any]:
    k = {"id": "test-effect", "zelle": "move|liquid", "weitere": "heat|liquid, move|liquid",
         "parameter": "increase|temperature, change|position", "domaene": "Physik",
         "quellen": "https://en.wikipedia.org/wiki/A\nhttps://de.wikipedia.org/wiki/B",
         "art": "Effekt", "benutztEffekte": "", "reife": "verbreitet", "status": "Vorschlag",
         "nameDe": "Testeffekt", "nameEn": "Test effect"}
    k.update(overrides)
    return k


def version(lang: str, art: str = "maschinell", **overrides: Any) -> dict[str, Any]:
    f = {"id": "test-effect", "sprache": lang, "art": art, "name": f"Name {lang}",
         "beschreibung": f"Text {lang}", "beispiel": "", "bedingungen": "", "grenzen": "",
         "folgeprobleme": "", "verfasser": "", "modell": "gemini-3.6-flash", "geaendert": "2026-09-16"}
    f.update(overrides)
    return f


def test_machine_draft_maps_like_the_curation_export() -> None:
    warn: list[str] = []
    entry = itc.to_entry(candidate(), [version("en"), version("de")], DOMAINS, IDS, warn)
    assert entry is not None
    assert entry["home"] == "move|liquid"
    assert entry["functions"] == ["heat|liquid", "move|liquid"]
    assert entry["parameters"] == ["change|position", "increase|temperature"]
    # The curation page writes these ids in German; the catalog's are English
    assert entry["domain"] == {"id": "physics", "de": "Physik", "en": "Physics"}
    assert entry["maturity"] == "widespread"
    assert entry["sources"] == ["https://en.wikipedia.org/wiki/A", "https://de.wikipedia.org/wiki/B"]
    assert entry["origin"] == "triz-consulting"
    assert entry["review"] == {"status": "unreviewed", "by": [], "date": ""}
    assert list(entry["text"]) == ["de", "en"]
    assert entry["text"]["de"]["kind"] == "machine"
    assert entry["text"]["de"]["model"] == "gemini-3.6-flash"
    # A machine text names no author, so the entry has none either.
    assert entry["authors"] == [] and entry["text"]["de"]["author"] == ""
    assert warn == []


def test_a_person_who_read_or_wrote_the_text_is_named() -> None:
    entry = itc.to_entry(candidate(), [version("de", "original", verfasser="Ada Example"),
                                       version("en", "geprueft", verfasser="Ada Example")], DOMAINS, IDS, [])
    assert entry is not None
    assert entry["authors"] == ["Ada Example"]
    assert entry["text"]["en"]["author"] == "Ada Example"
    assert entry["text"]["de"]["kind"] == "original" and entry["text"]["en"]["kind"] == "reviewed"


def test_an_id_without_an_english_id_stops_the_import() -> None:
    optics = {"Optik": {"id": "Optik", "de": "Optik", "en": "Optics"}}
    with pytest.raises(upstream_ids.UnknownUpstreamId, match="domain id"):
        itc.to_entry(candidate(domaene="Optik"), [version("en")], optics, IDS, [])
    with pytest.raises(upstream_ids.UnknownUpstreamId, match="maturity"):
        itc.to_entry(candidate(reife="ausgereift"), [version("en")], DOMAINS, IDS, [])


def test_unknown_cells_and_wrong_directions_are_dropped_with_a_warning() -> None:
    warn: list[str] = []
    k = candidate(weitere="fly|unicorn", parameter="change|temperature, increase|position, decrease|temperature")
    entry = itc.to_entry(k, [version("en")], DOMAINS, IDS, warn)
    assert entry is not None
    assert entry["functions"] == ["move|liquid"]
    # temperature has a direction (no "change"), position has none (no "increase")
    assert entry["parameters"] == ["decrease|temperature"]
    assert len(warn) == 3


def test_without_a_description_there_is_no_entry() -> None:
    assert itc.to_entry(candidate(), [version("de", beschreibung="  ")], DOMAINS, IDS, []) is None
    assert itc.to_entry(candidate(), [], DOMAINS, IDS, []) is None


def test_an_outdated_translation_is_left_out() -> None:
    warn: list[str] = []
    entry = itc.to_entry(candidate(), [version("de", "original", verfasser="Ada Example"),
                                       version("en", "geprueft", verfasser="Ada Example", veraltet=True)],
                         DOMAINS, IDS, warn)
    assert entry is not None and list(entry["text"]) == ["de"]
    assert warn


def test_only_ai_drafts_of_this_repository_may_be_replaced() -> None:
    draft = {"authors": [], "review": {"status": "unreviewed"},
             "text": {"de": {"kind": "machine"}, "en": {"kind": "machine"}}}
    assert itc.is_ai_draft(draft)
    assert not itc.is_ai_draft({**draft, "origin": "triz-consulting"})
    assert not itc.is_ai_draft({**draft, "authors": ["Ada Example"]})
    assert not itc.is_ai_draft({**draft, "review": {"status": "reviewed"}})
    assert not itc.is_ai_draft({**draft, "text": {"de": {"kind": "original"}}})
