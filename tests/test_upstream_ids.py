"""Tests for tools/upstream_ids.py and for the rule it serves: every id in the catalog is English."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build  # noqa: E402
import import_tcg  # noqa: E402
import upstream_ids  # noqa: E402
import yamlio  # noqa: E402

ROOT = build.ROOT


def upstream_entry() -> dict:
    """An entry as the TRIZ Effects Database publishes it (effects.json)."""
    return {
        "id": "test-effect", "kind": "effect", "home": "move|liquid", "functions": ["move|liquid"],
        "parameters": [], "uses": [], "domain": {"id": "Physik", "de": "Physik", "en": "Physics"},
        "maturity": "lehrbuch", "sources": ["https://en.wikipedia.org/wiki/Test_effect"],
        "authors": ["Ada Example"],
        "text": {"de": {"name": "Testeffekt", "description": "Text", "kind": "original"},
                 "en": {"name": "Test effect", "description": "Text", "kind": "geprueft"}},
    }


def test_an_imported_entry_gets_english_ids() -> None:
    entry = import_tcg.to_entry(upstream_entry(), "2026-11-25")
    assert entry["domain"] == {"id": "physics", "de": "Physik", "en": "Physics"}
    assert entry["maturity"] == "textbook"
    assert entry["review"] == {"status": "reviewed", "by": ["TRIZ Consulting Group"], "date": "2026-11-25"}
    assert [t["kind"] for t in entry["text"].values()] == ["original", "reviewed"]
    schema = json.loads((ROOT / "schema" / "effect.schema.json").read_text(encoding="utf-8"))
    assert list(build.Draft202012Validator(schema).iter_errors(entry)) == []


def test_translating_twice_changes_nothing() -> None:
    once = upstream_ids.entry_from_upstream(upstream_entry())
    assert upstream_ids.entry_from_upstream(once) == once


def test_an_unknown_upstream_id_stops_the_import() -> None:
    raw = upstream_entry()
    raw["domain"] = {"id": "Optik", "de": "Optik", "en": "Optics"}
    with pytest.raises(SystemExit, match="test-effect: unknown upstream domain id 'Optik'"):
        import_tcg.to_entry(raw, "2026-11-25")


def test_the_tables_cover_what_the_schema_allows() -> None:
    schema = json.loads((ROOT / "schema" / "effect.schema.json").read_text(encoding="utf-8"))
    props = schema["properties"]
    assert set(upstream_ids.MATURITY.values()) == set(props["maturity"]["enum"])
    assert set(upstream_ids.REVIEW_STATUS.values()) == set(props["review"]["properties"]["status"]["enum"])
    assert set(upstream_ids.TEXT_KIND.values()) == set(schema["$defs"]["text"]["properties"]["kind"]["enum"])


def test_the_vocabulary_uses_the_english_kinds() -> None:
    vocab = yamlio.load(ROOT / "vocabulary" / "vocabulary.yaml")
    assert [k["id"] for k in vocab["kinds"]] == list(upstream_ids.ACTION_KIND.values())


def test_no_entry_of_the_catalog_carries_an_upstream_id() -> None:
    """Guards the files in effects/: an id of the TRIZ Effects Database must not come back."""
    german = {
        "domain.id": set(upstream_ids.DOMAIN_ID) - {""},
        "maturity": set(upstream_ids.MATURITY) - set(upstream_ids.MATURITY.values()),
        "review.status": set(upstream_ids.REVIEW_STATUS),
        "text.kind": set(upstream_ids.TEXT_KIND) - set(upstream_ids.TEXT_KIND.values()),
    }
    found = []
    for path in sorted((ROOT / "effects").glob("*.yaml")):
        entry = yamlio.load(path)
        values = {
            "domain.id": {entry["domain"]["id"]},
            "maturity": {entry["maturity"]},
            "review.status": {entry["review"]["status"]},
            "text.kind": {t.get("kind") for t in entry["text"].values()},
        }
        found += [f"{path.name}: {field} {sorted(values[field] & german[field])}"
                  for field in german if values[field] & german[field]]
    assert found == []
