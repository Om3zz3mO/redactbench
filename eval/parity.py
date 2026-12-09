"""Compare the Python pipeline with the Go one.

Usage: python eval/parity.py GOLD.jsonl PYTHON_PRED.jsonl GO_OUTPUT.jsonl

PYTHON_PRED comes from detectors/rules.py; GO_OUTPUT from bin/redactcli_extra.
Both are reduced to "which characters were hidden" and compared.
"""
import sys

from score import load, redacted_spans


def hidden_chars(spans):
    return {i for s, e in spans for i in range(s, e)}


def snippet(text, chars):
    if not chars:
        return ""
    lo, hi = min(chars), max(chars) + 1
    return text[max(0, lo - 25):lo] + ">>" + text[lo:hi] + "<<" + text[hi:hi + 15]


def main():
    gold, py, go = (load(p) for p in sys.argv[1:4])
    same = unaligned = 0
    go_only, py_only = [], []
    for row, a, b in zip(gold, py, go, strict=True):
        assert row["id"] == a["id"] == b["id"], "files are in a different order"
        text = row["text"]
        try:
            go_hidden = hidden_chars(redacted_spans(text, b["redacted"]))
        except ValueError:
            unaligned += 1
            continue
        py_hidden = hidden_chars(a["pred"])
        if go_hidden == py_hidden:
            same += 1
        if go_hidden - py_hidden:
            go_only.append(snippet(text, go_hidden - py_hidden))
        if py_hidden - go_hidden:
            py_only.append(snippet(text, py_hidden - go_hidden))
    total = len(gold)
    print(f"records {total}: identical {same}, differ {total - same - unaligned}, "
          f"could not align {unaligned}")
    for title, items in (("Go hides, Python does not", go_only),
                         ("Python hides, Go does not", py_only)):
        print(f"\n{title}: {len(items)}")
        for item in items[:8]:
            print("  ", repr(item))


if __name__ == "__main__":
    main()
