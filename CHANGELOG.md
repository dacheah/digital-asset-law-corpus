# Changelog

## Unreleased

- Recorded the F1 coverage policy (Option A, decided 2026-12-23): the canonical-only concept
  index covers the 34 canonical records whose language has keyword support; the 14 canonical
  records in Arabic, Simplified Chinese, Japanese, Korean, Thai and Vietnamese are intentionally
  outside concept-index coverage. The generated vocabulary doc names the excluded records, and
  empty `tags` are documented as “out of scope”. No concept tags, authoritative texts or derived
  records changed.
- Recorded the F4 canonical-language policy (Option A, decided 2026-12-23): tags are
  language-specific and not comparable across versions; the canonical concept index keeps
  German for the Swiss multilingual instruments and English for the Hong Kong and Maltese
  instruments. Parallel versions remain in their records but outside the index, and tags are
  not propagated between versions. No concept tags, authoritative texts or derived records
  changed.

## v1.2.0 — 2026-12-23

Concept-layer tooling, documentation and keyword-matcher release. No authoritative text, instrument count or dated-record set changed (still 57 instruments across 21 jurisdictions; 67 dated authoritative records).

- Added `scripts/build_derived.py` and its domain configuration `scripts/concepts.py`; the builder
  rebuilds concept tags, `derived/concept-index.json`, `derived/concept-index.md` and
  `docs/concept-vocabulary.md` from the recorded `structure.json` units. Keyword matching is now
  case-insensitive and word-boundary anchored (stems via `*`; CJK literal substrings).
- F1 (language coverage) and F4 (non-canonical indexing) remain open decisions: 14 canonical
  records in Arabic, Simplified Chinese, Japanese, Korean, Thai and Vietnamese remain untagged,
  and the concept index stays canonical-language-only under its existing 48-version map.
- Tag coverage changed materially when the configured keyword list was applied across all records
  instead of the old tags: 50 of 67 concept files changed in parsed content (17 further files
  differ only by an added trailing newline); tag assignments went from 3,830 to 3,896
  (canonical-index entries 3,036 to 2,758). Brazilian and Indonesian records lost most tags
  because the keyword list has little Portuguese or Indonesian vocabulary; non-canonical
  Traditional Chinese Hong Kong records gained tags. Treat this as an unreviewed keyword baseline,
  not a reviewed classification.
- `derived/concept-index.md` was deliberately added to `corpus_manifest.json` (418 covered files);
  `docs/concept-vocabulary.md` and the two new scripts remain outside the manifest as
  documentation/tooling. Regenerated hashes and root hash; `verify_integrity.py` is GREEN.

## v1.1.0 — 2026-12-23

Currency refresh of the ten stale manual-source records, added Akoma Ntoso identifiers, and repairs to the derived-concept layer. No new instruments (still 57 instruments across 21 jurisdictions; 67 dated authoritative records).

- Switzerland: added Fedlex consolidations of the Code of Obligations (SR 220, Art. 973d–973i) at 1 October 2026 (de/fr/it) and FinfraG (SR 958.1, Art. 73a–73f) at 1 February 2024 (de/fr/it), superseding the 2026-01-01 and 2024-01-01 records. Missing marginal/article headings restored.
- Hong Kong: added HKeL verified-copy records for Cap. 615 Part 5B at 24 September 2026 (en, zh-Hant; full Part 5B, 80 sections) and Cap. 656 at 10 September 2026 (en, zh-Hant; E.R. 2 of 2026 omissions reflected), superseding the 2023-06-01 and 2025-08-01 records. Traditional Chinese source URLs now use the resolving `!zh-Hant-HK` form.
- Supersession links (`supersedes` / `superseded_by`) recorded on both old and new version metadata; derived structure/concept metadata generated for the new versions; `data/` exports regenerated; the concept index indexes the current canonical version once per instrument; `monitoring/sources.json` notes updated to the held versions.
- Follow-up: fixed the pre-existing Brazil `br/lei/virtual-assets-framework-2022` `original_sha256` mismatch (issue #4). Metadata now records the committed `original.html` bytes (`sha256:12d5d41a…`) and appends an integrity-reconciliation entry to `capture_history` (retaining the 2026-07-09 capture hash as history); `text.txt` was re-attested against the committed HTML (72 non-empty lines / 21 blocks, 0 missing; Art. 1º–Art. 14 present).
- Derived-layer repair (two mechanical defects from the 2026-12-23 concept-tag review): assigned stable `unit_id` (`uNNNN`) to every structural unit and keyed concept tags, `derived/concept-index.json` and `data/provisions.jsonl` by it; rebuilt the concept index canonical-only (48 canonical concept files, 3,036 assignments; removes non-canonical `ch/act/dlt-2020` fr/it and `mt/act/vfaa-2018` mt entries); repaired `export_hf_dataset.py` tag alignment so a tag is applied only to its own unit (1,217 tagged provision rows; the old key collapse had populated 2,204 rows, with 1,668 misattributed). Added `scripts/verify_derived.py` and a `validate-corpus.yml` CI step; concept sets and texts unchanged.
- Identifiers: added Akoma Ntoso identifiers (`akn_uri`, `akn_expression_uri`, `akn_uri_basis`, `akn_uri_note` — present but empty on all records) to all 67 published records; 59 use the ISO 3166 basis and 8 use `akn4eu`.
- Tooling: added `scripts/gen_corpus_manifest.py` (`--check` and regeneration) and `.github/workflows/verify-integrity.yml`; vendored the AKN validation chain from `provenance-corpus-builder` (`scripts/akn.py`, `scripts/validate_corpus.py`, `scripts/hashing.py`, `scripts/requirements.txt`, `schema/akn-registry.json`), added `validate-corpus.yml` CI, and added the registry to `corpus_manifest.json`; full `validate_corpus.py` → `RESULT: OK` (67 authoritative, 67 derived; 0 warnings), `akn.py --selftest` OK. Also vendored the repaired `scripts/export_hf_dataset.py`.
- Monitoring: tracked and armed the monthly `watch-sources.yml` over 57 declared sources; 18 carry `monitor_url`, 15 are declared manual-review (nine Swiss Fedlex, four Hong Kong e-Legislation, two Singapore AGC), and 56 carry an `expect_contains` anchor. Endpoints were repaired and the 2026-12-22T12:14:21Z sweep reported 0 changed, 0 suspect, 0 errors and 15 manual-review. Monitoring only opens review issues; nothing is ingested automatically.
- Integrity: `corpus_manifest.json` regenerated; `verify_integrity.py` → GREEN (417 files, root hash reproduces).

## v1.0.1 — 2026-07-11

Tooling and metadata patch. No change to the corpus contents (still 57 instruments across 21 jurisdictions).

- Fixed: the `verify_integrity.py` shipped in v1.0.0 was truncated (missing its `__main__` entry point) and
  silently exited without verifying anything. Restored the complete script — it re-hashes every file against
  `corpus_manifest.json`, re-derives the root hash, and reports GREEN/RED. Anyone who fetched v1.0.0 should
  re-fetch v1.0.1 to independently verify the corpus.
- Added: canonical repository, releases, and citation links in the README; `repository-code` and `url` in `CITATION.cff`.
- Integrity: `corpus_manifest.json` regenerated; `verify_integrity.py` → GREEN (356 files, root hash reproduces).

## v1.0.0 — 2026-07-11

First public release.

- 57 authoritative instruments across 21 jurisdictions, authentic languages: ar, de, en, es, fr, id, it, ja, ko, mt, pt-BR, th, tr, vi, zh-Hans, zh-Hant.
- Every record carries official source, retrieval date, official citation, jurisdiction,
  language, authoritative-status flag, and a SHA-256 content hash; each text verified against
  its official source.
- Derived layer: structural parsing + neutral concept tags (clearly separated from the
  authoritative texts).
- Records whose reuse terms are still to be confirmed are withheld pending confirmation.
- Integrity: `corpus_manifest.json` + `verify_integrity.py` (offline, read-only).
