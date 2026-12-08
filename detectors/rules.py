"""Extra rules layered on NetBird's output.

Usage: python detectors/rules.py GOLD.jsonl BASELINE.jsonl OUT.jsonl
Patterns avoid lookarounds so they can be ported to Go (RE2).
"""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eval"))
from score import load, redacted_spans  # noqa: E402

# the group named "v" is hidden; without it, the whole match is hidden
RULES = {
    "github_token": r"\bgh[pousr]_[A-Za-z0-9]{36,}",
    "sk_key": r"\bsk-[A-Za-z0-9_\-]{20,}",
    "url_password": r"://[^\s:/@]*:(?P<v>[^\s/@]+)@",
    "curl_user": r"\s-u\s+[^\s:]+:(?P<v>\S+)",
    "password_field": r"(?i)(?:password|passwd|pwd)[\"']?(?:\s*[:=]\s*|\s+is\s+)"
                      r"[\"']?(?P<v>[^\s\"',;<>]{4,})",
    "pin_cvv": r"(?i)\b(?:pin|cvv|cvc)\b[^\d\n]{0,15}(?P<v>\d{3,6})\b",
    "mac": r"\b(?:[0-9A-Fa-f]{2}[:\-]){5}[0-9A-Fa-f]{2}\b",
    "ipv6": r"\b(?:(?:[0-9A-Fa-f]{1,4}:){7}[0-9A-Fa-f]{1,4}"
            r"|(?:[0-9A-Fa-f]{1,4}:){1,6}:(?:[0-9A-Fa-f]{1,4}(?::[0-9A-Fa-f]{1,4}){0,5})?)",
    "intl_phone": r"\+\d{1,3}[ .\-]?\(?\d{2,5}\)?(?:[ .\-]?\d{2,5}){1,3}\b",
}
COMPILED = [re.compile(p, re.ASCII) for p in RULES.values()]


def find(text):
    return [m.span("v" if "v" in m.re.groupindex else 0)
            for rx in COMPILED for m in rx.finditer(text)]


def merge(spans):
    out = []
    for start, end in sorted(spans):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def main():
    gold_path, base_path, out_path = sys.argv[1:4]
    with open(out_path, "w", encoding="utf-8") as f:
        for row, base in zip(load(gold_path), load(base_path), strict=True):
            assert row["id"] == base["id"], "files are in a different order"
            start = time.perf_counter()
            extra = find(row["text"])
            micros = base["micros"] + (time.perf_counter() - start) * 1e6
            pred = merge(redacted_spans(row["text"], base["redacted"]) + extra)
            f.write(json.dumps({"id": row["id"], "pred": pred, "micros": micros}) + "\n")


if __name__ == "__main__":
    main()
