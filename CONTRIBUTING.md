# Contributing

Thank you for helping. Every entry is a small text of its own, so the rules
below are mostly about where the text comes from.

**Contributions go through the portal at
[openeffectscatalog.org](https://openeffectscatalog.org), not through pull
requests here.** Under "Contribute"
([English](https://openeffectscatalog.org/en/contribute),
[Deutsch](https://openeffectscatalog.org/de/mitmachen)) you can

- **review a draft:** pick a free draft, check it against its sources,
  improve it and submit it;
- **add a new effect:** describe it in your own words, pick its cells in the
  grid and name a source.

You need no account and no GitHub account for either.

## How a contribution gets here

1. **You submit it in the portal**, with an account or without one. You
   choose how you are named: your name, a pseudonym, your GitHub username
   (if your account is linked to GitHub) or "Anonymous".
2. **You confirm the rules and consent there.** You confirm that you phrased
   the text yourself and that you place it under the MIT License, say whether
   an AI helped with text or translation, and consent to the contribution
   being published in this repository and its releases. Being named, being
   co-author of the commit and status emails are optional.
3. **A second person reviews it.** A reviewer checks the facts against the
   sources, the wording (with the help of a plagiarism check), the cells and
   every language version, then approves it, asks for changes or rejects it.
   After a request for changes you submit a revised version in the portal.
   Nobody reviews their own contribution.
4. **The portal's bot writes it into this repository.** After the approval,
   the GitHub App `OEC Portal` opens a pull request as `oec-portal[bot]`: one
   commit with the entry file and, if needed, the new names for `NOTICE.md`.
   GitHub merges it as soon as the check "Validate entries and build
   effects.json" is green. The approval in the portal is the review; the pull
   request is not reviewed again on GitHub.

You can withdraw a contribution in the portal until the pull request is
opened. You can revoke being named at any time; the bot then replaces your
name with "Anonymous" in the files and in `NOTICE.md`. The git history keeps
the old name.

## The rules that matter: own wording, own allocation, human review

1. **No copied text.** Sources (Wikipedia, textbooks, papers) are for looking
   the facts up. Physical facts are free; somebody else's wording is not. Do
   not paste, and do not paraphrase sentence by sentence.
2. **Nothing from other effect databases or effect catalogs**, online or in
   print. Not their text, not their list of entries, and not their allocation
   of effects to functions. Their selection and allocation are protected
   (in the EU by the database right), even where single facts are not.
   Decide the cells for an entry yourself, from what the effect does.
3. **AI may draft, a person reviews.** An AI may find candidates, draft
   entries and translate. Machine-written text is marked `kind: machine`
   with the model in `model`; a pure machine draft has an empty `authors`
   list, so no person's name stands over text nobody has read. **Nothing goes
   into a release before a person has reviewed it** (see below).

Contributions that break these rules are rejected, however good the content.

## Errors in an entry

Report an error in an entry as an
[issue](https://github.com/truinorva/open-effects-catalog/issues/new) here:
name the entry and say what is wrong and how you know. "Report an error" on
each entry's page at openeffectscatalog.org opens such an issue for you. A
maintainer corrects the entry. If it is a draft, you can also improve it
yourself in the portal.

## A cell is missing

The cells come from the vocabulary in
[`vocabulary/vocabulary.yaml`](vocabulary/vocabulary.yaml): actions, objects,
operations and parameters. If an effect needs one that is not there, the
preferred way is the portal: add the effect with the cells that fit best and
name the missing action, object, operation or parameter under "Message to the
reviewers", with the reason. An issue here works too; say which effects need
it.

Apart from these two cases, please do not use issues for contributions: new
effects and improved drafts go through the portal.

## Pull requests on GitHub

Pull requests in this repository come from the portal's bot and from the
maintainers. A pull request from a fork is closed with a pointer to the
portal, however good its content: only the portal records the consents and
the review that every entry needs.

Forking stays welcome. Under the MIT License you may copy the data, change it
and keep working on your own copy, and every release can be downloaded (see
[`README.md`](README.md)).

## Licence of contributions

Everything in this repository is published under the MIT License (see
`LICENSE`). In the portal, contributors place their contribution under it and
confirm that they may do so without infringing the rights of others. A
maintainer who opens a pull request agrees to the same.

---

## For maintainers

The maintainers are Jens Träger (Truinorva) and Robert Adunka (TRIZ
Consulting Group); they are the only people with write access. The rest of
this file is for them. It also describes the rules the portal keeps when it
writes an entry: the bot's pull requests pass the same check as everyone
else's.

### Pull requests and `main`

Nobody pushes to `main` directly, not even an admin. Every change, the bot's
included, arrives as a pull request against `main` and can be merged only
once the check "Validate entries and build effects.json" is green. Work on a
branch, open a pull request, merge it when the check is green. Releases are
tagged from `main` (see "Releasing" in [`README.md`](README.md)).

Close a pull request from a fork with a friendly pointer to
<https://openeffectscatalog.org/en/contribute>, whatever it contains. An
error reported in an issue is fixed by a maintainer's pull request; an issue
that offers a new effect or a text gets the same pointer to the portal.

### The bot's pull requests

- **One branch per submission**, `portal/<submission id>`, with one commit:
  `effects/<id>.yaml` and any new names from `authors` and `review.by` in the
  contributor list of `NOTICE.md`. If the contributor agreed, the commit names
  their GitHub account as co-author.
- **Auto-merge:** the bot switches on auto-merge; GitHub squash-merges the
  pull request once the required check is green. The squash commit carries the
  entry's title and the pull request number.
- **Names:** if a contributor revokes being named or a reviewer changes their
  name, the bot rebuilds an open branch, or opens a pull request
  `portal/rename-<n>` for entries that are already merged.
- **Leave them alone on GitHub.** Do not push to a `portal/…` branch: when
  the bot rebuilds it from `main`, your commit is gone. A red check or a pull
  request closed on GitHub holds the submission up in the portal; the admins
  get an email, and the submission's page in the portal's admin area offers
  "Try again" or "Back into review".
- **Conflicts:** the bot never overwrites an entry file that changed on
  `main` after the contributor reserved the draft; the submission is held up
  instead, and an admin takes it back into review. So do not change an entry
  by hand while someone is working on it in the portal.

### Entry files

Every entry is `effects/<id>.yaml`; the portal writes it exactly as
`tools/yamlio.py` does. [`templates/new-effect.yaml`](templates/new-effect.yaml)
explains every field. To create one by hand:

```bash
python tools/new_effect.py <id> --name-en "..." --name-de "..." --author "Your Name" --source <url>
```

- **id**: English, lower case, words joined by hyphens, e.g. `acoustic-levitation`.
  It equals the file name and never changes once merged. If an entry must be
  renamed, merged into another or removed after all, see "Renaming or
  removing an entry" below.
- **functions**: every `action|object` cell the effect can fulfil. The ids are
  in `vocabulary/vocabulary.yaml`. A verb belongs to a cell only if the effect
  changes or maintains a parameter of that object.
- **home**: the cell where the entry was first found; must be one of `functions`.
- **parameters**: the independent second view, `operation|parameter`.
- **text**: at least one language; `name` and `description` are required.
  `example`, `conditions`, `limits` and `sideEffects` are worth filling in:
  limits and side effects are what make an entry useful.
- **sources**: where a reader can check the facts.
- **authors**: every name here must be in the contributor list in `NOTICE.md`;
  the build fails otherwise. The bot adds new names itself.

No two entries may share a name; the build rejects duplicates. Then run:

```bash
python tools/build.py --check
```

When you change an entry, set `updated` to today's date in every language
block you changed. If you substantially rewrite an entry, add your name to
`authors`.

Entries with `origin: triz-consulting` were written by Robert Adunka and his
co-authors for the TRIZ Effects Database and are used here under MIT with his
permission. They may be improved here like any other entry.

### Renaming or removing an entry

An id is an address: links from elsewhere, the entry's page in the portal and
the portal's records of who contributed what all use it. When it must change
after all, or an entry leaves the catalog, the old id gets a line in
[`redirects.yaml`](redirects.yaml), in the same pull request:

- **Renamed:** `git mv` the file, change `id`, and add `old-id: new-id`.
- **Merged into another entry:** delete the file, add `old-id: kept-id`.
- **Removed, nothing continues it:** delete the file, add `old-id: null`.

Fix every `uses` that named the old id. A line always points to an entry that
exists now; when that entry is renamed later, change every line that points to
it. An old id cannot be used for a new entry while it is listed; to bring it
back, delete its line. The build checks all of this, and that every id that
ever had a file in `effects/` is either still there or listed.

The portal reads the file: contributions made there, their credits and review
notes move to the new id, and the old address leads to the new entry. A
contribution whose entry was removed (`null`) counts as no longer in the
catalog, which starts its deletion period (the portal's privacy policy).
Check in the portal that nobody is working on the entry first: a submission
in progress for the old id is held up until an admin takes it back into
review.

### Reviewing an entry

Every entry has a review flag. `tools/build.py` puts only entries with
`review.status: reviewed` into a release; drafts stay in the repository.

```yaml
review:
  status: reviewed          # reviewed | unreviewed
  by:
    - Your Name             # also listed in NOTICE.md
  date: '2026-11-19'
```

Before an entry is set to `reviewed`, check:

- **Facts:** every statement holds up against the sources; add a source if
  one is missing.
- **Wording:** nothing is copied. Search one distinctive sentence on the web,
  and rewrite what reads like a translation of someone else's text.
- **Cells:** each function cell is justified by what the effect does to that
  object; `home` is one of them; parameter cells fit.
- **Languages:** read every language version and set its `kind` from
  `machine` to `reviewed` (the build refuses a reviewed entry with unread
  machine text).

Reviewers in the portal go through the same checklist before they approve.
The approval sets `review.status: reviewed` with the reviewer's name and the
date, and turns every `kind: machine` into `reviewed`.

Entries imported from the TRIZ Effects Database count as reviewed: TRIZ
Consulting Group releases every entry through a reviewer before publishing it.
The drafts taken over from its curation page on 2026-12-04
(`tools/import_tcg_curation.py`) were not released there; they carry
`origin: triz-consulting` with `review.status: unreviewed` and are reviewed
like every other draft.

The curation page stays in use until its last takeover. A later run of
`tools/import_tcg_curation.py` on a new copy of the page's state updates
those drafts and writes what was released there since as reviewed entries. It
never overwrites a draft that changed here since the last takeover and never
touches an entry reviewed here; what needs a decision is listed (see the
tool's description). Start with `--dry-run`, and pass the commit of the last
takeover as `--since` once there has been another one. New names in
`authors` go into `NOTICE.md`; the build asks for them.

### Ids are English

Everything a program reads is an English id: lower case, words joined by
hyphens (`acoustic-levitation`, `process-engineering`, `unreviewed`). That
holds for entry ids, cells, the vocabulary, `domain.id`, `maturity`,
`review.status` and `text.<lang>.kind`. German belongs in the texts
(`text.de`) and in the `de` labels, nowhere else. The schema allows only the
English values, and the build refuses a second id for a scientific field
that already has one.

The TRIZ Effects Database writes some of these ids in German.
[`tools/upstream_ids.py`](tools/upstream_ids.py) holds the table; both import
tools translate with it and stop at an id the table does not know. Add the
English id there first.

### Changing the vocabulary

`vocabulary/vocabulary.yaml` was taken over once from the TRIZ Effects
Database (version 2.1.1) and has been maintained here since 2026-11-20.
`tools/import_tcg.py` does not overwrite it; it only reports how the upstream
vocabulary differs.

- Labels, hints and synonyms may be reworded at any time.
- Ids never change: every cell in `effects/` refers to them. (The four kinds
  of actions got English ids once, on 2026-12-09; no cell refers to a kind.)
- A new action, object, operation or parameter is added by pull request.
  Explain which effects need it. Suggestions come from the portal (in the
  message to the reviewers) or from an issue. Object and parameter ids must
  never overlap; the build checks this.

### Changing the tools

`tools/build.py` is the last gate for every pull request, including those
opened by the portal's bot. Every rule it applies has a test in
`tests/test_build.py`; change a rule and its test together.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

The portal keeps a copy of `schema/effect.schema.json` and writes YAML like
`tools/yamlio.py`. A change to either has to reach the portal as well, or its
pull requests fail here.
