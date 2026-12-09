"""Ids of the TRIZ Effects Database and what they are called here.

The TRIZ Effects Database (TRIZ Consulting Group) writes some of its ids in
German: the kinds of actions, the scientific fields, the maturity levels, the
review status and how a language version came about. This catalog took them
over with the first import and has used English ids since 2026-12-09, like for
everything else. Entry ids, cells and field names were English from the start
and are the same on both sides.

The import tools translate with these tables on the way in. Anyone who reads a
release of this catalog into a tool built for the TRIZ Effects Database can
turn them around (see CHANGELOG.md, "English ids").
"""

from __future__ import annotations

from typing import Any

# vocabulary.yaml: kinds, and `kind` of every action
ACTION_KIND = {
    "aendern": "change",
    "erhalten": "maintain",
    "messen": "measure",
    "bestand": "existence",
}

# entry: review.status
REVIEW_STATUS = {
    "geprueft": "reviewed",
    "ungeprueft": "unreviewed",
}

# entry: text.<lang>.kind
TEXT_KIND = {
    "original": "original",
    "geprueft": "reviewed",
    "maschinell": "machine",
}

# entry: maturity (effects, then the S-curve of applications)
MATURITY = {
    "": "",
    "lehrbuch": "textbook",
    "nische": "niche",
    "verbreitet": "widespread",
    "kindheit": "infancy",
    "wachstum": "growth",
    "reife": "maturity",
    "niedergang": "decline",
}

# entry: domain.id (the labels domain.de and domain.en stay as they are)
DOMAIN_ID = {
    "": "",
    "Physik": "physics",
    "Chemie": "chemistry",
    "Biologie": "biology",
    "Verfahrenstechnik": "process-engineering",
    "Rheologie": "rheology",
    "Materialwissenschaft": "materials-science",
    "Geometrie": "geometry",
}


class UnknownUpstreamId(ValueError):
    """Upstream uses an id this file has no English id for yet."""


def translate(table: dict[str, str], value: Any, what: str) -> str:
    """The id used here for an upstream id; an id that is already ours stays."""
    if value in table:
        return table[value]
    if value in table.values():
        return value
    raise UnknownUpstreamId(
        f"unknown upstream {what} {value!r} - give it an English id in tools/upstream_ids.py")


def entry_from_upstream(entry: dict[str, Any]) -> dict[str, Any]:
    """One entry with upstream ids replaced by ours. Changes nothing else; the input stays as it is."""
    out = dict(entry)
    if isinstance(out.get("domain"), dict):
        out["domain"] = {**out["domain"],
                         "id": translate(DOMAIN_ID, out["domain"].get("id", ""), "domain id")}
    if "maturity" in out:
        out["maturity"] = translate(MATURITY, out["maturity"], "maturity")
    if isinstance(out.get("review"), dict) and "status" in out["review"]:
        out["review"] = {**out["review"],
                         "status": translate(REVIEW_STATUS, out["review"]["status"], "review status")}
    if isinstance(out.get("text"), dict):
        out["text"] = {
            lang: ({**t, "kind": translate(TEXT_KIND, t["kind"], f"text kind ({lang})")}
                   if isinstance(t, dict) and "kind" in t else t)
            for lang, t in out["text"].items()
        }
    return out
