# NOTICE — Open Effects Catalog

Open Effects Catalog
Copyright (c) 2026 Truinorva GmbH, TRIZ Consulting Group GmbH and contributors
(the contributors are named below).

This file is the **single place of attribution** for the whole data set.
Nobody who uses or passes on the data has to credit entries one by one.

## Licence

Everything in this repository — entries, vocabulary, schema, tooling and
documentation — is released under the **MIT License**, see
[`LICENSE`](LICENSE). The release file `effects.json` states it in
`meta.license`.

## How to attribute

Keep `LICENSE` (or a link to it) with the data or with a product built on it,
as the MIT License requires. On an imprint, an "Open-source licences" page or
in an About box, one line is enough:

> Open Effects Catalog — © 2026 Truinorva GmbH, TRIZ Consulting Group GmbH
> and contributors, MIT License.

German version:

> Open Effects Catalog unter MIT-Lizenz, Copyright 2026 Truinorva GmbH,
> TRIZ Consulting Group GmbH und Mitwirkende.

The `authors` field stays in every entry as data; you need not display it.

## Where the first entries come from

The first 51 effects, 3 applications and the vocabulary (actions, objects,
operations, parameters) were written by Robert Adunka and his co-authors for
the **TRIZ Effects Database** of TRIZ Consulting Group,
https://www.triz-consulting.de/EffectsDatabase/ (data version 2026-11-11,
vocabulary version 2.1.1). There they are published under CC BY 4.0. Robert
Adunka, TRIZ Consulting Group, permitted their use in this repository under
the MIT License.

Six more effects (`combustion`, `cryogenic-grinding`,
`hydro-abrasive-machining`, `laser-ablation`, `plasma-incineration` and
`wet-oxidation`) come from its data version 2026-11-25, which is published
under the MIT License: Copyright (c) 2026 TRIZ Consulting Group GmbH, Robert
Adunka and contributors. The entries taken over earlier are unchanged in that
version.

Further drafts come from the curation page of the TRIZ Effects Database
(state of 2026-12-04), where they were not yet released: machine texts and
texts of the contributors named below. They carry `origin: triz-consulting`
and `review.status: unreviewed` and are reviewed in this repository. As in
the page's own export, cells the vocabulary does not allow were dropped.
One of them, `atomization`, was released there on 2026-12-04 and counts as
reviewed here since.

They were converted into one YAML file per entry and one vocabulary file;
wording and cell allocations were not changed at import. Ids that the TRIZ
Effects Database writes in German (scientific field, maturity, review status,
kind of a text, kind of an action) are English here since 2026-12-09. The vocabulary was
taken over once and has been maintained in this repository since 2026-11-20. Entries taken over
this way carry `origin: triz-consulting`. All later changes are recorded in
the git history.

## Contributors

Authors of entries, in alphabetical order. `tools/build.py` fails if an
author named in an entry is missing here — add yourself with your first entry.

- Adrian Fischer
- Caroline Schildt
- Eric Dirk Pryputsch
- Felix Voss
- Finn-Ole Jensen
- Jonathan Pfarherr
- Maximilian Kreppel
- Nils Greve
- Obaidullah Sharifi
- Philipp Mahncke
- Robert Adunka (TRIZ Consulting Group) — author of the TRIZ Effects Database and its vocabulary
- Tabitha Adunka
- Till Wersig
- Tim Jacobsen
- Tim Kunkelmann
- Walid Sayd

Contributors who chose not to be named are credited as:

- Anonymous

Maintained by Truinorva GmbH.
