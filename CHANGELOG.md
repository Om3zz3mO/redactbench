# Changelog

All notable changes to RedactBench are recorded here. Newest release first.

## [Unreleased] - v2: "Rules in Go"

- Go version of the GitHub token rule, with tests.
- Go versions of the GitHub token, `sk-` key and URL password rules, with tests.
- Go versions of the password field, with tests
- go versions of the mac and ipv6 fields, with tests

### Added

### Changed

### Fixed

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
