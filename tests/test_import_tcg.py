"""Tests for tools/import_tcg.py: how a released entry of the TRIZ Effects Database is written here."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import import_tcg as it  # noqa: E402


def upstream(**overrides: Any) -> dict[str, Any]:
    raw = {"id": "test-effect", "kind": "effect", "home": "move|liquid", "functions": ["move|liquid"],
           "parameters": [], "uses": [], "domain": {"id": "Physik", "de": "Physik", "en": "Physics"},
           "maturity": "verbreitet", "sources": ["https://en.wikipedia.org/wiki/A"], "authors": ["Ada Example"],
           "text": {"de": {"name": "Testeffekt", "description": "Text", "kind": "original", "author": "Ada Example"}}}
    raw.update(overrides)
    return raw


def test_a_released_entry_counts_as_reviewed() -> None:
    entry = it.to_entry(upstream(), "2026-11-25")
    assert entry["id"] == "test-effect" and entry["origin"] == "triz-consulting"
    assert entry["review"] == {"status": "reviewed", "by": ["TRIZ Consulting Group"], "date": "2026-11-25"}


def test_ids_follow_the_takeover_from_the_curation_page() -> None:
    # An id that lost a letter there, and a candidate that continues a draft here under the draft's id.
    assert it.local_id("piezolectric-effect") == "piezoelectric-effect"
    assert it.local_id("boiling-phase-transition") == "boiling"
    assert it.local_id("test-effect") == "test-effect"
    entry = it.to_entry(upstream(id="piezolectric-effect", kind="application",
                                 uses=["photolectric-effect", "test-effect", "photoelectric-effect"]), "2027-01-25")
    assert entry["id"] == "piezoelectric-effect"
    assert entry["uses"] == ["photoelectric-effect", "test-effect"]


def test_an_entry_that_did_not_change_upstream_keeps_its_review() -> None:
    here = it.to_entry(upstream(), "2026-11-11")
    assert it.same_but_review(it.to_entry(upstream(), "2026-11-25"), here)
    assert not it.same_but_review(it.to_entry(upstream(maturity="lehrbuch"), "2026-11-25"), here)
    # A draft taken over from the curation page that is released now gets the review of the release.
    draft = {**here, "review": {"status": "unreviewed", "by": [], "date": ""}}
    assert not it.same_but_review(it.to_entry(upstream(), "2026-11-25"), draft)
