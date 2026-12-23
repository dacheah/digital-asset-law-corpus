# scripts — the source monitor (tracked, armed 2026-12-22)

`watch_sources.py` is this corpus's source monitor. It fetches every source declared in
`monitoring/sources.json`, reduces the page to **comparable text**, hashes that text, compares the
digest against the baseline in `monitoring/snapshots/`, retains the comparable text of every page
source under `monitoring/snapshots/pages/`, writes a bounded word-level diff note for any source that
moved, and writes `monitoring/last_report.md`. It only watches and queues — nothing is ever ingested
automatically, and a green run must never be read as "every source was checked".

The file is byte-identical to the same monitor in the space-law, bbnj and deep-seabed corpora
(v3.11, md5 `d94b2618d60764fc48fec2c45355fba8`). Its changelog comments record why each behaviour
exists and which failure it prevents; read them before changing anything.

## State: armed and repaired (2026-12-22)

- **Baselines are committed; the watchlist was repaired the same day.** The latest report is
  `monitoring/last_report.md` (sweep 2026-12-22T12:14:21Z, monitor v3.11): **0 changed, 0 suspect,
  0 schema-suspect, 15 manual-review, 0 error**. The first armed sweep earlier that day reported
  0 changed, 21 suspect (content under floor), 4 fetch errors and nine Swiss sources all returning one
  Fedlex JavaScript notice page (flagged as duplicate hashes, so their "baseline" is not instrument
  text); it opened `MONITOR BROKEN — source(s) not checked — 2026-12-22` (#1). The repair:
  - **18 sources carry `monitor_url`** beside the citable `url`: EU x8 → Publications Office CELLAR
    English XHTML manifestations (EUR-Lex's WAF returns an empty 202 to automated GETs); Japan x3 →
    the official e-Gov lawdata XML API; Brazil BCB x3 → the normativos JSON API behind the JS viewer;
    UAE CMA decision, UAE Cabinet Decision 111/2022 and Dubai Law 4/2022 → official PDFs (the CMA's
    own, and VARA's rulebook PDFs where uaelegislation.gov.ae returns 403 and dlp.dubai.gov.ae times
    out); DIFC Law 2/2024 → DIFC's own PDF (its page returns 429). Thailand's `url` is now the current
    Royal Gazette PDF (the old `DATA/PDF` path returned 403).
  - **15 sources are declared manual** with the reason in `monitor_note`: nine Swiss Fedlex entries
    (`render: "spa"`; the portal is a JS single-page app and the text is served only from
    date-versioned filestore URLs discovered at runtime), four Hong Kong e-Legislation entries
    (`render: "spa"`; a JS-gated shell — the Cap. 656 URLs were also fixed to the `!en` and
    `!zh-Hant-HK` pages, and both Traditional Chinese URLs corrected to `!zh-Hant-HK` on 2026-12-22),
    and two Singapore AGC statutes (`monitor: "manual"`; they fetch fully from the VPS but
    return a short page to the GitHub Actions runner — two sweeps and a `?ViewType=Pdf` probe).
  - The five Swiss notice-page snapshots written by the first sweep were deleted; issues #1, #2 and
    #3 (the last from the runner probe) were closed 2026-12-22 as superseded. Nothing was ingested.
- **Workflow:** `.github/workflows/watch-sources.yml` runs the sweep monthly (06:00 UTC on the 1st)
  and on demand, commits the advanced baselines and opens a triage issue when a source changed or
  could not be checked. `.github/workflows/verify-integrity.yml` still covers the records only.
- **The watchlist:** 57 sources, all whole-page, **56 of 57 declaring an `expect_contains` anchor**.
  The 57th, `us/statute/genius-act-2025`, declares none, and its `note` records a held version
  rather than an anchor: *held version 2025-07-18; retrieved 2026-07-08*. So that source's
  comparability rests on the retrieval record, not on an anchor. 18 carry `monitor_url`, 15 are
  declared manual, and 13 binary documents are hashed as bytes. A sweep writes state and a change
  opens a triage issue.
- **The crawl layer is not tracked.** `scripts/crawl/` and `scripts/build_sources_from_records.py`
  exist in the working tree but are deliberately not part of this commit. Schema mode needs
  `scripts/crawl/common.py` plus crawl4ai, so a fresh clone runs whole-page mode only — which loses
  nothing today, because no source in this watchlist declares a schema.

## Use

```
python3 scripts/watch_sources.py --selftest    # offline assertions, no network, writes nothing
python3 scripts/watch_sources.py               # LIVE SWEEP — fetches every source and WRITES STATE
python3 scripts/watch_sources.py --tally       # measured whole-page false-alarm rate, read-only
```

## Derived concept builder and matcher (2026-12-23)

`scripts/build_derived.py` rebuilds the concept-tag half of `derived/` from the recorded
`structure.json` files and the domain configuration in `scripts/concepts.py`. It does not re-segment
authoritative text; the existing structural parse with stable `uNNNN` unit IDs is the input. Run:

```bash
python3 scripts/build_derived.py --selftest   # boundary and coverage assertions; writes nothing
python3 scripts/build_derived.py              # rebuild concepts, concept index and docs
python3 scripts/verify_derived.py             # validate the rebuilt derived layer
```

It writes each `concepts.json`, updates the concept-tag record in each
`derived-metadata.yaml`, and regenerates `derived/concept-index.json`, `derived/concept-index.md`
and `docs/concept-vocabulary.md`. Keyword matching is rule-based, case-insensitive and anchored at
word boundaries: ordinary terms match whole words, `*` marks a stem that starts at a word boundary
and may take suffixes, and CJK terms match as substrings. `tagging_method` remains `rule_based`
with `review_status: unreviewed`.

The F1 coverage policy is explicit in `scripts/concepts.py` (Option A, decided 2026-12-23):
`UNTAGGED_LANGUAGES` leaves the 14 canonical records in Arabic, Simplified Chinese, Japanese,
Korean, Thai and Vietnamese intentionally outside concept-index coverage — recorded with
empty tags and excluded from the index (empty tags mean “out of scope”, not missing data).
No claim of whole-corpus concept coverage is made; expanding coverage requires a new documented
policy decision and review. F4 canonical-language indexing is also decided (Option A,
2026-12-23): tags are language-specific and not comparable across versions, and
`CANONICAL_VERSION` keeps the single canonical-language concept index — German for the Swiss
multilingual instruments and English for Hong Kong and Malta. Parallel versions remain in
their records but outside the index, with no propagation; changing the map or propagating
tags requires a new documented decision, alignment evidence and review. After an export
change, copy `data/provisions.jsonl` from a scratch
export as described in “Derived concept checks” below.

## Outside the corpus manifest

`corpus_manifest.json` is the **record** claim: `authoritative/`, `derived/`, `data/`, `schema/` and
the repository's own root files. The monitor is tooling and is deliberately not part of that claim —
`verify_integrity.py` counts files it does not cover and does not fail on them. Keeping tooling
outside the manifest is what allows the records' root hash to keep meaning exactly one thing: that
those record bytes have not changed.

## The integrity gate: how the manifest is regenerated

`verify_integrity.py` fails whenever any covered file's bytes differ from `corpus_manifest.json`.
`gen_corpus_manifest.py` closes that loop:

```
python3 scripts/gen_corpus_manifest.py --check    # report the drift; writes nothing; exit 1 if drifted
python3 scripts/gen_corpus_manifest.py            # update the stale hashes, the root hash and the date
```

It re-hashes **only the paths the manifest already lists** — never adding or dropping one — and refuses
outright if a listed file is missing, because a claim about a file nobody can check is worse than no
claim at all. Files on disk that the claim does not cover are reported and never added automatically.
The root hash is derived exactly as `verify_integrity.py` re-derives it, so the two cannot disagree.

Run it **after** any deliberate change to a covered file: that is the moment the corpus's root hash is
restated. Then run `verify_integrity.py`, or let CI run it, and expect GREEN.

## Derived concept checks (2026-12-23)

`scripts/verify_derived.py` is repository-owned (not vendored) and read-only. It checks the
`unit_id` links across `derived/**/structure.json`, `derived/**/concepts.json`, the canonical-only
`derived/concept-index.json` and `data/provisions.jsonl`. It runs in `validate-corpus.yml` after
`validate_corpus.py` and is outside the corpus manifest.

`scripts/export_hf_dataset.py` was also vendored byte-for-byte from the `provenance-corpus-builder`
skill on 2026-12-23 after fixing its legacy tag alignment (`_align_tags`: explicit `unit_id` lookup,
with ordered normalised-label fallback instead of the old `_key` prefix collapse):

| Repository path | Source path | SHA-256 |
|---|---|---|
| `scripts/export_hf_dataset.py` | `scripts/export_hf_dataset.py` | `777969c157815b5258cc003d940bdea1736f00e3be55a4dc4b7fc3ea2ab980e4` |

Regenerate the flat export after a derived change with
`python3 scripts/export_hf_dataset.py --out <scratch-dir>` and copy only `data/provisions.jsonl`
(and `data/documents.jsonl` if it changed). The script's default README/card is a generic skill
template; the committed repository README is maintained by hand.

## Vendored AKN validation toolchain (2026-12-23)

To make schema and AKN identifier checks runnable from a fresh clone (commit `0474b85` added the
identifiers without the minting tool in the tree), five files were copied byte-for-byte from the
`provenance-corpus-builder` skill on 2026-12-23:

| Repository path | Source path | SHA-256 |
|---|---|---|
| `scripts/akn.py` | `scripts/akn.py` | `45a4ec01fb4d3e87b7ad0bc26b510bce86f7fbe9ab1f6ac2ce444a4cfc14137b` |
| `scripts/validate_corpus.py` | `scripts/validate_corpus.py` | `99ca66ac89451953225a96541eff9527d890e9ffa9cb53ac9d304c24ff08fff3` |
| `scripts/hashing.py` | `scripts/hashing.py` | `255844c6a8dd73c0465f9b9983684be6c5c9737ff7fe71fdaa3d2ba8517047ac` |
| `scripts/requirements.txt` | `scripts/requirements.txt` | `28be99135f82aca29d987ffd50594d7eef948c949f0a515db27a01f278207458` |
| `schema/akn-registry.json` | `schema/akn-registry.json` | `a10d6b6944ec8873d5c5d3f70e7eb94e0c5824a749a9e6c297aac6a5d3160d7f` |

`validate_corpus.py` needs `PyYAML` and `jsonschema` (`python3 -m pip install -r scripts/requirements.txt`).
Run `python3 scripts/validate_corpus.py`, or let `.github/workflows/validate-corpus.yml` run it on
push and pull request. The vendored files must stay byte-identical to the skill copies; if the skill
version changes, update them and this table together. Scripts remain outside the corpus manifest,
as the monitor is; `schema/akn-registry.json` is covered by `corpus_manifest.json` alongside the two
JSON Schemas. At vendoring time the validator returned `RESULT: OK.` (67 authoritative and 67 derived
records; 0 warnings) and `python3 scripts/akn.py --selftest` returned `akn selftest: OK`.

**Fixed 2026-10-15.** The gate had been RED since 5 August: commit `0474b85` ("add Akoma Ntoso
identifiers to the published records") edited **57 `metadata.yaml` files and one JSON Schema**
(`schema/authoritative-metadata.schema.json`, extended by 65 lines to declare the new `akn_*` fields)
and did not regenerate the manifest — so all 58 hashes were stale, and CI failed on every push for ten
weeks. The root hash still reproduced over the manifest's own list, no record text had drifted, and no
generator existed in the tree; hence this one. Regenerated: 58 hashes, root hash
`sha256:70929aa801c732f1480ec34982cadd13eaead2f4b3f94fb3d62861e88733dd31`, file list unchanged,
`verify_integrity.py` → GREEN (356 files, root hash reproduces). An earlier note in this file said all 58
were `metadata.yaml`; one of them was the schema, and the same slip stands in the message of commit
`148b31d`, which cannot be rewritten without rewriting pushed history.
