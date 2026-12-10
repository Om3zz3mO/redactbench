#!/usr/bin/env bash
# Final v2 evaluation on the frozen test set. Run it ONCE.
#   SKIP_MODEL=1  leave out the GLiNER setup (saves about 30 minutes)
#   SKIP_BUILD=1  do not rebuild the Go programs
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate

TEST_SET="${TEST_SET:-data/nemotron_test_v2.jsonl}"
HASH_FILE="${HASH_FILE:-data/nemotron_test_v2.sha256}"
OUT="${OUT:-eval/final_v2.txt}"
WORK="${WORK:-data/final_v2}"

if [ -e "$OUT" ]; then
  echo "$OUT already exists. The final run is meant to happen once."
  exit 1
fi

# 1. the test set must be exactly the frozen one
python - "$TEST_SET" "$HASH_FILE" <<'PY'
import hashlib, sys
data, digest = sys.argv[1], sys.argv[2]
actual = hashlib.sha256(open(data, "rb").read()).hexdigest()
assert actual == open(digest).read().strip(), "test set differs from the frozen hash"
print("test set hash OK")
PY

# 2. build, then run every setup on the same records
if [ -z "${SKIP_BUILD:-}" ]; then
  bash harness/build.sh
  bash harness/build_extra.sh
fi
mkdir -p "$WORK"
./bin/redactcli < "$TEST_SET" > "$WORK/netbird.jsonl"
python detectors/rules.py "$TEST_SET" "$WORK/netbird.jsonl" "$WORK/rules_python.jsonl"
./bin/redactcli_extra < "$TEST_SET" > "$WORK/rules_go.jsonl"
if [ -z "${SKIP_MODEL:-}" ]; then
  python detectors/gliner_pii.py "$TEST_SET" "$WORK/rules_python.jsonl" "$WORK/model"
fi

# 3. score and write one report
{
  echo "RedactBench v2 final evaluation"
  echo "date:           $(date -u +%Y-%m-%d)"
  echo "redactbench:    $(git rev-parse --short HEAD)"
  echo "netbird commit: $(cat NETBIRD_COMMIT)"
  echo "test set:       $TEST_SET ($(wc -l < "$TEST_SET") records)"
  for name in netbird rules_python rules_go model_0.7; do
    f="$WORK/$name.jsonl"
    [ -e "$f" ] || continue
    echo; echo "== $name"
    python eval/score.py "$TEST_SET" "$f"
  done
  echo; echo "== parity: Python rules vs Go rules"
  python eval/parity.py "$TEST_SET" "$WORK/rules_python.jsonl" "$WORK/rules_go.jsonl"
} | tee "$OUT"