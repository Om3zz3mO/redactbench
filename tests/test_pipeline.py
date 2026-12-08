import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / d) for d in ("api", "detectors", "eval", "data")]

from gliner_pii import chunks  # noqa: E402
from rules import find, merge  # noqa: E402
from score import redacted_spans, score  # noqa: E402


def found(text):
    return [text[s:e] for s, e in find(text)]


@pytest.mark.parametrize("text,value", [
    ("password: Fake#12345", "Fake#12345"),
    ("postgres://admin:FakePass1@db:5432/x", "FakePass1"),
    ("Customer ID: AB12345", "AB12345"),
    ("call +91 98418 58398", "+91 98418 58398"),
])
def test_rules_find_values(text, value):
    assert value in found(text)


def test_rules_leave_harmless_text():
    assert found("our password policy changed in version 2.4.1") == []


def test_merge_overlaps():
    assert merge([(5, 9), (0, 6), (12, 14)]) == [[0, 9], [12, 14]]


def test_alignment():
    assert redacted_spans("mail a@b.com now", "mail [REDACTED:email] now") == [(5, 12)]


def test_duplicate_ids_are_scored_by_line():
    gold = [{"id": "x", "text": "a@b.com", "spans": [{"start": 0, "end": 7, "label": "email"}]},
            {"id": "x", "text": "hello", "spans": []}]
    pred = [{"id": "x", "pred": [[0, 7]]}, {"id": "x", "pred": []}]
    assert score(gold, pred)[3] == 0


def test_chunks_cover_long_text():
    text = "word " * 500
    parts = list(chunks(text))
    assert len(parts) > 1
    assert parts[-1][0] + len(parts[-1][1]) == len(text.rstrip())


def test_api():
    from fastapi.testclient import TestClient

    from app import BINARY, app
    if not Path(BINARY).exists():
        pytest.skip("run harness/build.sh first")
    reply = TestClient(app).post("/redact", json={"text": "password: Fake#12345"})
    assert reply.json()["improved"] == "password: [REDACTED]"
