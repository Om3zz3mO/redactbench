# RedactBench

NetBird Agent Network can redact personal data from captured prompts before they are logged. This project measures what its `RedactPII` function catches, and tests two ways to catch more: extra rules and a small NER model.

This is an independent project, not affiliated with NetBird.

![Demo: NetBird output compared with the improved pipeline](docs/demo.png)

## Results (final run, 1,000 records not used for tuning)

| Setup | Recall | Precision | Records with a leak | Median time |
|---|---|---|---|---|
| NetBird `RedactPII` | 21.3% | 99.4% | 966 / 994 | 0.21 ms |
| + 15 rules (Python) | 43.5% | 99.5% | 823 / 994 | 0.41 ms |
| + 15 rules (Go) | 43.5% | 99.5% | 824 / 994 | 0.73 ms |
| + rules + GLiNER (0.7) | 85.5% | 85.8% | 460 / 994 | 1.5 s |

| Recall by group | NetBird | + rules | + GLiNER |
|---|---|---|---|
| Names and identity | 0.1% | 0.1% | 89.9% |
| Contact details | 73.7% | 73.7% | 94.3% |
| Personal IDs | 13.0% | 85.4% | 85.9% |
| Financial and government IDs | 25.2% | 72.6% | 73.0% |
| Sensitive traits | 0.0% | 0.0% | 80.1% |
| Secrets | 1.5% | 62.0% | 62.4% |
| Network addresses | 33.3% | 67.1% | 76.1% |

Go is not faster than Python here: it adds about 0.5 ms to the median. Timings are from
two Codespace cores.

## Takeaways

- Rules raise recall by about 22 points with unchanged precision, at under 1 ms in Python and about 0.7 ms in Go. They are the candidate for the request path.
- GLiNER finds names and sensitive traits that these rules do not, but on 2 CPU cores it is too slow for every request. It suits background cleanup of stored logs.
- Even the best setup (rules plus the model) leaves something exposed in 46% of records that contain sensitive data. It is not a compliance guarantee.

## Method

- **Data:** samples of Nemotron-PII (100,000 synthetic English records per split).
  - Development: 1,000 records from the train split (seed 42).
  - v1 test: 1,000 records from the test split (seed 42). Its results were seen in v1, so it is no longer a fair exam.
  - **Final test:** 1,000 fresh records (seed 2026) that exclude both, from `data/sample_nemotron_v2.py`. A SHA-256 hash of the file (`data/nemotron_test_v2.sha256`) was committed before any v2 result existed, and a test fails if the file changes.
- **Tuning:** rules and the GLiNER threshold were chosen on development data only.
- **Scoring:** 40 labels are scored and 15 ignored (`data/labels.py`). An item counts as caught only if fully hidden. Whitespace may remain.
- **Baseline:** NetBird's real Go function, at the commit in `NETBIRD_COMMIT`.
- **One-shot final run:** `eval/run_final.sh` checks the hash, runs every setup on the same records and writes `eval/final_v2.txt`. It refuses to run twice.

## Agent-style prompts (v1 stress test, not re-run in v2)

100 generated test prompts such as `.env` files and connection strings, measured in v1 with the original 14 Python rules.

| Setup | Recall | Precision | Prompts with a leak |
|---|---|---|---|
| NetBird | 34.3% | 51.1% | 55 / 67 |
| + rules | 75.4% | 69.7% | 22 / 67 |
| + rules + GLiNER | 91.8% | 67.1% | 11 / 67 |

The same author wrote these prompts and the rules, knowing NetBird's gaps, so this set is not blind.

## Limitations

- All data is synthetic and English.
- Precision is an estimate: hiding unlabelled sensitive text counts as a false hit.
- The rules only add redactions, so NetBird's own false hits (such as long order numbers read as phones) remain.
- Values written with spaces, such as spaced IBANs, can leave their last digits.
- Timings come from two Codespace cores and are only indicative.
- Presidio was not compared.
- The final test set has now been used once, so the next version needs a fresh one.
- The Docker image runs the Python rules only (no Go rules, no model).

## How to read the counts

- **Recall** counts sensitive *items*. One record with ten passwords adds ten items.
- **Records** are whole texts. Not every sampled record contains a scored item: 994 of the 1,000 final-test records do (991 in the
  development set), so "records with a leak" is out of 994, not 1,000.
- A record leaks if even one scored item is not fully hidden. A record can leak while
  recall is high, because one missed item is enough.
- Precision counts hidden *spans*, not records.

## What is in the repo

| Folder | Contents |
|---|---|
| `gorules/` | The 15 extra rules in Go, with tests (AGPL-3.0) |
| `harness/` | Go programs that call NetBird's `RedactPII` (and `ExtraRedact`) from JSONL (AGPL-3.0) |
| `detectors/` | The same rules in Python, and the GLiNER step |
| `eval/` | Scorer, Python/Go parity check, false-hit and miss listings, final-run script and results |
| `data/` | Sampling scripts, the label list, and the hash of the frozen test set |
| `api/` | The small demo web app |
| `tests/` | Python tests |

## The Go rules

`ExtraRedact` runs the 15 rules, then NetBird's own `RedactPII`. Rules run first because
NetBird's rules can hide part of a value and leave the rest unmatched. The files in
`gorules/` are copied into NetBird's `llm_guardrail` package by `harness/build_extra.sh`,
so NetBird's own tests run next to ours.

## Run it

In a fresh Codespace:

```bash
bash setup.sh                 # clones NetBird at the pinned commit, builds, runs the Python tests
source .venv/bin/activate
(cd /workspaces/netbird && GOTOOLCHAIN=auto go test ./proxy/internal/middleware/builtin/llm_guardrail/)
uvicorn api.app:app --port 8000
```

To rebuild the data and the development results:

```bash
python data/sample_nemotron.py
python data/make_agent_prompts.py
./bin/redactcli < data/nemotron_dev.jsonl > data/baseline_dev.jsonl
python detectors/rules.py data/nemotron_dev.jsonl data/baseline_dev.jsonl data/rules_dev.jsonl
python eval/score.py data/nemotron_dev.jsonl data/rules_dev.jsonl
./bin/redactcli_extra < data/nemotron_dev.jsonl > data/go_dev.jsonl
python eval/parity.py data/nemotron_dev.jsonl data/rules_dev.jsonl data/go_dev.jsonl
```

The final test set is not in the repo. `python data/sample_nemotron_v2.py` rebuilds it (after the
two sampling scripts above) and the hash file shows whether it matches. v1 test output is in
`eval/test_results.txt` and the v2 final output in `eval/final_v2.txt`.

## Credits

- [Nemotron-PII](https://huggingface.co/datasets/nvidia/Nemotron-PII) by NVIDIA, CC BY 4.0
- [GLiNER multi PII](https://huggingface.co/urchade/gliner_multi_pii-v1), Apache 2.0
- [NetBird](https://github.com/netbirdio/netbird)

## License

- `gorules/` and `harness/` are licensed under AGPL-3.0, to match the NetBird `proxy/`
  package they are built to sit inside.
- Everything else is MIT.
- This is an independent project, not affiliated with NetBird. Test data: Nemotron-PII
  (NVIDIA, CC BY 4.0).
