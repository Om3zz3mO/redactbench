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
- Values written with spaces, such as spaced IBANs, can leave their last digits.
- Timings come from two Codespace cores and are only indicative.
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

## License

- `gorules/` and `harness/` are licensed under AGPL-3.0, to match the NetBird `proxy/`
  package they are built to sit inside.
- Everything else is MIT.
- This is an independent project, not affiliated with NetBird. Test data: Nemotron-PII
  (NVIDIA, CC BY 4.0).
