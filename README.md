# RedactBench

NetBird Agent Network can redact personal data from captured prompts before they are logged. This project measures what its `RedactPII` function catches, and tests two ways to catch more: extra rules and a small NER model.

This is an independent project, not affiliated with NetBird.

![Demo: NetBird output compared with the improved pipeline](docs/demo.png)

## Results (held-out test set, 1,000 Nemotron-PII records)

| Setup | Recall | Precision | F2 | Documents with a leak | Median time per record |
|---|---|---|---|---|---|
| NetBird `RedactPII` | 21.8% | 99.5% | 25.9% | 966 / 992 | 0.24 ms |
| + 14 rules | 37.1% | 99.5% | 42.4% | 900 / 992 | 0.41 ms |
| + rules + GLiNER (0.7) | 79.3% | 85.5% | 80.5% | 613 / 992 | 1.6 s |

| Recall by group | NetBird | + rules | + GLiNER |
|---|---|---|---|
| Names, usernames, birth dates | 0.1% | 0.1% | 91.1% |
| Contact details | 71.5% | 77.9% | 93.3% |
| Personal IDs | 14.6% | 50.7% | 51.2% |
| Financial and government IDs | 25.0% | 56.5% | 56.5% |
| Sensitive traits | 0.0% | 0.0% | 79.4% |
| Secrets | 6.4% | 68.5% | 69.7% |
| Network addresses | 28.9% | 64.2% | 82.3% |

## Takeaways

- Rules raise recall by 15 points with unchanged precision and well under 1 ms. They are the candidate for the request path.
- GLiNER finds names and sensitive traits that these rules do not, but on 2 CPU cores it is too slow for every request. It suits background cleanup of stored logs.
- Even the best setup leaves something exposed in 62% of documents that contain sensitive data. It is not a compliance guarantee.

## Method

- **Data:** 1,000 dev and 1,000 test records sampled (seed 42) from the train and test splits of Nemotron-PII.
- **Tuning:** rules and the GLiNER threshold were chosen on dev only and committed before the test run.
- **Scoring:** 40 labels are scored and 15 ignored (`data/labels.py`). An item counts as caught only if fully hidden. Whitespace may remain.
- **Baseline:** NetBird's real Go function, at the commit in `NETBIRD_COMMIT`.

## Agent-style prompts (stress test, not a real-world rate)

100 generated test prompts such as `.env` files and connection strings.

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
- Rule timings add Go and Python time, so they are approximate. A Go port would need its own benchmark.
- Presidio was not compared.

## How to read the counts

- **Recall** counts sensitive *items*. One record with ten passwords adds ten items.
- **Records** are whole texts. Of 1,000 sampled records, 991 contain at least one
  scored item, so "documents with a leak" is out of 991, not 1,000.
- A record leaks if even one scored item is not fully hidden. A record can leak while
  recall is high, because one missed item is enough.
- Precision counts hidden *spans*, not records.

## Run it

In a fresh Codespace:

```bash
bash setup.sh
source .venv/bin/activate
uvicorn api.app:app --port 8000
```

To rebuild the data and dev baseline:

```bash
python data/sample_nemotron.py
python data/make_agent_prompts.py
./bin/redactcli < data/nemotron_dev.jsonl > data/baseline_dev.jsonl
python detectors/rules.py data/nemotron_dev.jsonl data/baseline_dev.jsonl data/rules_dev.jsonl
python eval/score.py data/nemotron_dev.jsonl data/rules_dev.jsonl
```

Raw test output is in `eval/test_results.txt`.

## Credits

- [Nemotron-PII](https://huggingface.co/datasets/nvidia/Nemotron-PII) by NVIDIA, CC BY 4.0
- [GLiNER multi PII](https://huggingface.co/urchade/gliner_multi_pii-v1), Apache 2.0
- [NetBird](https://github.com/netbirdio/netbird)
