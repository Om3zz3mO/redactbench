"""List what the redactor hid that was not sensitive, grouped by marker.

Usage: python eval/false_hits.py GOLD.jsonl GO_OUTPUT.jsonl
"""
import re
import sys
from collections import Counter, defaultdict

from score import IGNORED, load, overlaps

MARKER = re.compile(r"\[REDACTED:(\w+)\]")


def marked_spans(text, redacted):
    """Return [(start, end, kind)] for every marker in the redacted text."""
    parts = MARKER.split(redacted)  # text, kind, text, kind, ..., text
    pattern = "(.+?)".join(re.escape(p) for p in parts[0::2])
    match = re.fullmatch(pattern, text, re.DOTALL)
    if not match:
        return []
    kinds = parts[1::2]
    return [(*match.span(i + 1), kinds[i]) for i in range(len(kinds))]


def main():
    count, examples = Counter(), defaultdict(list)
    for row, out in zip(load(sys.argv[1]), load(sys.argv[2]), strict=True):
        text = row["text"]
        scored = [(g["start"], g["end"]) for g in row["spans"] if g["label"] not in IGNORED]
        ignored = [(g["start"], g["end"]) for g in row["spans"] if g["label"] in IGNORED]
        for s, e, kind in marked_spans(text, out["redacted"]):
            if any(overlaps((s, e), g) for g in scored + ignored):
                continue
            count[kind] += 1
            if len(examples[kind]) < 4:
                examples[kind].append(f"{text[max(0, s - 30):s]}>>{text[s:e]}<<{text[e:e + 15]}")
    print("false hits by marker:", dict(count.most_common()))
    for kind, items in examples.items():
        print(f"\n{kind}")
        for item in items:
            print("  ", repr(item))


if __name__ == "__main__":
    main()
