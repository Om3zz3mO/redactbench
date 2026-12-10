"""Show what was missed, by label.

Usage: python eval/misses.py GOLD PRED [group,group,...]
PRED may hold "pred" spans or "redacted" text. Groups are those in data/labels.py.
Use dev data only.
"""
import sys
from collections import Counter, defaultdict

from score import IGNORED, LABEL_GROUP, load, redacted_spans

gold, pred = load(sys.argv[1]), load(sys.argv[2])
groups = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None

total, missed, examples = Counter(), Counter(), defaultdict(list)
for row, p in zip(gold, pred, strict=True):
    text = row["text"]
    spans = p["pred"] if "pred" in p else redacted_spans(text, p["redacted"])
    hidden = {i for s, e in spans for i in range(s, e)}
    for g in row["spans"]:
        label, s, e = g["label"], g["start"], g["end"]
        if label in IGNORED or (groups and LABEL_GROUP[label] not in groups):
            continue
        total[label] += 1
        if all(i in hidden or text[i].isspace() for i in range(s, e)):
            continue
        missed[label] += 1
        if len(examples[label]) < 4:
            examples[label].append(f"{text[max(0, s - 45):s]}>>{text[s:e]}<<{text[e:e + 12]}")

for label, n in missed.most_common(12):
    print(f"\n{label}: {n} missed of {total[label]}")
    for ex in examples[label]:
        print("  ", repr(ex))