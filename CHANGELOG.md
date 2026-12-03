# Changelog

Versions follow `YYYY.MM.N`. Each release lists the entries that were added,
changed or removed.

## Unreleased

Nothing yet.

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
