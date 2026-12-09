import hashlib
import sys
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parents[1] / "data"
sys.path.insert(0, str(DATA))

from sample_nemotron_v2 import pick  # noqa: E402


def test_v2_test_set_is_unchanged():
    data, digest = DATA / "nemotron_test_v2.jsonl", DATA / "nemotron_test_v2.sha256"
    if not data.exists():
        pytest.skip("v2 test set not generated here")
    assert hashlib.sha256(data.read_bytes()).hexdigest() == digest.read_text().strip()


def test_pick_is_repeatable_and_skips_used_ids():
    uids = [f"id{i}" for i in range(50)]
    used = {f"id{i}" for i in range(10)}
    first = pick(uids, used, seed=1, size=20)
    assert first == pick(uids, used, seed=1, size=20)
    assert not first & used
    assert len(first) == 20
