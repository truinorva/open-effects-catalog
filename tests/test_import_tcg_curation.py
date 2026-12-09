"""Tests for tools/import_tcg_curation.py: how a candidate of the curation page becomes an entry,
and what a later run does with the drafts of an earlier takeover."""

from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import import_tcg_curation as itc  # noqa: E402
import upstream_ids  # noqa: E402
import yamlio  # noqa: E402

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


# A later run: the curation page stays in use after the first takeover.

def taken_over(**overrides: Any) -> dict[str, Any]:
    """The draft a takeover wrote for candidate()."""
    entry = itc.to_entry(candidate(), [version("de"), version("en")], DOMAINS, IDS, [])
    assert entry is not None
    entry.update(overrides)
    return entry


def never() -> dict[str, Any]:
    raise AssertionError("the last takeover is only asked when the curation page and the file differ")


def test_a_draft_of_an_earlier_takeover_is_recognised() -> None:
    assert itc.is_curation_draft(taken_over())
    assert not itc.is_curation_draft(taken_over(review={"status": "reviewed", "by": ["Ada Example"], "date": "2027-01-10"}))
    assert not itc.is_curation_draft(taken_over(origin=None))
    # ... and it is not an AI draft of this repository, so the first rule does not replace it.
    assert not itc.is_ai_draft(taken_over())


def test_a_later_run_writes_what_changed_on_the_curation_page() -> None:
    then = taken_over()
    now = itc.to_entry(candidate(), [version("de", beschreibung="Neuer Text"), version("en")], DOMAINS, IDS, [])
    assert now is not None
    assert itc.decide(then, copy.deepcopy(then), never) == "same"
    assert itc.decide(now, then, lambda: copy.deepcopy(then)) == "update"
    assert itc.changed(then, now) == ["text.de.description"]


def test_a_later_run_never_overwrites_what_changed_here() -> None:
    then = taken_over()
    here = taken_over(sources=["https://example.org/corrected-here"])
    now = itc.to_entry(candidate(reife="lehrbuch"), [version("de"), version("en")], DOMAINS, IDS, [])
    assert now is not None
    # Changed here, not on the curation page: the file stays.
    assert itc.decide(copy.deepcopy(then), here, lambda: then) == "here"
    # Changed on both sides: a person decides.
    assert itc.decide(now, here, lambda: then) == "conflict"
    assert itc.changed(here, now) == ["maturity", "sources"]
    # A draft the last takeover did not write (no file in that commit) is not overwritten either.
    assert itc.decide(now, here, lambda: None) == "conflict"


def test_new_files_ai_drafts_and_reviewed_entries_are_treated_as_in_the_first_run() -> None:
    now = taken_over()
    ai_draft = {"id": "test-effect", "authors": [], "review": {"status": "unreviewed"},
                "text": {"de": {"kind": "machine"}}}
    assert itc.decide(now, None, never) == "new"
    assert itc.decide(now, ai_draft, never) == "replace"
    reviewed = taken_over(review={"status": "reviewed", "by": ["Ada Example"], "date": "2027-01-10"})
    assert itc.decide(now, reviewed, never) == "keep"
    written_here = {**ai_draft, "authors": ["Ada Example"], "text": {"de": {"kind": "original"}}}
    assert itc.decide(now, written_here, never) == "keep"


def test_a_candidate_without_text_keeps_the_machine_draft_written_here() -> None:
    here = taken_over()
    for t in here["text"].values():
        t.update(model="claude-opus-5-5", updated="2026-12-04")
    # Nothing changed on the curation page: the same entry comes out.
    kept = itc.kept_versions(candidate(), here)
    assert itc.to_entry(candidate(), kept, DOMAINS, IDS, []) == here
    # The cell moved there: the draft follows, its text stays.
    moved = itc.to_entry(candidate(zelle="heat|liquid"), kept, DOMAINS, IDS, [])
    assert moved is not None and moved["home"] == "heat|liquid" and moved["text"] == here["text"]
    assert itc.changed(here, moved) == ["home"]
    # A text a person wrote, or an entry that is no draft of a takeover, is not reused this way.
    person = taken_over(authors=["Ada Example"])
    person["text"]["de"].update(kind="original", author="Ada Example")
    assert itc.kept_versions(candidate(), person) == []
    assert itc.kept_versions(candidate(), taken_over(origin=None)) == []


def test_changed_names_whole_language_versions() -> None:
    then = taken_over()
    only_de = copy.deepcopy(then)
    del only_de["text"]["en"]
    assert itc.changed(then, only_de) == ["text.en (gone)"]
    assert itc.changed(only_de, then) == ["text.en (new)"]


# The whole run, on a small repository with one earlier takeover in its history.

def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                           "-c", "commit.gpgsign=false", "-C", str(repo), *args],
                          check=True, capture_output=True, text=True).stdout.strip()


def state(*candidates: dict[str, Any], texts: dict[str, str] | None = None) -> dict[str, Any]:
    """An answer of the curation page: every candidate with a machine text in both languages."""
    texts = texts or {}
    return {"domaenen": list(DOMAINS.values()), "kandidaten": list(candidates),
            "fassungen": [version(lang, id=k["id"], name=f"{k['id']} {lang}",
                                  beschreibung=texts.get(k["id"], f"Text {lang}"))
                          for k in candidates for lang in ("de", "en")]}


def run(repo: Path, monkeypatch, capsys, data: dict[str, Any], *args: str) -> str:
    source = repo / "kuratierung.json"
    source.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["import_tcg_curation.py", "--from", str(source), *args])
    assert itc.main() == 0
    source.unlink()
    return capsys.readouterr().out


@pytest.fixture
def taken(tmp_path, monkeypatch, capsys) -> tuple[Path, str]:
    """A repository after a first takeover of six candidates, and the commit of that takeover."""
    (tmp_path / "vocabulary").mkdir()
    shutil.copyfile(itc.ROOT / "vocabulary" / "vocabulary.yaml", tmp_path / "vocabulary" / "vocabulary.yaml")
    (tmp_path / "effects").mkdir()
    monkeypatch.setattr(itc, "ROOT", tmp_path)
    git(tmp_path, "init", "-q")
    names = ("stays", "edited-there", "edited-here", "edited-on-both-sides", "discarded-there", "released-there")
    out = run(tmp_path, monkeypatch, capsys, state(*(candidate(id=name) for name in names)))
    assert "6 new" in out
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "first takeover")
    return tmp_path, git(tmp_path, "rev-parse", "HEAD")


def test_a_later_run_end_to_end(taken, monkeypatch, capsys) -> None:
    repo, takeover = taken
    for name in ("edited-here", "edited-on-both-sides"):
        path = repo / "effects" / f"{name}.yaml"
        entry = yamlio.load(path)
        entry["sources"].append("https://example.org/added-here")
        yamlio.dump_entry(entry, path)
    before = {p.name: p.read_text(encoding="utf-8") for p in (repo / "effects").glob("*.yaml")}

    later = state(
        candidate(id="stays"), candidate(id="edited-there"), candidate(id="edited-here"),
        candidate(id="edited-on-both-sides", reife="lehrbuch"),
        candidate(id="discarded-there", status="verworfen"),
        candidate(id="released-there", status="freigegeben", geaendert="2027-01-22"),
        candidate(id="new-there", status="in Arbeit"),
        texts={"edited-there": "Besserer Text"})
    for f in later["fassungen"]:
        if f["id"] == "released-there":  # a reviewer there has read both versions
            f.update(art="geprueft", verfasser="Ada Example")

    dry = run(repo, monkeypatch, capsys, later, "--since", takeover, "--date", "2027-01-25", "--dry-run")
    assert {p.name: p.read_text(encoding="utf-8") for p in (repo / "effects").glob("*.yaml")} == before
    out = run(repo, monkeypatch, capsys, later, "--since", takeover, "--date", "2027-01-25")
    assert out.replace("Done:", "Done (dry run):") == dry

    assert "  update edited-there.yaml: text.de.description, text.en.description" in out
    assert "  update released-there.yaml: authors, review, text.de.kind, text.de.author, text.en.kind, text.en.author" in out
    assert "  here   edited-here.yaml" in out
    assert "  conflict edited-on-both-sides.yaml: changed here since" in out and "(maturity, sources) - decide by hand" in out
    assert "  discarded discarded-there.yaml" in out
    assert "  new     new-there.yaml" in out
    assert "1 unchanged" in out

    after = {p.name: p.read_text(encoding="utf-8") for p in (repo / "effects").glob("*.yaml")}
    written = {name for name in after if after[name] != before.get(name)}
    assert written == {"edited-there.yaml", "released-there.yaml", "new-there.yaml"}
    released = yamlio.load(repo / "effects" / "released-there.yaml")
    assert released["review"] == {"status": "reviewed", "by": ["TRIZ Consulting Group"], "date": "2027-01-22"}
    assert released["origin"] == "triz-consulting" and released["authors"] == ["Ada Example"]

    # Run again on what was written: nothing left to write, and the reviewed entry is left alone.
    again = run(repo, monkeypatch, capsys, later, "--since", takeover, "--date", "2027-02-01")
    assert {p.name: p.read_text(encoding="utf-8") for p in (repo / "effects").glob("*.yaml")} == after
    assert "update" not in again and "  new " not in again


def test_a_draft_that_left_the_curation_page_is_listed(taken, monkeypatch, capsys) -> None:
    repo, takeover = taken
    out = run(repo, monkeypatch, capsys, state(candidate(id="stays")), "--since", takeover, "--dry-run")
    assert "  gone   edited-there.yaml" in out and "gone   stays.yaml" not in out
    assert "5 no longer on the curation page" in out


def test_the_commit_of_the_last_takeover_must_exist(taken, monkeypatch, capsys) -> None:
    repo, _ = taken
    monkeypatch.setattr(sys, "argv", ["import_tcg_curation.py", "--from", "unused.json", "--since", "0" * 40])
    (repo / "unused.json").write_text(json.dumps(state(candidate(id="stays"))), encoding="utf-8")
    monkeypatch.chdir(repo)
    with pytest.raises(SystemExit):
        itc.main()
    assert "not a commit of this checkout" in capsys.readouterr().err
