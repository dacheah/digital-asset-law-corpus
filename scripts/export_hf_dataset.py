#!/usr/bin/env python3
"""
export_hf_dataset.py -- export the corpus into a Hugging Face-ready dataset.

Produces (default: ./hf-dataset/):
  data/documents.jsonl    one row per authoritative instrument version (full text + provenance)
  data/provisions.jsonl   one row per structural provision (article/section) + neutral concept tags
  README.md               the HF dataset card (YAML frontmatter + body), auto-synced to the data

Then publish in one command (needs `pip install huggingface_hub` and `huggingface-cli login`):
  huggingface-cli upload OWNER/REPO ./hf-dataset . --repo-type dataset
Or pass --push OWNER/REPO to this script to upload directly.

Reads only the OPEN layers (authoritative text + derived tags). Nothing proprietary is exported.
"""
import os, sys, json, glob, shutil, yaml, argparse, datetime, re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTH = os.path.join(REPO, "authoritative")
DER  = os.path.join(REPO, "derived")

DOC_FIELDS = ["corpus_id","version_id","title","short_title","jurisdiction","document_type",
    "official_citation","authentic_languages","language","adoption_date","entry_into_force_date",
    "source_url","source_publisher","source_is_official","authoritative_status","text_fidelity",
    "content_hash","original_sha256","text_sha256","license","rights_note","provenance_note"]

def load_meta():
    metas = {}
    for mp in glob.glob(os.path.join(AUTH, "**", "metadata.yaml"), recursive=True):
        m = yaml.safe_load(open(mp, encoding="utf-8"))
        if m.get("authoritative_status") == "authoritative_missing":
            continue
        metas[(m["corpus_id"], str(m["version_id"]))] = (m, os.path.dirname(mp))
    return metas

def build_documents(metas):
    rows = []
    for (cid, ver), (m, d) in sorted(metas.items()):
        tpath = os.path.join(d, "text.txt")
        text = open(tpath, encoding="utf-8").read() if os.path.exists(tpath) else None
        row = {k: m.get(k) for k in DOC_FIELDS}
        row["text"] = text
        row["n_chars"] = len(text) if text else 0
        rows.append(row)
    return rows

def _label_key(label):
    """Normalise a legacy label for fallback matching without collapsing numbered labels."""
    if not label:
        return ""
    s = str(label).strip().lower()
    s = re.sub(r"^(?:article|art\.?|paragraph|para\.?|section|principle|guideline|\u00a7)(?:\s+|(?=\d))", "", s)
    s = re.sub(r"\s+", " ", s).strip(" .:")
    return s

def _align_tags(units, tags):
    """Return {unit_index: concepts}.

    Prefer explicit stable unit_id on both structure units and concept tags. Legacy corpora
    without unit_id fall back to ordered normalised-label matching, preserving numbered labels
    such as Provision 4 / Part 2 and skipping untagged units instead of collapsing them.
    """
    if tags and any(t.get("unit_id") for t in tags):
        if not all(t.get("unit_id") for t in tags) or not all(u.get("unit_id") for u in units):
            raise ValueError("mixed unit_id presence between structure units and concept tags")
        by_uid = {u["unit_id"]: i for i, u in enumerate(units)}
        if len(by_uid) != len(units):
            raise ValueError("duplicate unit_id in structure units")
        result = {}
        for t in tags:
            uid = t["unit_id"]
            if uid not in by_uid:
                raise ValueError(f"tag references unknown unit_id {uid!r}")
            idx = by_uid[uid]
            if idx in result:
                raise ValueError(f"duplicate tag for unit_id {uid!r}")
            result[idx] = t["concepts"]
        return result
    labels = [_label_key(u.get("label")) for u in units]
    result = {}
    pos = 0
    for t in tags:
        want = _label_key(t.get("unit"))
        j = pos
        while j < len(labels) and labels[j] != want:
            j += 1
        if j == len(labels):
            # Last resort for legacy/curated tags not in structural order.
            candidates = [k for k, lab in enumerate(labels) if lab == want and k not in result]
            if not candidates:
                continue
            j = candidates[0]
        result[j] = t["concepts"]
        pos = j + 1
    return result

def build_provisions(metas):
    rows = []
    for (cid, ver), (m, _d) in sorted(metas.items()):
        sdir = os.path.join(DER, cid, ver)
        sp, cp = os.path.join(sdir, "structure.json"), os.path.join(sdir, "concepts.json")
        if not os.path.exists(sp):
            continue
        units = json.load(open(sp, encoding="utf-8")).get("units", [])
        tags = []
        if os.path.exists(cp):
            tags = json.load(open(cp, encoding="utf-8")).get("tags", [])
        by_index = _align_tags(units, tags)
        for idx, u in enumerate(units):
            rows.append({
                "corpus_id": cid, "version_id": ver, "unit_id": u.get("unit_id"),
                "short_title": m.get("short_title", cid), "jurisdiction": m.get("jurisdiction"),
                "document_type": m.get("document_type"), "language": m.get("language"),
                "unit_label": u.get("label"), "unit_number": u.get("number"),
                "text": u.get("text"), "concepts": by_index.get(idx, []),
                "source_text_sha256": m.get("text_sha256"), "source_url": m.get("source_url"),
                "text_fidelity": m.get("text_fidelity")})
    return rows

def write_jsonl(path, rows):
    # newline="\n" is REQUIRED. Without it, Python text mode on Windows rewrites every \n as
    # \r\n, so each export produced CRLF files that differed from the repo's LF blobs in line
    # endings only — leaving hf-dataset/ permanently "modified" with an empty diff, and shipping
    # non-standard CRLF JSONL to Hugging Face. .gitattributes (* text=auto eol=lf) cannot help:
    # it governs checkout, not what a script writes.
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def card(docs, provs, repo_id):
    langs = sorted({d.get("language") for d in docs if d.get("language")})
    verified = sum(1 for d in docs if d.get("text_fidelity") == "extracted_verified")
    n_tags = sum(len(p["concepts"]) for p in provs)
    today = datetime.date.today().isoformat()
    fm = []
    fm.append("---")
    fm.append("pretty_name: MY CORPUS")
    fm.append("license: other")
    fm.append("license_name: mixed-provenance")
    fm.append("license_link: https://github.com/OWNER/REPO/blob/main/docs/design/04-licensing-policy.md")
    fm.append("language:")
    for l in langs: fm.append("- " + l)
    fm.append("tags:")
    for t in ["legal","law","provenance","legal-nlp","rag"]:
        fm.append("- " + t)
    fm.append("task_categories:")
    fm.append("- text-retrieval")
    fm.append("- text-classification")
    fm.append("size_categories:")
    fm.append("- n<1K")
    fm.append("annotations_creators:")
    fm.append("- machine-generated")
    fm.append("configs:")
    fm.append("- config_name: documents")
    fm.append("  data_files: data/documents.jsonl")
    fm.append("- config_name: provisions")
    fm.append("  data_files: data/provisions.jsonl")
    fm.append("---")

    # instrument table
    tbl = ["| Instrument | Jurisdiction | Adopted | Fidelity |", "|---|---|---|---|"]
    for d in docs:
        tbl.append("| " + str(d.get("short_title") or d.get("title")) + " | " + str(d.get("jurisdiction"))
                   + " | " + str(d.get("adoption_date") or "") + " | `" + str(d.get("text_fidelity")) + "` |")

    b = []
    b.append("# MY CORPUS")
    b.append("")
    b.append("A neutral, **provenance-first**, machine-readable record of international and national space law. "
             "Every record carries its official source, retrieval date, citation, language, an authoritative-status "
             "flag, and a SHA-256 content hash; texts are verified against official sources.")
    b.append("")
    b.append("- **Source of truth / build history:** https://github.com/OWNER/REPO")
    b.append("- **Archived & citable:** concept DOI [10.5281/zenodo.21185483](https://doi.org/10.5281/zenodo.21185483) (resolves to the latest Zenodo-archived GitHub release)")
    b.append("- **Human-browsable site:** https://OWNER.github.io/REPO/")
    b.append("- **" + str(len(docs)) + "** instruments (" + str(verified) + " verified against official sources) · **"
             + str(len(provs)) + "** provisions · **" + str(n_tags) + "** neutral concept tags")
    b.append("")
    b.append("## Why this dataset is different")
    b.append("")
    b.append("Most legal datasets are scraped text with no sourcing. Here **every row is traceable**: the "
             "authoritative text is stored in its authentic language with a content hash and a fidelity flag, and "
             "anything generated (concept tags, structure) is kept in a separate, clearly-labelled layer. That makes "
             "it low-risk input for retrieval-augmented generation and citation-grounded legal NLP.")
    b.append("")
    b.append("## Configs")
    b.append("")
    b.append("**`documents`** — one row per instrument version: the full authoritative `text` plus provenance "
             "(`source_url`, `official_citation`, `authoritative_status`, `text_fidelity`, `content_hash`, `license`, "
             "`rights_note`, `provenance_note`, dates, jurisdiction, language).")
    b.append("")
    b.append("**`provisions`** — one row per structural unit (article / section / principle / guideline): the unit "
             "`text`, its neutral `concepts` (a model pass, unreviewed), and a link back to the source instrument's "
             "text hash and URL. Ideal as pre-chunked, concept-labelled context for RAG.")
    b.append("")
    b.append("```python")
    b.append("from datasets import load_dataset")
    b.append('docs = load_dataset("' + repo_id + '", "documents")')
    b.append('prov = load_dataset("' + repo_id + '", "provisions")')
    b.append("```")
    b.append("")
    b.append("## Contents")
    b.append("")
    b.extend(tbl)
    b.append("")
    b.append("## Licensing")
    b.append("")
    b.append("**Mixed, and recorded per record.** The compilation, structure, and concept tags (the derived layer) "
             "are **CC BY 4.0**. **Source texts are not relicensed** — each keeps its own terms (e.g. UN-materials "
             "terms; public-domain government works), recorded in every row's `license` / `rights_note`. See the "
             "[licensing policy](https://github.com/OWNER/REPO/blob/main/docs/design/04-licensing-policy.md).")
    b.append("")
    b.append("## Disclaimer")
    b.append("")
    b.append("This is a **reference record, not legal advice**. The authoritative text of each instrument is the "
             "original in its authentic language; **translations and concept tags are unofficial and derived** "
             "(the concept tags are an unreviewed model pass — expect occasional over/under-tagging). Always confirm "
             "against the cited official source for anything legally operative.")
    b.append("")
    b.append("## Citation")
    b.append("")
    b.append("```")
    b.append("MY CORPUS (AUTHOR NAME). https://github.com/OWNER/REPO")
    b.append("```")
    b.append("")
    b.append("_Dataset generated from the repository by `scripts/export_hf_dataset.py` on " + today + " — do not edit by hand._")
    return "\n".join(fm) + "\n\n" + "\n".join(b) + "\n"

def missing_structures(metas):
    """Records that WILL export with zero provisions because their derived structure is absent.

    build_provisions() silently `continue`s past any record with no derived/<cid>/<ver>/structure.json.
    That is how a freshly-ingested record ships to Hugging Face with full text but NO provisions and
    no warning — the derived layer having gone stale relative to authoritative/. It has already
    happened this session to the ITLOS order (Deep) and Compilation 62 (Origin). Returns the list so
    export can refuse rather than publish an incomplete dataset.
    """
    miss = []
    for (cid, ver), (m, _d) in sorted(metas.items()):
        # A record with no authentic text has no provisions to build — restricted_withheld and
        # authoritative_missing legitimately have no structure. Requiring one would false-flag them
        # (caught testing Origin's restricted FATF record). Only text-bearing records need a structure.
        if m.get("authoritative_status") in ("authoritative_missing", "restricted_withheld"):
            continue
        if not m.get("text_sha256"):
            continue
        if not os.path.exists(os.path.join(DER, cid, ver, "structure.json")):
            miss.append((cid, ver))
    return miss


def copy_license(out):
    """Ship the repo LICENSE alongside the dataset.

    The Hub renders a LICENSE file next to the card, and an empty or absent one quietly undercuts the
    card's licensing section. The repo LICENSE is the right file to ship: it opens with a scope preamble
    stating it governs ONLY this corpus's own contributions (derived layer, schema, scripts, docs) and
    expressly does NOT relicense any source text. Copying it on every export stops the published dataset
    and the repository drifting apart.

    This deliberately does NOT touch the card's `license: other` / `license_name: mixed-provenance`
    frontmatter. The dataset genuinely is mixed, and asserting CC BY over UN and government source texts
    would claim rights we do not hold. The file and the frontmatter say different, complementary things.
    """
    src = os.path.join(REPO, "LICENSE")
    if not os.path.exists(src):
        print("WARNING: no LICENSE at the repo root — the dataset would ship without one.")
        return False
    body = open(src, encoding="utf-8", errors="replace").read(4000).upper()
    if "ALL RIGHTS RESERVED" in body or "PROPRIETARY" in body:
        # Publishing an all-rights-reserved licence beside an openly-published dataset is almost
        # always a mistake - it usually means the build engine's own licence has been picked up
        # instead of the corpus's. Refuse rather than ship a contradiction.
        print("REFUSING to copy LICENSE: it looks PROPRIETARY / all-rights-reserved, which "
              "contradicts publishing an open dataset. Point the corpus root at its own licence "
              "(the terms covering YOUR contributions), or remove the file deliberately.")
        return False
    shutil.copyfile(src, os.path.join(out, "LICENSE"))
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(REPO, "hf-dataset"))
    ap.add_argument("--repo-id", default="OWNER/REPO")
    ap.add_argument("--push", metavar="REPO_ID", help="upload to this HF dataset repo (needs huggingface_hub + login)")
    ap.add_argument("--allow-incomplete", action="store_true",
                    help="export even if some records have no derived structure (NOT for publishing)")
    args = ap.parse_args()

    metas = load_meta()

    # FAIL CLOSED before writing anything. A publish tool must never quietly ship a corpus that is
    # less complete than it looks. Run build_derived.py and commit its output, then re-export.
    miss = missing_structures(metas)
    if miss and not args.allow_incomplete:
        print("REFUSING to export — %d record(s) have no derived structure and would ship with "
              "ZERO provisions:" % len(miss))
        for cid, ver in miss:
            print("  - %s / %s" % (cid, ver))
        print("The derived layer is stale. Run:  python3 scripts/build_derived.py   then commit "
              "derived/ and re-export. (Override with --allow-incomplete for a local preview only.)")
        return 1

    docs, provs = build_documents(metas), build_provisions(metas)
    os.makedirs(os.path.join(args.out, "data"), exist_ok=True)
    write_jsonl(os.path.join(args.out, "data", "documents.jsonl"), docs)
    write_jsonl(os.path.join(args.out, "data", "provisions.jsonl"), provs)
    with open(os.path.join(args.out, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(card(docs, provs, args.push or args.repo_id))
    lic = copy_license(args.out)
    print("Exported %d documents, %d provisions%s -> %s"
          % (len(docs), len(provs), " + LICENSE" if lic else " (NO LICENSE)", args.out))
    # HF renamed the CLI: the command is `hf` (huggingface-cli is deprecated).
    print("Publish:  hf upload %s %s . --repo-type dataset" % (args.repo_id, args.out))

    if args.push:
        from huggingface_hub import HfApi
        HfApi().upload_folder(folder_path=args.out, repo_id=args.push, repo_type="dataset")
        print("Pushed to https://huggingface.co/datasets/%s" % args.push)

if __name__ == "__main__":
    sys.exit(main())
