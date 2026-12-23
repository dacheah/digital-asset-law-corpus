# Digital-Asset Law Corpus

A neutral, **provenance-first**, machine-readable record of **digital-asset market-structure and
prudential law** across many jurisdictions. Every authoritative text carries its official source,
retrieval date, official citation, issuing body, instrument type, jurisdiction, language, an
authoritative-status flag, and a SHA-256 content hash; every change is a new dated version; and
nothing generated is ever presented as authoritative.

> **Not legal or compliance advice.** The corpus records what each instrument provides; it takes no
> policy position and no position on any live matter, institution, or enforcement action. The
> authoritative text of each instrument is the official original in its authentic language;
> translations and concept tags are unofficial and derived. Always confirm against the cited official
> source for anything legally operative.

## What's here

**57 authoritative instruments across 21 jurisdictions** (67 dated authoritative records, with superseded
versions retained), in their authentic enacting languages
(Arabic, Chinese (Simplified & Traditional), English, French, German, Indonesian, Italian, Japanese,
Korean, Maltese, Portuguese, Spanish, Thai, Turkish, Vietnamese). Parallel authentic-language texts
(e.g. Switzerland de/fr/it, Hong Kong en/zh-Hant) are recorded as separate records under one instrument.

This public release contains only records whose reuse terms are confirmed clean (statutory
non-copyright, government public-domain, or an explicit open/attribution licence). A further 13
records whose terms are still to be confirmed are held back pending confirmation — see LICENSE and NOTICE.

## Concept coverage

Concept tags cover 53 of 67 derived records; the canonical-only concept index covers 34 of the 48 canonical records. Under the **F1 coverage policy (Option A, decided 2026-12-23)**, the 14 canonical records in Arabic, Simplified Chinese, Japanese, Korean, Thai and Vietnamese are intentionally outside concept-index coverage: their `concepts.json` files contain no tags, and they do not appear in `derived/concept-index.*`. No claim of whole-corpus concept coverage is made; expanding coverage requires a new documented policy decision and review. See [docs/concept-vocabulary.md](docs/concept-vocabulary.md) for the excluded records, matching method and limitations.

**F4 canonical-language policy (Option A, decided 2026-12-23).** Concept tags are language-specific: they describe keyword matches in one recorded language version and are not comparable across languages. The concept index remains canonical-language-only — German for the three Swiss multilingual instruments, English for the two Hong Kong instruments and the Maltese VFAA. Parallel French, Italian, Traditional Chinese and Maltese versions remain in their record files and may carry their own keyword tags, but are excluded from the canonical index; tags are not propagated between versions. See [docs/concept-vocabulary.md](docs/concept-vocabulary.md) for the canonical-language list.

## Layout

```
authoritative/<corpus_id>/<version>/
    metadata.yaml     provenance: source, citation, jurisdiction, language, dates,
                      authoritative-status, licence, SHA-256 hashes, verification block
    text.txt          the authoritative text, in its authentic language
    original.*        the byte-exact official source file (PDF/XML/JSON) — the integrity anchor
derived/<corpus_id>/<version>/
    structure.json    structural parse (parts / articles / sections; units carry stable unit_id uNNNN)
    concepts.json     neutral concept tags (an unreviewed rule-based word-boundary keyword pass — clearly labelled), keyed by unit_id
    derived-metadata.yaml
derived/concept-index.json   canonical-only concept → provision index (version_id + unit_id)
derived/concept-index.md     rendered canonical-only concept index
docs/concept-vocabulary.md   concept definitions, matching method and coverage notes
schema/               JSON Schema for the authoritative metadata, plus the AKN naming registry
data/                 flat exports: documents.jsonl (one row per record) + provisions.jsonl (one row per unit, keyed by unit_id)
corpus_manifest.json  SHA-256 of the covered record claim (authoritative/, derived/, data/, schema/ and root files) + a single root hash
verify_integrity.py   offline, read-only integrity check against the manifest
```

The **wall** is deliberate: `authoritative/` holds only official texts and their provenance;
everything generated (structure, concept tags) lives in `derived/`, separately and clearly labelled.

## Verify integrity

```bash
python3 verify_integrity.py          # recomputes every hash against corpus_manifest.json
python3 -m pip install -r scripts/requirements.txt
python3 scripts/validate_corpus.py   # schema, path identity, hashes, derived traces, AKN identifiers
python3 scripts/verify_derived.py    # unit IDs, canonical-only concept index, provision tag attribution
python3 scripts/build_derived.py --selftest   # matcher boundary/coverage checks, no writes
```

`verify_integrity.py` is dependency-free and fully offline; GREEN means every covered file matches
its recorded SHA-256 and the root hash reproduces; changing a single byte turns it RED.

`validate_corpus.py` needs `PyYAML` and `jsonschema`. It validates the authoritative and derived
metadata against the schemas, checks file and text hashes, path identity and derived traces, and
re-mints every Akoma Ntoso identifier from `schema/akn-registry.json` to catch hand-edited or stale
`akn_uri` / `akn_expression_uri` values. `verify_derived.py` additionally checks that every structural
unit carries a stable `unit_id`, that concept tags and `data/provisions.jsonl` are keyed by that ID,
and that `derived/concept-index.json` contains canonical versions only. `.github/workflows/validate-corpus.yml`
runs both on every push and pull request.

## Two-layer licensing (read LICENSE + NOTICE)

- **Derived / compilation layer** (structure, concept tags, arrangement, schema) — **CC BY 4.0**.
- **Source texts** (`text.txt`, `original.*`) — **not relicensed**; each official instrument keeps its
  own terms, recorded per record in `metadata.yaml` and summarised in NOTICE.

## Provenance guarantees (and their limits)

- **Fidelity** — every text is verified against its official source (completeness deltas; cross-source
  or independent-OCR corroboration where a second official rendering exists).
- **Integrity** — every text re-hashes to its recorded SHA-256; the manifest carries a root hash.
- **Datedness** — each record is a dated version; supersessions are explicit.

What this corpus does **not** claim: it is not a consolidation service, not exhaustive, and the concept
tags are an unreviewed pass (expect occasional over/under-tagging). Treat it as citation-grounded input,
not as the last word.

## Repository, releases & citation

- **Canonical repository:** https://github.com/dacheah/digital-asset-law-corpus
- **Versioned releases:** https://github.com/dacheah/digital-asset-law-corpus/releases (current: `v1.2.0`)
- **Cite this corpus:** machine-readable metadata is in [CITATION.cff](CITATION.cff).

Each release is a dated, self-contained snapshot with its own `corpus_manifest.json` root
hash; verify any copy offline with `python3 verify_integrity.py` before relying on it.
