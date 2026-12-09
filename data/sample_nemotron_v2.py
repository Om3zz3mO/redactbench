"""Draw the v2 test set: 1,000 records never used before.

It reads nothing but ids and prints no record text, so the set stays unseen.
Excluded: every id in the v1 dev and v1 test files (they have been looked at).
Run once. The hash it writes is committed, and a test checks it later.
"""
import hashlib
import json
import random
from pathlib import Path

DATA = Path(__file__).parent
SEED, SIZE = 2026, 1000


def used_ids(*names):
    ids = set()
    for name in names:
        with (DATA / name).open(encoding="utf-8") as f:
            ids.update(json.loads(line)["id"] for line in f)
    return ids


def pick(uids, exclude, seed=SEED, size=SIZE):
    """Choose `size` unique ids that are not excluded, the same way every time."""
    pool = sorted(set(uids) - exclude)
    return set(random.Random(seed).sample(pool, size))


if __name__ == "__main__":
    import ast

    from datasets import load_dataset

    exclude = used_ids("nemotron_dev.jsonl", "nemotron_test.jsonl")
    rows = load_dataset("nvidia/Nemotron-PII", split="test")
    chosen = pick(rows["uid"], exclude)
    out = DATA / "nemotron_test_v2.jsonl"
    seen = set()
    with out.open("w", encoding="utf-8") as f:
        for r in rows:
            if r["uid"] not in chosen or r["uid"] in seen:
                continue
            seen.add(r["uid"])
            spans = [{"start": s["start"], "end": s["end"], "label": s["label"],
                      "value": r["text"][s["start"]:s["end"]]}
                     for s in (ast.literal_eval(r["spans"]) if isinstance(r["spans"], str)
                               else r["spans"])]
            f.write(json.dumps({"id": r["uid"], "text": r["text"], "spans": spans,
                                "format": r["document_format"], "locale": r["locale"]}) + "\n")
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    (DATA / "nemotron_test_v2.sha256").write_text(digest + "\n")
    print(f"wrote {len(seen)} records, sha256 {digest[:12]}...")
