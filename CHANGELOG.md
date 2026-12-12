# Changelog

All notable changes to RedactBench are recorded here. Newest release first.

## [Unreleased]

Add a line here when a change is finished, not when it is planned.

### Added

- Licences: AGPL-3.0 in `gorules/` and `harness/` (to match NetBird's `proxy/` package), MIT for the rest.
- `SECURITY.md`, `CONTRIBUTING.md` and a Dependabot configuration.
- CI now builds the Go rules, checks formatting, and runs NetBird's package tests together with ours.
- README sections for the repo layout and the Go rules.
- Development-set results (`eval/dev_results.txt`): baseline, Python rules, Go rules and the parity check, with the commit they came from.

### Changed

- README now describes the v2 data split and the one-shot final run, and marks the agent-prompt table as a v1 result.
- `setup.sh` also builds the Go rules.

### Fixed

- `gorules/extra_test.go` declared `TestExtraLabelledValueBeatsIBANRule` twice, so `go test` did not compile. The duplicate is removed and the file is gofmt-clean. The final v2 results are not affected, because they come from the built programs and not from the tests.

## [v2] - 2026-12-10 - "Rules in Go"

### Added

- Go versions of all 15 extra rules (`gorules/`): the 14 from v1 plus a new IBAN rule. Each has a test that should match and one that should not.
- `ExtraRedact`: runs the Go rules, then NetBird's own `RedactPII`.
- `harness/build_extra.sh` and `harness/extra_main.go` to build and run the Go pipeline.
- `eval/parity.py` to compare the Python and Go pipelines on the same records.
- `eval/false_hits.py` and a rewritten `eval/misses.py` for error analysis.
- ID label rules for biometric, vehicle, licence plate, certificate, health plan, SWIFT, device and national IDs.
- A fresh test set (`data/sample_nemotron_v2.py`), a committed SHA-256 hash of it, and a test that fails if it changes.
- Tests that redacting twice changes nothing.
- A one-shot final evaluation script (`eval/run_final.sh`) and its output (`eval/final_v2.txt`).

### Changed

- The `API key` rule accepts dots in the key value, so tokens such as JWTs are hidden in full (Python and Go).
- The "password is" rule needs a digit or symbol, which removes false hits like "password is strong".
- The IBAN rule only accepts real IBAN country codes.

### Fixed

- Go rules run before NetBird's redactor. Before, NetBird could hide part of a number first (for example `+1 (709) 585-2348` became `+1 [REDACTED:phone]`), leaving the rest unmatched.
- The cookie rule no longer matches the word "cookie" inside an existing marker.
- The curl rule no longer matches inside an existing marker.
- ID label rules run before the IBAN rule, so a labelled value is hidden whole.

### Results (Nemotron-PII, 1,000 records not used for tuning)

| Setup | Recall | Precision |
|---|---|---|
| NetBird | 21.3% | 99.4% |
| + 15 rules (Go) | 43.5% | 99.5% |
| + rules + GLiNER | 85.5% | 85.8% |

### Parity

- Final test set: Python and Go identical on 988 of 1,000 records. The 12 that differ are trailing spaces and values written with spaces.
- Development set: 992 of 1,000 identical.

### Known limitations

- Values written with spaces (such as spaced IBANs) can leave their last digits.
- NetBird's phone rule still hides ten-digit identifiers.
- Go rules add about 0.5 ms to the median per prompt in this setup.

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
