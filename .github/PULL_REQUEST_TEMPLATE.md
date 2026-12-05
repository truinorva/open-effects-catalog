<!--
Contributions go through the portal: https://openeffectscatalog.org/en/contribute
Pull requests here come from the portal's bot (oec-portal[bot]) and from the
maintainers. A pull request from a fork is closed with a pointer to the portal
(see CONTRIBUTING.md).
-->

## What changes

<!-- Correction, vocabulary change, tool change, import … -->

## Checklist

- [ ] No sentence is copied; sources were used only to look facts up.
- [ ] Nothing was taken from another effect database or catalog (text, entry list or cell allocation).
- [ ] AI-written text is marked `kind: maschinell` with `model`.
- [ ] Entries I reviewed have `review.status: geprueft`, my name in `review.by` and the date.
- [ ] Every name in `authors` and `review.by` is in the contributor list of `NOTICE.md`.
- [ ] Nobody is working on an entry I changed in the portal (the bot would not overwrite it).
- [ ] An entry I renamed, merged into another or removed has its old id in `redirects.yaml`.
- [ ] `python tools/build.py --check` passes.
