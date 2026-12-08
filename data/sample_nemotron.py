"""Sample Nemotron-PII (CC BY 4.0, NVIDIA) into dev and test JSONL files."""
import ast
import json
from collections import Counter
from pathlib import Path

from datasets import load_dataset

SEED, SIZE = 42, 1000
OUT = Path(__file__).parent


def parse_spans(raw, text):
    spans = ast.literal_eval(raw) if isinstance(raw, str) else raw
    clean = []
    for s in spans:
        start, end = s["start"], s["end"]
        if not 0 <= start < end <= len(text):
            raise ValueError(f"bad offsets: {s}")
        clean.append({"start": start, "end": end, "label": s["label"],
                      "value": text[start:end]})
    return clean


for split, name in [("train", "dev"), ("test", "test")]:
    rows = load_dataset("nvidia/Nemotron-PII", split=split)
    labels = Counter()
    path = OUT / f"nemotron_{name}.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for r in rows.shuffle(seed=SEED).select(range(SIZE)):
            spans = parse_spans(r["spans"], r["text"])
            labels.update(s["label"] for s in spans)
            f.write(json.dumps({"id": r["uid"], "text": r["text"], "spans": spans,
                                "format": r["document_format"],
                                "locale": r["locale"]}) + "\n")
    print(f"\n{path.name}: {SIZE} records, {len(labels)} labels")
    if name == "dev":
        for label, n in labels.most_common():
            print(f"  {label:30} {n}")
