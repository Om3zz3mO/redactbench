"""Score a redactor.  Usage: python eval/score.py GOLD.jsonl PRED.jsonl

PRED rows need "redacted" (text with [REDACTED:x] markers) or "pred"
([[start, end], ...]). A gold item counts as caught only if fully hidden.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "data"))
from labels import IGNORED, LABEL_GROUP  # noqa: E402

MARKER = re.compile(r"\[REDACTED:\w+\]")


def redacted_spans(text, redacted):
    """Work out which parts of the original text were replaced by markers."""
    pieces = MARKER.split(redacted)
    pattern = "(.+?)".join(re.escape(p) for p in pieces)
    match = re.fullmatch(pattern, text, re.DOTALL)
    if not match:
        raise ValueError("cannot align redacted text with the original")
    return [match.span(i) for i in range(1, len(pieces))]


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]


def score(gold_rows, pred_rows):
    if len(gold_rows) != len(pred_rows):
        raise ValueError("gold and prediction files differ in length")
    total, caught = Counter(), Counter()
    good = bad = docs = leaked = 0
    # match by line, not by id: ids are not guaranteed to be unique
    for row, p in zip(gold_rows, pred_rows):
        if p["id"] != row["id"]:
            raise ValueError("gold and prediction files are in a different order")
        text = row["text"]
        spans = p["pred"] if "pred" in p else redacted_spans(text, p["redacted"])
        hidden = {i for s, e in spans for i in range(s, e)}
        scored, ignored, leak = [], [], False
        for g in row["spans"]:
            where = (g["start"], g["end"])
            if g["label"] in IGNORED:
                ignored.append(where)
                continue
            group = LABEL_GROUP[g["label"]]
            scored.append(where)
            total[group] += 1
            if all(i in hidden or text[i].isspace() for i in range(*where)):
                caught[group] += 1
            else:
                leak = True
        docs += bool(scored)
        leaked += leak
        for s in spans:
            if any(overlaps(s, g) for g in scored):
                good += 1
            elif not any(overlaps(s, g) for g in ignored):
                bad += 1
    return total, caught, good, bad, docs, leaked


def percentile(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(q * len(values)))]


def main():
    gold, pred = load(sys.argv[1]), load(sys.argv[2])
    total, caught, good, bad, docs, leaked = score(gold, pred)
    print(f"{'group':15}{'items':>7}{'recall':>9}")
    for group, n in total.most_common():
        print(f"{group:15}{n:7}{caught[group] / n:9.1%}")
    recall = sum(caught.values()) / max(1, sum(total.values()))
    precision = good / max(1, good + bad)
    f2 = 5 * precision * recall / max(1e-9, 4 * precision + recall)
    print(f"\nrecall {recall:.1%}  precision {precision:.1%}  F2 {f2:.1%}")
    print(f"false hits {bad}")
    print(f"documents with a leak {leaked}/{docs}")
    times = [r["micros"] for r in pred if "micros" in r]
    if times:
        print(f"latency p50 {percentile(times, .5):.0f} us  p99 {percentile(times, .99):.0f} us")


if __name__ == "__main__":
    main()