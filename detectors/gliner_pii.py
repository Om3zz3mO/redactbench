"""Add GLiNER findings on top of the rules output.

Usage: python detectors/gliner_pii.py GOLD.jsonl RULES.jsonl OUT_PREFIX
Writes one file per confidence threshold from a single model run.
"""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eval"))
from rules import merge  # noqa: E402
from score import load  # noqa: E402

MODEL = "urchade/gliner_multi_pii-v1"
LABELS = ["person", "username", "date of birth", "street address", "postal code",
          "religion", "political view", "sexual orientation", "race or ethnicity",
          "blood type"]
THRESHOLDS = (0.3, 0.5, 0.7)


def chunks(text, size=150, overlap=30):
    """Split long text, because the model silently truncates it."""
    words = [m.span() for m in re.finditer(r"\w+|[^\w\s]", text)]
    for i in range(0, len(words), size - overlap):
        part = words[i:i + size]
        yield part[0][0], text[part[0][0]:part[-1][1]]
        if i + size >= len(words):
            break


def predict(model, text):
    return [(offset + e["start"], offset + e["end"], e["score"])
            for offset, chunk in chunks(text)
            for e in model.predict_entities(chunk, LABELS, threshold=min(THRESHOLDS))]


def main():
    from gliner import GLiNER

    gold, base = load(sys.argv[1]), load(sys.argv[2])
    model = GLiNER.from_pretrained(MODEL)
    files = {t: open(f"{sys.argv[3]}_{t}.jsonl", "w", encoding="utf-8") for t in THRESHOLDS}
    for n, (row, rules) in enumerate(zip(gold, base, strict=True), 1):
        assert row["id"] == rules["id"], "files are in a different order"
        start = time.perf_counter()
        found = predict(model, row["text"])
        micros = rules["micros"] + (time.perf_counter() - start) * 1e6
        for t, f in files.items():
            pred = merge(rules["pred"] + [[s, e] for s, e, score in found if score >= t])
            f.write(json.dumps({"id": row["id"], "pred": pred, "micros": micros}) + "\n")
        if n % 20 == 0:
            print(f"{n}/{len(gold)}", flush=True)
    for f in files.values():
        f.close()


if __name__ == "__main__":
    main()
