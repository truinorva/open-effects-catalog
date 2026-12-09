# Changelog

Versions follow `YYYY.MM.N`. Each release lists the entries that were added,
changed or removed.

## Unreleased

## 2026.12.2 (2026-12-09)

61 reviewed entries (58 effects and 3 applications); 1126 drafts stay in the
repository and are not part of it. No entry changed: `effects.json` is the
same as in 2026.12.1 apart from the version (fingerprint `5b2216be2414990e`).
This release brings the tools for further takeovers from the TRIZ Effects
Database.

- `tools/import_tcg_curation.py` can run again. The curation page stays in use
  until its last takeover (planned for the end of January 2027), and a later
  run brings the drafts of 2026-12-04 up to date. No entry changes with this:
  a run on the page's state of 2026-12-09 writes nothing.
  - A draft that changed on the curation page is updated, as long as its file
    here is still the one the last takeover wrote (`--since`, read from git).
    A draft that changed here stays; one that changed on both sides is listed
    and not written.
  - A candidate that still has no text there keeps the AI draft written for
    it here; its cells, parameters, domain and sources follow the page.
  - A candidate released there that is not reviewed here becomes a reviewed
    entry, as `tools/import_tcg.py` writes it from the published
    `effects.json`, with the day of its release there as review date. That
    file is exported there by hand, so the takeover does not wait for it
    (`atomization` in 2026.12.1 was done by hand this way).
  - Candidates discarded there that are still a draft here, and drafts here
    that are no longer on the page, are listed for a decision. Nothing is
    removed.
- `tools/import_tcg.py` follows the ids of the takeover: an entry released
  under an id that was corrected or merged here (`piezolectric-effect`) is
  written under the id it has here instead of a second time. An entry that
  did not change upstream keeps its review date; a re-sync used to set the
  date of 54 unchanged entries to the current data version.

## 2026.12.1 (2026-12-09)

61 reviewed entries (58 effects and 3 applications); 1126 drafts stay in the
repository and are not part of it.

- **Added:** `atomization` (Zerstäubung). It was released on the curation page
  of the TRIZ Effects Database on 2026-12-04 and is not yet in its
  `effects.json`; texts, cells and sources were here already as a draft and
  are unchanged. Now `review.status: reviewed` by TRIZ Consulting Group, like
  every entry released there. The other 60 released entries match the
  curation page field by field.
- **English ids** (breaking for anyone who reads `effects.json`,
  `vocabulary.json` or the YAML files by program). The catalog had taken over
  a few German ids from the TRIZ Effects Database. Everything a program reads
  is English now; names, descriptions and labels stay bilingual (`de`, `en`).
  Entry ids, cells, field names and the ids of actions, objects, operations
  and parameters were English before and are unchanged.

  | Where | Before | Now |
  | --- | --- | --- |
  | `review.status` | `geprueft`, `ungeprueft` | `reviewed`, `unreviewed` |
  | `text.<lang>.kind` | `original`, `geprueft`, `maschinell` | `original`, `reviewed`, `machine` |
  | `maturity` (effects) | `lehrbuch`, `nische`, `verbreitet` | `textbook`, `niche`, `widespread` |
  | `maturity` (applications) | `kindheit`, `wachstum`, `reife`, `niedergang` | `infancy`, `growth`, `maturity`, `decline` |
  | `domain.id` | `Physik`, `Chemie`, `Biologie`, `Geometrie`, `Rheologie`, `Verfahrenstechnik`, `Materialwissenschaft` | `physics`, `chemistry`, `biology`, `geometry`, `rheology`, `process-engineering`, `materials-science` |
  | vocabulary: `kinds[].id` and `kind` of an action | `aendern`, `erhalten`, `messen`, `bestand` | `change`, `maintain`, `measure`, `existence` |
  | vocabulary: `meta.hinweis` | German text | `meta.note`, English text |

  `domain.de` and `domain.en` keep the names (`Physik`, `Physics`). The
  schema allows only the new values and wants `domain.id` in lower case with
  hyphens; the build refuses a second id for a scientific field that already
  has one. All 1187 entries were rewritten by script; nothing else in them
  changed. [`tools/upstream_ids.py`](tools/upstream_ids.py) holds the table,
  and `tools/import_tcg.py` and `tools/import_tcg_curation.py` translate with
  it, so a re-sync from the TRIZ Effects Database keeps working.
- New [`redirects.yaml`](redirects.yaml): where an entry went that left
  `effects/`, `old-id: new-id` or `old-id: null`. `tools/build.py` checks it
  and that every id that ever had a file in `effects/` is either still there
  or listed; CI therefore checks out the whole history. The portal follows it:
  old addresses lead to the new entry, and contributions move with it. First
  line: `vaporization: evaporation`.
- Took over the unreleased work from the curation page of the TRIZ Effects
  Database (state of 2026-12-04) as drafts, so that it can be reviewed here
  (`tools/import_tcg_curation.py`). Every one carries `origin: triz-consulting`
  and `review.status: unreviewed`; none is part of a release yet.
  - 265 proposals with a machine text there (Gemini), mapped like the page's
    own export: cells and parameter cells checked against the vocabulary,
    domain, maturity and sources as given there.
  - 8 entries that people were still working on there, with their texts and
    their names as authors.
  - 79 of them replace an AI draft of this repository: 66 with the same id,
    13 with the same name under another id (the draft's id is kept, so its
    address stays). `vaporization` is removed; `evaporation` replaces it.
  - 10 ids lost an "e" there (`piezolectric-effect`) and are taken over under
    the spelling of their English name.
  - 41 proposals had only a name, cells and sources there; they get a new AI
    draft (`kind: machine`, model `claude-opus-5-5`) with those cells and
    sources.
  - Not taken over: `magnetic-levitation` (the reviewed
    `magnetic-levitation-maglev` covers it), three proposals without text that
    duplicate an entry here (`magnetic-alignment`,
    `optical-total-internal-reflection`,
    `phase-change-material-pcm-thermal-storage`) and two discarded candidates.
    `abrasion`, `peltier-effect` and `reflection` had no text there; the AI
    drafts here stay.
  - The catalog had 1187 entries then: 60 reviewed, 1127 drafts.
- `tools/import_tcg.py` no longer reports drafts with `origin: triz-consulting`
  as "no longer upstream"; only reviewed entries can go missing there.

## 2026.12.0 (2026-12-03)

First release: 60 reviewed entries (57 effects and 3 applications), all from
the TRIZ Effects Database. The 893 AI drafts stay in the repository and are not
part of it. The test prerelease v0.0 is superseded.

- Repository set up: one YAML file per entry, JSON Schema, vocabulary,
  validation and build (`tools/build.py`), release workflow.
- Imported 51 effects and 3 applications from the TRIZ Effects Database by
  Robert Adunka, TRIZ Consulting Group (data version 2026-11-11, CC BY 4.0),
  together with its vocabulary (version 2.1.1).
- Review flag: every entry carries `review.status` (`geprueft` | `ungeprueft`).
  Only reviewed entries go into a release. Entries from the TRIZ Effects
  Database count as reviewed (TRIZ Consulting Group releases each entry
  through a reviewer).
- AI may draft entries; machine text is marked `kind: maschinell` with the
  model, and a pure draft names no author. A person reviews before release.
- Duplicate check: no two entries may share a name in any language.
- 895 AI drafts (489 effects, 406 applications), not reviewed and therefore
  not released. Names and Wikipedia links come from Truinorva's candidate
  list; descriptions, examples, limits and cell allocations are newly
  written. Candidates that duplicate a TRIZ Effects Database entry were left
  out (the curated entry takes precedence), and duplicates among the drafts
  were merged.
- Licence: the imported entries and the vocabulary are now used under MIT with
  the permission of Robert Adunka, TRIZ Consulting Group; the release licence
  is plain MIT. Copyright holders in LICENSE and NOTICE.md are Truinorva GmbH,
  TRIZ Consulting Group GmbH and the contributors; NOTICE.md credits Robert
  Adunka as the author of the TRIZ Effects Database.
- Vocabulary: taken over once (version 2.1.1) and maintained in this
  repository from now on. `tools/import_tcg.py` no longer overwrites
  `vocabulary/vocabulary.yaml`; it reports upstream differences and warns
  when an imported entry uses a cell the vocabulary does not know.
- `templates/new-effect.yaml`: commented template for new entries, usable
  directly in the GitHub web editor.
- Renamed to **Open Effects Catalog** (repository `truinorva/open-effects-catalog`),
  in line with the established term "effects database". Links to the old name
  `open-effect-catalog` are redirected by GitHub.
- Tests: `tests/test_build.py` covers every rule of `tools/build.py`
  (vocabulary, cells, duplicates, names in NOTICE.md, release only with
  `geprueft`); the workflow runs them before the build. Dependabot keeps
  the GitHub Actions and the Python packages up to date.
- Six effects from the TRIZ Effects Database, data version 2026-11-25 (MIT):
  `combustion`, `cryogenic-grinding`, `hydro-abrasive-machining`,
  `laser-ablation`, `plasma-incineration` and `wet-oxidation`. `combustion`
  and `laser-ablation` replace the AI drafts with the same id (the curated
  entry takes precedence); `laser-ablation` is now an effect, no longer an
  application. This leaves 893 AI drafts (488 effects, 405 applications).
