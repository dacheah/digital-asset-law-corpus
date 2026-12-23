#!/usr/bin/env python3
"""Read-only checks for the derived concept layer and its flat export.

Verifies:
  * every structure.json unit has a unique, sequential uNNNN unit_id;
  * every concepts.json tag has a unit_id matching a structure unit's id and label,
    with valid vocabulary, non-empty concepts and document_concepts equal to the union;
  * exactly one canonical concept file exists per corpus ID, with matching flags;
  * derived/concept-index.json contains canonical entries only, keyed by version_id
    and unit_id, and its counts equal its entries;
  * data/provisions.jsonl has one row per structure unit, carries unit_id, and its
    concepts equal that exact unit's tag row (or [] when untagged).
"""
import collections
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DER = os.path.join(ROOT, "derived")
PROVISIONS = os.path.join(ROOT, "data", "provisions.jsonl")
INDEX = os.path.join(DER, "concept-index.json")


def main():
    errors = []
    concept_files = sorted(glob.glob(os.path.join(DER, "**", "concepts.json"), recursive=True))
    structures = {}
    concepts_by_key = {}
    canon_by_cid = collections.defaultdict(list)
    vocab = None
    total_tags = 0

    for cf in concept_files:
        sdir = os.path.dirname(cf)
        sf = os.path.join(sdir, "structure.json")
        if not os.path.exists(sf):
            errors.append(f"missing structure for {cf}")
            continue
        s = json.load(open(sf, encoding="utf-8"))
        c = json.load(open(cf, encoding="utf-8"))
        cid, ver = c["corpus_id"], str(c["version_id"])
        key = (cid, ver)
        if key in concepts_by_key:
            errors.append(f"duplicate concept file for {key}")
        concepts_by_key[key] = c
        structures[key] = s
        if c.get("tagging_method") not in ("rule_based", "curated", "model", "human", "hybrid"):
            errors.append(f"{key}: unknown tagging_method {c.get('tagging_method')!r}")
        if vocab is None:
            vocab = list(c.get("concept_vocabulary", []))
        elif list(c.get("concept_vocabulary", [])) != vocab:
            errors.append(f"{key}: concept_vocabulary differs from first record")
        units = s.get("units", [])
        if len(units) != s.get("unit_count"):
            errors.append(f"{key}: structure unit_count {s.get('unit_count')} != {len(units)}")
        uids = [u.get("unit_id") for u in units]
        if any(u is None for u in uids):
            errors.append(f"{key}: structure unit without unit_id")
        if len(set(uids)) != len(uids):
            errors.append(f"{key}: duplicate structure unit_id")
        expected = [f"u{i:04d}" for i in range(1, len(units) + 1)]
        if uids != expected:
            errors.append(f"{key}: structure unit_ids are not sequential u0001..u{len(units):04d}")
        by_uid = {u.get("unit_id"): u for u in units}
        tag_uids = []
        union = set()
        for t in c.get("tags", []):
            total_tags += 1
            uid = t.get("unit_id")
            tag_uids.append(uid)
            if not uid or uid not in by_uid:
                errors.append(f"{key}: tag references missing/unknown unit_id {uid!r}")
                continue
            if t.get("unit") != by_uid[uid].get("label"):
                errors.append(f"{key}: tag {uid} label does not match structure label")
            cs = t.get("concepts", [])
            if not cs:
                errors.append(f"{key}: tag {uid} has empty concepts")
            for concept in cs:
                if vocab is None or concept not in vocab:
                    errors.append(f"{key}: tag {uid} has unknown concept {concept!r}")
                union.add(concept)
        if len(set(tag_uids)) != len(tag_uids):
            errors.append(f"{key}: duplicate tag unit_id")
        if sorted(union) != sorted(c.get("document_concepts", [])):
            errors.append(f"{key}: document_concepts != union of tag concepts")
        if c.get("is_canonical_for_concepts") is True:
            canon_by_cid[cid].append((ver, key))
        elif c.get("is_canonical_for_concepts") is not False:
            errors.append(f"{key}: is_canonical_for_concepts is not boolean")

    for cid, entries in sorted(canon_by_cid.items()):
        if len(entries) != 1:
            errors.append(f"{cid}: expected exactly one canonical concept file, found {len(entries)}")
            continue
        canon_ver, key = entries[0]
        c = concepts_by_key[key]
        if str(c.get("canonical_version_id")) != canon_ver:
            errors.append(f"{cid}: canonical_version_id {c.get('canonical_version_id')!r} != {canon_ver!r}")

    if len(concept_files) != 67:
        errors.append(f"expected 67 concept files, found {len(concept_files)}")
    if len(canon_by_cid) != 48:
        errors.append(f"expected 48 canonical corpus IDs, found {len(canon_by_cid)}")

    # Index must be exactly the canonical files, no non-canonical or unkeyed entries.
    if not os.path.exists(INDEX):
        errors.append("derived/concept-index.json missing")
    else:
        idx = json.load(open(INDEX, encoding="utf-8"))
        idx_content = idx.get("index", {})
        idx_counts = idx.get("concepts", {})
        expected = {c: [] for c in sorted(vocab or [])}
        for cid in sorted(canon_by_cid):
            ver, key = canon_by_cid[cid][0]
            units = {u.get("unit_id"): u for u in structures[key].get("units", []) if u.get("unit_id")}
            for t in concepts_by_key[key].get("tags", []):
                uid = t.get("unit_id")
                if not uid or uid not in units:
                    continue
                for concept in t.get("concepts", []):
                    if concept not in expected:
                        errors.append(f"index: concept {concept!r} not in vocabulary")
                        continue
                    expected[concept].append({"corpus_id": cid, "version_id": ver,
                                              "unit_id": uid, "unit": units[uid]["label"]})
        if set(idx_content) != set(expected):
            errors.append(f"index: concept keys differ from vocabulary ({sorted(set(idx_content) ^ set(expected))})")
        for concept in sorted(expected):
            got = idx_content.get(concept, [])
            if got != expected[concept]:
                errors.append(f"index: {concept} entries differ from canonical concept files "
                              f"(got {len(got)}, expected {len(expected[concept])})")
            if idx_counts.get(concept) != len(expected[concept]):
                errors.append(f"index: {concept} count {idx_counts.get(concept)} != {len(expected[concept])}")
            for e in got:
                if not all(k in e for k in ("corpus_id", "version_id", "unit_id", "unit")):
                    errors.append(f"index: {concept} entry missing version_id/unit_id/unit")
                    break
                key = (e["corpus_id"], str(e["version_id"]))
                c = concepts_by_key.get(key)
                if not c or not c.get("is_canonical_for_concepts"):
                    errors.append(f"index: non-canonical entry in {concept}: {key}")
                    break
        if set(idx_content) == set(expected):
            if idx_counts != {c: len(v) for c, v in expected.items()}:
                errors.append("index: top-level counts differ from expected canonical counts")

    # Provision export must use the exact unit_id tag mapping.
    if not os.path.exists(PROVISIONS):
        errors.append("data/provisions.jsonl missing")
    else:
        rows = [json.loads(line) for line in open(PROVISIONS, encoding="utf-8")]
        seen = set()
        expected_rows = sum(len(s.get("units", [])) for s in structures.values())
        if len(rows) != expected_rows:
            errors.append(f"provisions: {len(rows)} rows != {expected_rows} structure units")
        for r in rows:
            key = (r.get("corpus_id"), str(r.get("version_id")))
            uid = r.get("unit_id")
            if not uid:
                errors.append(f"provisions: row missing unit_id in {key}")
                continue
            uk = (key[0], key[1], uid)
            if uk in seen:
                errors.append(f"provisions: duplicate row {uk}")
                continue
            seen.add(uk)
            s = structures.get(key)
            if not s:
                errors.append(f"provisions: row for unknown record {key}")
                continue
            units = {u.get("unit_id"): u for u in s.get("units", []) if u.get("unit_id")}
            u = units.get(uid)
            if not u:
                errors.append(f"provisions: unknown unit_id {uk}")
                continue
            if r.get("unit_label") != u.get("label") or r.get("unit_number") != u.get("number"):
                errors.append(f"provisions: label/number mismatch for {uk}")
            tags = {t.get("unit_id"): t.get("concepts", []) for t in concepts_by_key[key].get("tags", []) if t.get("unit_id")}
            want = tags.get(uid, [])
            if r.get("concepts", []) != want:
                errors.append(f"provisions: concepts mismatch for {uk}")
        for key, s in structures.items():
            for u in s.get("units", []):
                uid = u.get("unit_id")
                if uid is None:
                    continue
                if (key[0], key[1], uid) not in seen:
                    errors.append(f"provisions: missing row for {key + (uid,)}")

    if errors:
        print(f"Derived verification: FAILED ({len(errors)} error(s))")
        for e in errors[:50]:
            print("  FAIL", e)
        if len(errors) > 50:
            print(f"  ... and {len(errors) - 50} more")
        return 1
    print(f"Derived verification: OK ({len(concept_files)} concept files, {len(canon_by_cid)} canonical, "
          f"{total_tags} tag rows, {len(rows)} provision rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
