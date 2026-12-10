# Changelog

All notable changes to RedactBench are recorded here. Newest release first.

## [v2] - 2026-12-10 - "Rules in Go"

Add a line here when a change is finished, not when it is planned.

### Added

- Go versions of all 14 extra rules (`gorules/`), each with a test that should match and one that should not.
- `ExtraRedact`: runs the Go rules, then NetBird's own `RedactPII`.
- `harness/build_extra.sh` and `harness/extra_main.go` to build and run the Go pipeline.
- `eval/parity.py` to compare the Python and Go pipelines on the same records.
- Final evaluation script and results (eval/final_v2.txt)

### Results (Nemotron-PII, 1,000 unseen records)

| Setup | Recall | Precision |
|---|---|---|
| NetBird | 21.3% | 99.4% |
| + rules (Go) | 43.5% | 99.5% |
| + rules + GLiNER | 85.5% | 85.8% |

### Known limitations

- Values written with spaces (such as spaced IBANs) can leave their last digits.
- NetBird's phone rule still hides ten-digit identifiers.
- Go rules add about 0.5 ms median per prompt in this setup.

### Changed

- The `API key` rule now accepts dots in the key value, so tokens such as JWTs are hidden in full (Python and Go).
- The "password is" rule now needs a digit or symbol, which removes false hits like "password is strong"

### Fixed

- Go rules now run before NetBird's redactor. Before, NetBird could hide part of a number first (for example `+1 (709) 585-2348` became `+1 [REDACTED:phone]`), leaving the rest of the value unmatched.
- Stop cookie rule matching inside its own marker
- IBAN rule runs after labelled IDs and only for real IBAN country codes

### Parity (dev set)

- Nemotron dev: 998 of 1,000 records identical between Python and Go before the API key change; the remaining differences were two dotted-token leaks and two single-space differences.
- Go pipeline scores 38.0% recall and 98.4% precision on Nemotron dev, matching the Python pipeline.

## [v1] - 2026-12-08 - "Measuring the gap"

First end-to-end version: measures NetBird's `RedactPII` and tests two ways to catch more.

### Added

- Go harness that calls NetBird's real redaction function, at a pinned commit.
- Test data: samples of Nemotron-PII and generated agent-style prompts, split into dev and test.
- Scorer for recall, precision, F2, leaking documents and latency.
- 14 extra detection rules (Python).
- Optional GLiNER model step, threshold 0.7.
- Web demo comparing NetBird's output with the improved pipeline.
- Tests, GitHub Actions CI, setup script and a rules-only Dockerfile.
- README with results and limitations.
- ID labels for biometric, vehicle, plate, certificate, health plan, SWIFT, device and national IDs; IBAN rule

### Fixed

- Scorer crashed when two records shared an ID; records are now matched by line.

### Results (Nemotron-PII, 1,000 test records)

| Setup | Recall | Precision |
|---|---|---|
| NetBird | 21.8% | 99.5% |
| + rules | 37.1% | 99.5% |
| + rules + GLiNER | 79.3% | 85.5% |

### Known limitations

- Synthetic English data only.
- The new rules are not yet part of any Go code.
- The model takes about 1.6 s per record on 2 CPU cores.
