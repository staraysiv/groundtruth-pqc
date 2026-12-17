# groundtruth-pqc

An accuracy benchmark for cryptographic inventory scanners, the tools that find crypto in source code and report it as a CycloneDX CBOM (Cryptographic Bill of Materials).

Dozens of open-source post-quantum readiness scanners exist, and nobody measures whether they are right. groundtruth-pqc gives them an answer key.

## The gap

- A TLS benchmark already exists: [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) ([arXiv:2612.05462](https://arxiv.org/abs/2612.05462)). It tests only TLS endpoint scanners.
- The 2026 survey on cryptographic asset discovery ([arXiv:2612.11211](https://arxiv.org/abs/2612.11211)) found no head-to-head accuracy comparison of code-level CBOM or post-quantum scanners. It calls for benchmarks with known answers, cases that should come back empty, and crypto hidden behind wrappers and aliases.

groundtruth-pqc is meant to fill that gap for source code.

## Plan

1. **Answer key:** labelled programs with known crypto use, including cases that should find nothing, wrappers, aliases and settings chosen at runtime. Python comes first.
2. **Harness:** runs each scanner and compares its CBOM against the labels.
3. **Scores:** what each scanner caught and what it flagged wrongly, broken down by category, plus whether its CBOM output is valid.
4. **Leaderboard:** published results that anyone can reproduce.

## Contents so far

- `cryptoscan.py` is a simple regex-based baseline scanner for code and TLS, stdlib only. It is the "naive regex" entry the real tools should beat.
- `test_cryptoscan.py` is its self-check.

```bash
python3 test_cryptoscan.py
python3 cryptoscan.py code <dir>
```

## Credits

- **Siva Chandra AV:** architect. Problem framing, research direction, benchmark design and decisions.
- **Claude Code (Anthropic):** developer. Implementation under the architect's direction.
