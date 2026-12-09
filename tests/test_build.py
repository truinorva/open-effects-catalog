"""Tests for the rules tools/build.py enforces.

build.py is the last gate for every pull request, including those the portal's
bot opens, so each rule it applies is pinned down here.

    python -m pip install -r requirements-dev.txt
    python -m pytest
"""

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
import build  # noqa: E402
import yamlio  # noqa: E402

ROOT = build.ROOT
AUTHOR = "Ada Example"


def make_entry(**overrides: Any) -> dict[str, Any]:
    """A minimal valid entry; overrides replace top-level fields."""
    entry: dict[str, Any] = {
        "id": "test-effect",
        "kind": "effect",
        "home": "move|liquid",
        "functions": ["move|liquid"],
        "parameters": ["change|position"],
        "uses": [],
        "domain": {"id": "physics", "de": "Physik", "en": "Physics"},
        "maturity": "",
        "sources": ["https://en.wikipedia.org/wiki/Test_effect"],
        "authors": [AUTHOR],
        "review": {"status": "unreviewed", "by": [], "date": ""},
        "text": {
            "en": {
                "name": "Test effect",
                "description": "Something moves a liquid.",
                "kind": "original",
                "author": AUTHOR,
                "model": "",
                "updated": "2026-11-30",
            }
        },
    }
    entry.update(copy.deepcopy(overrides))
    return entry


def machine_text(name: str = "Test effect") -> dict[str, Any]:
    return {"en": {"name": name, "description": "Something moves a liquid.",
                   "kind": "machine", "author": "", "model": "claude-opus-5-5", "updated": "2026-11-30"}}


REVIEWED = {"status": "reviewed", "by": ["Bea Reviewer"], "date": "2026-11-30"}


@pytest.fixture(scope="module")
def ids() -> dict[str, set[str]]:
    rep = build.Report()
    _, ids = build.load_vocabulary(rep)
    assert rep.errors == []
    return ids


@pytest.fixture(scope="module")
def origins() -> dict[str, Any]:
    return yamlio.load(ROOT / "dataset.yaml")["origins"]


def check(entry: dict[str, Any], ids, origins, file_id: str | None = None) -> build.Report:
    rep = build.Report()
    build.check_entry(entry, Path(f"{file_id or entry['id']}.yaml"), ids, origins, rep)
    return rep


def has(messages: list[str], fragment: str) -> bool:
    return any(fragment in m for m in messages)


# --- single entry ---------------------------------------------------------


def test_minimal_entry_passes(ids, origins):
    rep = check(make_entry(), ids, origins)
    assert rep.errors == [] and rep.warnings == []


def test_id_must_equal_the_file_name(ids, origins):
    rep = check(make_entry(), ids, origins, file_id="another-name")
    assert has(rep.errors, "must equal the file name")


@pytest.mark.parametrize(("field", "cell", "message"), [
    ("functions", "no-such-action|liquid", "unknown action"),
    ("functions", "move|no-such-object", "unknown object"),
    ("parameters", "no-such-operation|position", "unknown operation"),
    ("parameters", "change|no-such-parameter", "unknown parameter"),
])
def test_cells_must_exist_in_the_vocabulary(ids, origins, field, cell, message):
    entry = make_entry(**{field: [cell]})
    if field == "functions":
        entry["home"] = cell
    rep = check(entry, ids, origins)
    assert has(rep.errors, message)


def test_home_must_be_one_of_the_function_cells(ids, origins):
    rep = check(make_entry(home="hold|liquid"), ids, origins)
    assert has(rep.errors, "must be one of the function cells")


def test_entry_without_any_cell_only_warns(ids, origins):
    rep = check(make_entry(home="", functions=[], parameters=[]), ids, origins)
    assert rep.errors == []
    assert has(rep.warnings, "cannot be found in the grid")


def test_application_without_uses_only_warns(ids, origins):
    rep = check(make_entry(kind="application"), ids, origins)
    assert rep.errors == []
    assert has(rep.warnings, "application without 'uses'")


def test_origin_must_be_defined_in_dataset_yaml(ids, origins):
    assert check(make_entry(origin="triz-consulting"), ids, origins).errors == []
    rep = check(make_entry(origin="somewhere-else"), ids, origins)
    assert has(rep.errors, "is not defined in dataset.yaml")


def test_a_todo_left_in_any_text_field_fails(ids, origins):
    entry = make_entry()
    entry["text"]["en"]["limits"] = "TODO describe the limits"
    rep = check(entry, ids, origins)
    assert has(rep.errors, "text.en.limits still contains TODO")


def test_unfilled_template_fails(ids, origins):
    template = yamlio.load(ROOT / "templates" / "new-effect.yaml")
    rep = check(template, ids, origins, file_id=template["id"])
    assert has(rep.errors, "still contains TODO")


def test_original_text_needs_an_author(ids, origins):
    rep = check(make_entry(authors=[]), ids, origins)
    assert has(rep.errors, "no authors")


def test_machine_draft_needs_no_author(ids, origins):
    rep = check(make_entry(authors=[], text=machine_text()), ids, origins)
    assert rep.errors == [] and rep.warnings == []


def test_machine_text_without_model_is_not_a_draft(ids, origins):
    text = machine_text()
    text["en"]["model"] = ""
    rep = check(make_entry(authors=[], text=text), ids, origins)
    assert has(rep.errors, "no authors")
    assert has(rep.warnings, "machine text without 'model'")


def test_review_needs_reviewer_and_date(ids, origins):
    rep = check(make_entry(review={"status": "reviewed", "by": [], "date": ""}), ids, origins)
    assert has(rep.errors, "needs review.by and review.date")
    assert check(make_entry(review=REVIEWED), ids, origins).errors == []


def test_reviewed_entry_may_not_keep_unread_machine_text(ids, origins):
    rep = check(make_entry(authors=[AUTHOR], review=REVIEWED, text=machine_text()), ids, origins)
    assert has(rep.errors, "still kind: machine")


# --- scientific fields ----------------------------------------------------


def domains(*entries: dict[str, Any]) -> build.Report:
    rep = build.Report()
    files = {e["id"].lower(): f"{e['id']}.yaml" for e in entries}
    build.check_domains(list(entries), files, rep)
    return rep


def in_domain(entry_id: str, domain_id: str, de: str, en: str) -> dict[str, Any]:
    return make_entry(id=entry_id, domain={"id": domain_id, "de": de, "en": en})


def test_a_domain_has_the_same_names_in_every_entry():
    assert domains(in_domain("a", "physics", "Physik", "Physics"),
                   in_domain("b", "physics", "Physik", "Physics"),
                   in_domain("c", "chemistry", "Chemie", "Chemistry"),
                   in_domain("d", "", "", "")).errors == []
    rep = domains(in_domain("a", "physics", "Physik", "Physics"), in_domain("b", "physics", "Physik", "Physical science"))
    assert has(rep.errors, "effects/b.yaml: domain 'physics' is called")


def test_a_domain_has_one_id():
    # The German id the TRIZ Effects Database uses would be a second id for the same field
    rep = domains(in_domain("a", "physics", "Physik", "Physics"), in_domain("b", "physik", "Physik", "Physics"))
    assert has(rep.errors, "domain 'physik' has the same de name as domain 'physics'")


def test_a_domain_needs_its_id_and_both_names():
    assert has(domains(in_domain("a", "", "Physik", "Physics")).errors, "domain has a name but no id")
    assert has(domains(in_domain("a", "physics", "Physik", "")).errors, "needs its name in de and en")


# --- duplicates -----------------------------------------------------------


def duplicates(*entries: dict[str, Any]) -> build.Report:
    rep = build.Report()
    files = {e["id"].lower(): f"{e['id']}.yaml" for e in entries}
    build.check_duplicates(list(entries), files, rep)
    return rep


def named(entry_id: str, name: str, lang: str = "en", **overrides: Any) -> dict[str, Any]:
    entry = make_entry(id=entry_id, **overrides)
    text = entry["text"].pop("en")
    entry["text"][lang] = {**text, "name": name}
    return entry


def test_distinct_names_pass():
    rep = duplicates(named("peltier-effect", "Peltier effect"), named("seebeck-effect", "Seebeck effect"))
    assert rep.errors == []


@pytest.mark.parametrize(("first", "second"), [
    ("Peltier effect", "peltier  EFFECT!"),      # case, spaces, punctuation
    ("Ölfilm", "Olfilm"),                         # accents are dropped
    ("Peltier-Effekt", "Peltier Effekt"),         # hyphen equals space
])
def test_names_are_compared_normalised(first, second):
    rep = duplicates(named("entry-a", first), named("entry-b", second, lang="de"))
    assert has(rep.errors, "duplicate of 'entry-a'")


def test_an_id_clashes_with_another_entrys_name():
    rep = duplicates(named("thermal-expansion", "Expansion by heat"), named("other-entry", "Thermal expansion"))
    assert has(rep.errors, "duplicate of 'thermal-expansion'")


def test_shared_wikipedia_source_only_warns():
    src = ["https://en.wikipedia.org/wiki/Thermal_expansion"]
    rep = duplicates(named("entry-a", "First", sources=src), named("entry-b", "Second", sources=src))
    assert rep.errors == []
    assert has(rep.warnings, "shares the source")


def test_other_sections_of_one_article_are_different_sources():
    rep = duplicates(
        named("entry-a", "First", sources=["https://de.wikipedia.org/wiki/Levitation_(Technik)#Akustische_Levitation"]),
        named("entry-b", "Second", sources=["https://de.wikipedia.org/wiki/Levitation_(Technik)#Magnetische_Levitation"]),
    )
    assert rep.warnings == []


def test_shared_source_outside_wikipedia_is_fine():
    src = ["https://example.org/handbook"]
    rep = duplicates(named("entry-a", "First", sources=src), named("entry-b", "Second", sources=src))
    assert rep.errors == [] and rep.warnings == []


# --- release --------------------------------------------------------------


def test_only_reviewed_entries_are_released():
    reviewed = make_entry(id="reviewed", review=REVIEWED)
    draft = make_entry(id="draft")
    rep = build.Report()
    assert [e["id"] for e in build.released([reviewed, draft], rep)] == ["reviewed"]
    assert rep.errors == []


def test_reviewed_entry_may_not_use_a_draft():
    app = make_entry(id="device", kind="application", uses=["draft"], review=REVIEWED)
    rep = build.Report()
    build.released([app, make_entry(id="draft")], rep)
    assert has(rep.errors, "which is not reviewed yet")


def dataset(**origin_licences: str) -> dict[str, Any]:
    return {
        "title": "Test", "description": "Test", "license": "MIT", "licenseUrl": "u",
        "copyright": "Someone", "notice": "n", "source": "s",
        "origins": {key: {"title": key, "attribution": "A", "license": lic} for key, lic in origin_licences.items()},
    }


def test_release_licence_lists_every_origin_licence():
    entries = [make_entry(id="a", origin="mit-source"), make_entry(id="b", origin="cc-source")]
    meta = build.build_meta(dataset(**{"mit-source": "MIT", "cc-source": "CC-BY-4.0"}), entries, {}, "1", 0)
    assert meta["license"] == "MIT AND CC-BY-4.0"
    assert meta["attribution"].startswith("Someone; contains ")


def test_unused_origin_does_not_change_the_licence():
    meta = build.build_meta(dataset(**{"cc-source": "CC-BY-4.0"}), [make_entry()], {}, "1", 0)
    assert meta["license"] == "MIT"
    assert meta["origins"] == []


def test_fingerprint_follows_the_content():
    data = dataset()
    first = build.build_meta(data, [make_entry()], {}, "1", 0)["fingerprint"]
    assert build.build_meta(data, [make_entry()], {}, "2", 5)["fingerprint"] == first
    changed = make_entry()
    changed["text"]["en"]["description"] = "Something else moves a liquid."
    assert build.build_meta(data, [changed], {}, "1", 0)["fingerprint"] != first


# --- whole repository in a temporary copy ---------------------------------


@pytest.fixture
def repo(tmp_path, monkeypatch) -> Path:
    """An empty catalog with the real schema, vocabulary and dataset.yaml."""
    for rel in ("schema/effect.schema.json", "vocabulary/vocabulary.yaml", "dataset.yaml", "LICENSE"):
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, target)
    (tmp_path / "effects").mkdir()
    (tmp_path / "NOTICE.md").write_text(f"- {AUTHOR}\n- Bea Reviewer\n", encoding="utf-8")
    monkeypatch.setattr(build, "ROOT", tmp_path)
    return tmp_path


def add(repo: Path, entry: dict[str, Any]) -> None:
    yamlio.dump_entry(entry, repo / "effects" / f"{entry['id']}.yaml")


def load_all(repo: Path) -> tuple[list[dict[str, Any]], build.Report]:
    rep = build.Report()
    _, ids = build.load_vocabulary(rep)
    schema = json.loads((repo / "schema" / "effect.schema.json").read_text(encoding="utf-8"))
    origins = yamlio.load(repo / "dataset.yaml")["origins"]
    notice = (repo / "NOTICE.md").read_text(encoding="utf-8")
    return build.load_entries(schema, ids, origins, notice, rep), rep


def test_authors_and_reviewers_must_be_listed_in_notice(repo):
    add(repo, make_entry(authors=["Carl Unlisted"], review={**REVIEWED, "by": ["Dora Unlisted"]}))
    _, rep = load_all(repo)
    assert has(rep.errors, "'Carl Unlisted' is missing from the contributor list")
    assert has(rep.errors, "'Dora Unlisted' is missing from the contributor list")


def test_only_yaml_files_belong_in_effects(repo):
    (repo / "effects" / "notes.txt").write_text("x", encoding="utf-8")
    _, rep = load_all(repo)
    assert has(rep.errors, "only .yaml files belong in effects/")


def test_schema_errors_are_reported_and_the_entry_skipped(repo):
    entry = make_entry()
    del entry["text"]["en"]["description"]
    add(repo, entry)
    entries, rep = load_all(repo)
    assert entries == []
    assert has(rep.errors, "'description' is a required property")


def test_uses_must_point_to_an_existing_entry(repo):
    add(repo, make_entry(id="device", kind="application", uses=["missing-effect"]))
    _, rep = load_all(repo)
    assert has(rep.errors, "uses unknown entry 'missing-effect'")


def test_release_holds_only_reviewed_entries(repo, monkeypatch):
    add(repo, make_entry(id="reviewed-effect", review=REVIEWED,
                         text={"en": {**make_entry()["text"]["en"], "name": "Reviewed effect"}}))
    add(repo, make_entry(id="draft-effect", authors=[], text=machine_text("Draft effect")))
    monkeypatch.setattr(sys, "argv", ["build.py", "--version", "2026.11.0", "--out", "dist"])
    assert build.main() == 0
    release = json.loads((repo / "dist" / "effects.json").read_text(encoding="utf-8"))
    assert [e["id"] for e in release["effects"]] == ["reviewed-effect"]
    assert release["meta"]["unreviewedNotReleased"] == 1
    assert release["meta"]["version"] == "2026.11.0"
    assert (repo / "dist" / "NOTICE.md").exists() and (repo / "dist" / "LICENSE").exists()


def test_errors_stop_the_release(repo, monkeypatch):
    add(repo, make_entry(authors=["Carl Unlisted"]))
    monkeypatch.setattr(sys, "argv", ["build.py", "--out", "dist"])
    assert build.main() == 1
    assert not (repo / "dist").exists()


# --- redirects.yaml ---------------------------------------------------------


ID_PATTERN = json.loads((ROOT / "schema" / "effect.schema.json").read_text(encoding="utf-8"))["$defs"]["id"]["pattern"]


def redirect_check(repo: Path, text: str | None = None) -> tuple[dict[str, str | None], build.Report]:
    if text is not None:
        (repo / build.REDIRECTS).write_text(text, encoding="utf-8")
    rep = build.Report()
    return build.check_redirects(ID_PATTERN, rep), rep


def test_an_old_id_points_to_an_entry_or_to_null(repo):
    add(repo, make_entry(id="new-name"))
    redirects, rep = redirect_check(repo, "old-name: new-name\nremoved-entry: null\n")
    assert redirects == {"old-name": "new-name", "removed-entry": None}
    assert rep.errors == []


def test_a_redirect_to_a_missing_entry_fails(repo):
    add(repo, make_entry(id="new-name"))
    _, rep = redirect_check(repo, "old-name: newer-name\n")
    assert has(rep.errors, "points to 'newer-name', which is not in effects/")


def test_an_entry_in_effects_cannot_redirect(repo):
    add(repo, make_entry(id="new-name"))
    add(repo, make_entry(id="old-name", text=machine_text("Old name"), authors=[]))
    _, rep = redirect_check(repo, "old-name: new-name\n")
    assert has(rep.errors, "effects/old-name.yaml exists")


@pytest.mark.parametrize("line", ["Old Name: null", "on: null", "old_name: null"])
def test_keys_must_be_entry_ids(repo, line):
    _, rep = redirect_check(repo, line + "\n")
    assert has(rep.errors, "is not an entry id")


def test_redirects_must_be_a_mapping(repo):
    _, rep = redirect_check(repo, "- old-name\n")
    assert has(rep.errors, "must be a mapping")


def test_without_git_the_history_is_not_checked(repo):
    redirects, rep = redirect_check(repo)
    assert redirects == {} and rep.errors == []
    assert has(rep.warnings, "not a git checkout")


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                    "-c", "commit.gpgsign=false", "-C", str(repo), *args],
                   check=True, capture_output=True)


@pytest.fixture
def history(repo) -> Path:
    """The temporary catalog as a git repository: old-name was committed, then moved to new-name."""
    git(repo, "init", "-q")
    add(repo, make_entry(id="old-name"))
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "add")
    git(repo, "mv", "effects/old-name.yaml", "effects/new-name.yaml")
    git(repo, "commit", "-q", "-m", "rename")
    return repo


def test_every_removed_entry_must_be_listed(history):
    _, rep = redirect_check(history)
    assert has(rep.errors, "effects/old-name.yaml was removed - add 'old-name: <new id>'")
    _, rep = redirect_check(history, "old-name: new-name\n")
    assert rep.errors == []


def test_a_file_deleted_but_not_yet_committed_counts_as_removed(history):
    (history / "effects" / "new-name.yaml").unlink()
    _, rep = redirect_check(history, "old-name: null\n")
    assert has(rep.errors, "effects/new-name.yaml was removed")


def test_a_shallow_clone_cannot_be_checked(history, tmp_path_factory, monkeypatch):
    clone = tmp_path_factory.mktemp("shallow") / "clone"
    subprocess.run(["git", "-c", "protocol.file.allow=always", "clone", "-q", "--depth", "1",
                    history.as_uri(), str(clone)], check=True, capture_output=True)
    monkeypatch.setattr(build, "ROOT", clone)
    _, rep = redirect_check(clone, "old-name: new-name\n")
    assert has(rep.errors, "the clone is shallow")


# --- vocabulary -----------------------------------------------------------


def vocabulary_errors(repo: Path, change) -> list[str]:
    path = repo / "vocabulary" / "vocabulary.yaml"
    vocab = yamlio.load(path)
    change(vocab)
    yamlio.dump_plain(vocab, path)
    rep = build.Report()
    build.load_vocabulary(rep)
    return rep.errors


def test_vocabulary_ids_must_be_unique(repo):
    def duplicate_action(v):
        v["domains"][1]["actions"].append(copy.deepcopy(v["domains"][0]["actions"][0]))
    assert has(vocabulary_errors(repo, duplicate_action), "duplicate actions ids ['move']")


def test_objects_and_parameters_never_share_an_id(repo):
    def clash(v):
        v["objects"].append({**v["objects"][0], "id": "position"})
    assert has(vocabulary_errors(repo, clash), "must never overlap: ['position']")


def test_every_action_has_a_known_kind(repo):
    def unknown_kind(v):
        v["domains"][0]["actions"][0]["kind"] = "zaubern"
    assert has(vocabulary_errors(repo, unknown_kind), "has unknown kind 'zaubern'")


# --- the repository itself --------------------------------------------------


def test_the_catalog_is_valid(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["build.py", "--check"])
    assert build.main() == 0
