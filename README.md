# Open Effects Catalog

An open catalog of physical, chemical, biological and geometric **effects**,
searchable by function. Ask "how do I *move* a *liquid*?" and get every effect
that can do it, with a short explanation, an example, its limits and side
effects, in German and English. Made for function-oriented search in TRIZ,
engineering design and everyday problem solving.

- **One file per entry.** Every effect lives in `effects/<id>.yaml` and can be
  edited, reviewed and discussed on its own.
- **One file per release.** A tag bundles all entries into a single
  `effects.json` attached to the GitHub Release.
- **Reviewed before release.** Every entry carries a review flag. Drafts —
  also AI drafts — may live in the repository, but only entries a person has
  checked go into a release.
- **Attribution in one place.** Credit is given once, centrally, in
  [`NOTICE.md`](NOTICE.md), not per entry.

> **Kurz auf Deutsch:** Offener Effektkatalog: physikalische, chemische,
> biologische und geometrische Effekte, gesucht nach Funktion. Jeder Effekt ist eine
> eigene YAML-Datei unter `effects/`; ein Release packt alle Einträge in eine
> `effects.json`. Die Namensnennung steht gesammelt in `NOTICE.md`, nicht an
> jedem Effekt.
>
> **Mitmachen** geht über das Portal unter
> [openeffectscatalog.org/de/mitmachen](https://openeffectscatalog.org/de/mitmachen),
> nicht über Pull Requests hier: Entwürfe prüfen und verbessern oder neue
> Effekte eintragen, mit oder ohne Konto. Nach der Prüfung durch eine zweite
> Person schreibt der Bot des Portals den Eintrag als Pull Request in dieses
> Repository. Fehler in einem Eintrag bitte als Issue hier melden („Fehler
> melden“ auf der Seite des Eintrags öffnet eins). Releases herunterladen und
> das Repository unter der MIT-Lizenz forken ist ausdrücklich erlaubt.

## Contributing

Contributions go through the portal at
[openeffectscatalog.org/en/contribute](https://openeffectscatalog.org/en/contribute),
not through pull requests here: review and improve a draft or add a new
effect, with or without an account. After a second person has reviewed it,
the portal's bot writes the entry into this repository as a pull request.
Please report errors in an entry as an issue here ("Report an error" on the
entry's page opens one). [`CONTRIBUTING.md`](CONTRIBUTING.md) has the rules,
especially the one on **own wording**, and the details.

Downloading releases and forking the repository stay explicitly welcome:
under the MIT License you may use, change and pass on the data, also in a
copy of your own.

## How the data is organised

Each entry is found in two independent grids:

- **Function view:** *action × object*, e.g. `move|liquid`, `hold|particles`.
  27 actions in six groups (position and movement, shape, cohesion, matter,
  thermal, sensing) and five objects (solid, particles, liquid, gas, field).
- **Parameter view:** *operation × parameter*, e.g. `increase|speed`,
  `change|orientation`.

The vocabulary for both views lives in
[`vocabulary/vocabulary.yaml`](vocabulary/vocabulary.yaml). It was taken over
once from the TRIZ Effects Database (version 2.1.1) and is maintained in this
repository by its maintainers. Its ids are stable; labels, hints and synonyms
may be reworded at any time.

**Ids are English, texts are bilingual.** Everything a program reads (entry
ids, cells, the kinds of actions, scientific fields, maturity, review status)
is an English id in lower case. The names and descriptions of the effects
and every label of the vocabulary are given in German and English.

```text
effects/                one YAML file per effect or application
vocabulary/             actions, objects, operations, parameters (maintained here)
templates/new-effect.yaml  commented template for a new entry (maintainers)
schema/                 JSON Schema for an entry (editors validate as you type)
dataset.yaml            release metadata and upstream collections
tools/build.py          validate everything and bundle dist/effects.json
tools/new_effect.py     create an empty entry to fill in
tools/import_tcg.py     re-sync entries from the TRIZ Effects Database (not the vocabulary)
tools/import_tcg_curation.py  take over the state of its curation page (drafts, and what was released since)
tools/upstream_ids.py   the German ids of that database and their English ids here
NOTICE.md               licences, attribution, contributors
```

### An entry

```yaml
# yaml-language-server: $schema=../schema/effect.schema.json
id: acoustic-levitation
kind: effect                 # effect | application
home: hold|liquid            # the cell where the entry was first found
functions:                   # every action|object cell it can fulfil
  - hold|liquid
  - move|particles
parameters:                  # every operation|parameter cell
  - change|position
uses: []                     # applications: ids of the effects they rely on
domain: {id: physics, de: Physik, en: Physics}
maturity: ''                 # textbook | niche | widespread (applications: infancy | growth | maturity | decline)
sources:
  - https://de.wikipedia.org/wiki/Levitation_(Technik)#Akustische_Levitation
authors:
  - Robert Adunka
origin: triz-consulting      # only for entries taken over from another collection
review:                      # only reviewed entries are released
  status: reviewed           # reviewed | unreviewed
  by: [TRIZ Consulting Group]
  date: '2026-11-11'
text:
  de:
    name: Akustische Levitation
    description: >-
      Eine Probe wie Styroporkügelchen oder Wassertropfen …
    example: Ultraschallluftlager
    kind: original           # original | reviewed | machine
    updated: '2026-09-16'
  en:
    name: Acoustic levitation
    …
```

The structure and the field names follow the
[TRIZ Effects Database](https://www.triz-consulting.de/EffectsDatabase/) of
TRIZ Consulting Group (`effects.json`, and `functions.json` for the
vocabulary). That database writes a few ids in German (`Physik`, `lehrbuch`,
`geprueft`, `maschinell`, `aendern`); here they are English since 2026-12-09.
[`tools/upstream_ids.py`](tools/upstream_ids.py) holds the table, and the
import tools translate with it. A tool built for the TRIZ Effects Database
reads a release of this catalog once it knows these ids.

## Using a release

Download `effects.json` from the
[latest release](https://github.com/truinorva/open-effects-catalog/releases/latest).
It contains a `meta` block (version, fingerprint, licence, attribution,
upstream collections, counts) and the `effects` array. `vocabulary.json` holds
the labels for every cell id.

Please keep [`NOTICE.md`](NOTICE.md) and [`LICENSE`](LICENSE) with the data, or
link to them. One line on your licences page is enough; NOTICE.md has the
wording in English and German.

## Working on the data

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt        # Windows: .venv\Scripts\pip
python tools/build.py --check                     # validate every entry
python tools/build.py                             # write dist/effects.json
```

`build.py` checks every file against the schema, every cell against the
vocabulary, every `uses` link, that each id equals its file name, that no two
entries share a name (duplicates), that every author and reviewer is
listed in NOTICE.md, and that every entry ever removed from `effects/` is
listed in [`redirects.yaml`](redirects.yaml) with the id it lives on under
(or `null`). The release contains only reviewed entries. CI runs the
same check on each pull request, including those of the portal's bot.

New entries come through the portal (see "Contributing" above). Maintainers
create one by hand from [`templates/new-effect.yaml`](templates/new-effect.yaml)
or with:

```bash
python tools/new_effect.py magnetostriction --name-en Magnetostriction --name-de Magnetostriktion --author "Your Name" --source https://en.wikipedia.org/wiki/Magnetostriction
```

## Releasing

Releases use calendar versions: `vYYYY.MM.N`, e.g. `v2026.12.0`.

```bash
git tag v2026.12.0
git push origin v2026.12.0
```

The workflow validates, builds with that version and attaches `effects.json`,
`vocabulary.json`, `NOTICE.md` and `LICENSE` to the release.

## Licence

Released under the **MIT License** — see [`LICENSE`](LICENSE). Anyone may use,
change and pass on the data, also commercially and inside closed products, as
long as the licence notice stays with it.

The first entries and the vocabulary were written by **Robert Adunka (TRIZ
Consulting Group)** and his co-authors for the
[TRIZ Effects Database](https://www.triz-consulting.de/EffectsDatabase/) and
are used here under MIT with his permission. All contributors and a ready-made
attribution line: [`NOTICE.md`](NOTICE.md).

© 2026 Truinorva GmbH, TRIZ Consulting Group GmbH and contributors.
