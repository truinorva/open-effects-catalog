"""Take over the unreleased work from the curation page of the TRIZ Effects Database.

    python tools/import_tcg_curation.py --from kuratierung.json --dry-run
    python tools/import_tcg_curation.py --from kuratierung.json

`kuratierung.json` is the answer of the curation page's "laden" call
(triz-consulting.de/EffectsDatabase/curate/, needs a curator key), saved as a
file. It is not part of this repository: it also holds internal state such as
locks and review remarks.

Released entries come in through tools/import_tcg.py and are left alone here.
Everything else that is still open there (Vorschlag, in Arbeit, zur Pruefung,
zurueck) becomes a draft: `review.status: unreviewed`, `origin: triz-consulting`.
Discarded candidates (verworfen) are skipped.

The curation page writes its field names and some ids in German. The field
names are mapped below; the ids (domain, maturity, how a text came about) are
translated to the English ids of this catalog by tools/upstream_ids.py.

The mapping follows the page's own export (`datenstandGeben` in
curate/index.html), so a draft looks like an entry released there:

    zelle + weitere      -> home, functions (cells unknown to vocabulary/vocabulary.yaml are dropped)
    parameter            -> parameters (same check, plus the direction rule)
    benutztEffekte       -> uses (applications only, ids that exist after the import)
    domaene              -> domain {id, de, en} (id in English)
    reife                -> maturity (in English)
    quellen              -> sources
    fassungen            -> text.<lang> (only versions with a description; art -> kind, in English)
    verfasser            -> authors and text.<lang>.author

A machine text (art: maschinell, here kind: machine) keeps its model and names
no author; a text a person wrote or read (original, geprueft; here original,
reviewed) names that person.

An existing file is replaced only if it is an AI draft of this repository
(no origin, no authors, every text kind: machine). A reviewed entry or one
a person wrote is never touched. Candidates without any text are listed and
not written, unless --texts gives a machine draft for them:

    python tools/import_tcg_curation.py --from kuratierung.json --texts drafts.json

    drafts.json: {"<id>": {"de": {"name", "description", "example", "conditions",
                                  "limits", "sideEffects"}, "en": {...}}}

Such a text is written as kind: machine with --model and --date; the cells,
parameters, domain and sources still come from the curation page.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import upstream_ids  # noqa: E402
import yamlio  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ORIGIN = "triz-consulting"
SKIP_STATUS = {"freigegeben", "verworfen"}

# Ids on the curation page lost an "e" after a vowel ("piezolectric"). They are
# taken over under the spelling of their English name.
ID_FIXES = {
    "arodynamic-drag": "aerodynamic-drag",
    "arodynamic-orientation": "aerodynamic-orientation",
    "arogel-insulation": "aerogel-insulation",
    "photolectric-effect": "photoelectric-effect",
    "piezolectric-effect": "piezoelectric-effect",
    "piezolectric-resonator-sensing": "piezoelectric-resonator-sensing",
    "polarization-induced-optical-torqu": "polarization-induced-optical-torque",
    "thermolasticity": "thermoelasticity",
    "thermolectric-effect-peltier-effect": "thermoelectric-effect-peltier-effect",
    "thermolectric-effect-seebeck-effect": "thermoelectric-effect-seebeck-effect",
}

# Candidates that are the same effect as an AI draft here under another id,
# decided one by one: the candidate's content replaces the draft and keeps the
# draft's id, so its address stays the same.
SAME_AS: dict[str, str] = {
    "boiling-phase-transition": "boiling",
    "cardan-suspension": "gimbal",
    "chemical-vapor-deposition-cvd": "chemical-vapour-deposition",
    "co-precipitation": "coprecipitation",
    "diffusion-bonding": "diffusion-welding",
    "flow-resistance": "drag",
    "fluidization": "fluidisation",
    "hot-isostatic-pressing-hip": "hot-isostatic-pressing",
    "photoionization": "photoionisation",
    "pressure-swing-adsorption-psa": "pressure-swing-adsorption",
    "thermal-insulation-low-conductivity": "thermal-insulation",
    "ultrasound-heating": "ultrasonic-heating",
    "vacuum-packaging": "vacuum-packing",
}

# Candidates not taken over, with the reason (decided one by one).
SKIP: dict[str, str] = {
    "magnetic-alignment": "same name (Magnetische Ausrichtung) as magnetic-orientation, which is taken over; no text yet",
    "magnetic-levitation": "same effect as the reviewed entry magnetic-levitation-maglev",
    "optical-total-internal-reflection": "same effect as the AI draft total-internal-reflection; no text yet",
    "phase-change-material-pcm-thermal-storage": "same effect as phase-change-material-pcm, which is taken over; no text yet",
}

# AI drafts of this repository that a candidate makes redundant (same name,
# other id), removed with the import (decided one by one): id -> (replacement, reason).
# Entries that use a removed draft then use its replacement.
RETIRE: dict[str, tuple[str, str]] = {
    "vaporization": ("evaporation", "same name (Verdampfung) as evaporation from the curation page, which replaces it"),
}

TEXT_FIELDS = [
    ("name", "name"), ("description", "beschreibung"), ("example", "beispiel"),
    ("conditions", "bedingungen"), ("limits", "grenzen"), ("sideEffects", "folgeprobleme"),
]


def split_list(text: str | None) -> list[str]:
    out: list[str] = []
    for part in re.split(r"[,;\n]", text or ""):
        part = part.strip().lower()
        if part and part not in out:
            out.append(part)
    return out


def split_sources(text: str | None) -> list[str]:
    return [q.strip() for q in re.split(r"\n|\s+·\s+|\s*;\s*", text or "") if q.strip()]


def load_vocabulary() -> dict[str, Any]:
    vocab = yamlio.load(ROOT / "vocabulary" / "vocabulary.yaml")
    params = {p["id"]: p for g in vocab["parameterGroups"] for p in g["parameters"]}
    return {
        "actions": {a["id"] for d in vocab["domains"] for a in d["actions"]},
        "objects": {o["id"] for o in vocab["objects"]},
        "operations": {o["id"] for o in vocab["operations"]},
        "parameters": params,
    }


def cell_ok(cell: str, ids: dict[str, Any]) -> bool:
    action, sep, obj = cell.partition("|")
    return bool(sep) and action in ids["actions"] and obj in ids["objects"]


def parameter_ok(cell: str, ids: dict[str, Any]) -> bool:
    op, sep, par = cell.partition("|")
    p = ids["parameters"].get(par)
    if not sep or op not in ids["operations"] or p is None:
        return False
    # Same rule as the curation page: a directionless parameter (place, shape)
    # cannot be increased or decreased, a directed one is not merely "changed".
    if p.get("directionless"):
        return op not in ("increase", "decrease")
    return op != "change"


def is_ai_draft(entry: dict[str, Any]) -> bool:
    texts = (entry.get("text") or {}).values()
    return (entry.get("origin") is None and not entry.get("authors")
            and entry.get("review", {}).get("status") == "unreviewed"
            and all(t.get("kind") == "machine" for t in texts))


def to_entry(k: dict[str, Any], versions: list[dict[str, Any]], domains: dict[str, Any],
             ids: dict[str, Any], warn: list[str]) -> dict[str, Any] | None:
    text: dict[str, Any] = {}
    authors: list[str] = []
    for f in versions:
        if not (f.get("beschreibung") or "").strip():
            continue
        if f.get("art") != "original" and f.get("veraltet"):
            warn.append(f"{k['id']}: {f['sprache']} version is out of date with the original, left out")
            continue
        t = {field: (f.get(src) or "").strip() for field, src in TEXT_FIELDS}
        t["kind"] = upstream_ids.translate(upstream_ids.TEXT_KIND, f.get("art") or "", "text kind (art)")
        t["author"] = "" if f.get("art") == "maschinell" else (f.get("verfasser") or "")
        t["model"] = f.get("modell") or ""
        t["updated"] = f.get("geaendert") or ""
        text[f["sprache"]] = t
        if t["author"] and t["author"] not in authors:
            authors.append(t["author"])
    if not text:
        return None
    text = {lang: text[lang] for lang in sorted(text, key=lambda x: (x != "de", x))}

    functions: list[str] = []
    for cell in [k["zelle"].strip().lower()] + split_list(k.get("weitere")):
        if not cell_ok(cell, ids):
            warn.append(f"{k['id']}: cell {cell!r} is not in the vocabulary, dropped")
        elif cell not in functions:
            functions.append(cell)
    if not functions:
        warn.append(f"{k['id']}: no valid cell, skipped")
        return None
    parameters = []
    for cell in split_list(k.get("parameter")):
        if parameter_ok(cell, ids):
            parameters.append(cell)
        else:
            warn.append(f"{k['id']}: parameter cell {cell!r} is not allowed, dropped")
    dom = domains.get(k.get("domaene") or "")
    domain = ({"id": dom["id"], "de": dom.get("de") or dom["id"], "en": dom.get("en") or dom["id"]}
              if dom else {"id": k.get("domaene") or "", "de": k.get("domaene") or "", "en": k.get("domaene") or ""})
    domain["id"] = upstream_ids.translate(upstream_ids.DOMAIN_ID, domain["id"], "domain id (domaene)")
    application = k.get("art") == "Anwendung"
    return {
        "id": k["id"],
        "kind": "application" if application else "effect",
        "home": functions[0],
        "functions": sorted(functions),
        "parameters": sorted(parameters),
        "uses": split_list(k.get("benutztEffekte")) if application else [],
        "domain": domain,
        "maturity": upstream_ids.translate(upstream_ids.MATURITY, k.get("reife") or "", "maturity (reife)"),
        "sources": split_sources(k.get("quellen")),
        "authors": authors,
        "origin": ORIGIN,
        "review": {"status": "unreviewed", "by": [], "date": ""},
        "text": text,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from", dest="source", required=True, help="the saved answer of the curation page")
    parser.add_argument("--texts", nargs="*", default=[], help="machine drafts for candidates without text")
    parser.add_argument("--model", default="claude-opus-5-5", help="model that wrote the --texts drafts")
    parser.add_argument("--date", default=date.today().isoformat(), help="date of the --texts drafts")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    drafts: dict[str, Any] = {}
    for name in args.texts:
        drafts.update(json.loads(Path(name).read_text(encoding="utf-8")))

    data = json.loads(Path(args.source).read_text(encoding="utf-8"))
    ids = load_vocabulary()
    domains = {d["id"]: d for d in data.get("domaenen", [])}
    versions: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in data["fassungen"]:
        versions[f["id"]].append(f)

    out_dir = ROOT / "effects"
    existing = {p.stem: yamlio.load(p) for p in out_dir.glob("*.yaml")}
    warn: list[str] = []
    entries: dict[str, dict[str, Any]] = {}
    no_text: list[dict[str, Any]] = []
    counts: dict[str, int] = defaultdict(int)
    for k in data["kandidaten"]:
        if k["status"] in SKIP_STATUS:
            continue
        if k["id"] in SKIP:
            counts["skipped by decision"] += 1
            print(f"  skip   {k['id']}: {SKIP[k['id']]}")
            continue
        target = SAME_AS.get(k["id"]) or ID_FIXES.get(k["id"], k["id"])
        entry = to_entry(k, versions[k["id"]], domains, ids, warn)
        if entry is None and target in drafts:
            written = [{
                "id": k["id"], "sprache": lang, "art": "maschinell", "verfasser": "",
                "modell": args.model, "geaendert": args.date,
                **{src: drafts[target][lang].get(field, "") for field, src in TEXT_FIELDS},
            } for lang in ("de", "en") if lang in drafts[target]]
            entry = to_entry(k, written, domains, ids, warn)
            counts["drafted here"] += entry is not None
        if entry is None:
            no_text.append({"id": target, "status": k["status"], "cell": k["zelle"], "de": k["nameDe"], "en": k["nameEn"]})
            continue
        entry["id"] = target
        entries[target] = entry

    # A use must point to an entry that exists after the import.
    known = (set(existing) - set(RETIRE)) | set(entries)
    for entry in entries.values():
        fixed = [ID_FIXES.get(u, SAME_AS.get(u, u)) for u in entry["uses"]]
        fixed = [RETIRE[u][0] if u in RETIRE else u for u in fixed]
        entry["uses"] = sorted(u for u in fixed if u in known)

    for target, entry in sorted(entries.items()):
        path = out_dir / f"{target}.yaml"
        current = existing.get(target)
        if current is not None and not is_ai_draft(current):
            counts["kept (not an AI draft)"] += 1
            print(f"  keep   {path.name}: exists and is not an AI draft of this repository")
            continue
        counts["replaced AI draft" if current is not None else "new"] += 1
        print(f"  {'replace' if current is not None else 'new    '} {path.name}")
        if not args.dry_run:
            yamlio.dump_entry(entry, path)

    for target, (replacement, reason) in sorted(RETIRE.items()):
        current = existing.get(target)
        if current is None or not is_ai_draft(current):
            print(f"  keep   {target}.yaml: not an AI draft of this repository, not removed")
            continue
        counts["removed AI draft"] += 1
        print(f"  remove {target}.yaml: {reason}")
        if not args.dry_run:
            (out_dir / f"{target}.yaml").unlink()
        for other_id, other in sorted(existing.items()):
            if other_id in entries or target not in other.get("uses", []):
                continue
            other["uses"] = sorted({replacement if u == target else u for u in other["uses"]})
            print(f"  update {other_id}.yaml: uses {replacement} instead of {target}")
            if not args.dry_run:
                yamlio.dump_entry(other, out_dir / f"{other_id}.yaml")

    for line in warn:
        print(f"  warn   {line}")
    for item in no_text:
        print(f"  notext {item['id']} ({item['status']}, {item['cell']}): {item['de']} / {item['en']}")
    print("Done{}: {}; {} without text.".format(
        " (dry run)" if args.dry_run else "",
        ", ".join(f"{n} {what}" for what, n in sorted(counts.items())), len(no_text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
