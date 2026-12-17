# groundtruth-pqc

> **G**raded **R**eproducible **O**pen **U**nbiased **N**egative-aware **D**iscovery benchmark

> The answer key for post-quantum cryptography scanners: an open, reproducible accuracy benchmark for tools that find crypto in source code and report it as a CycloneDX CBOM (Cryptographic Bill of Materials).

<p align="center">
  <img src="docs/preview/hero.svg" alt="groundtruth-pqc pipeline: answer key, harness, scoring, leaderboard" width="100%" />
</p>

<p align="center">
  <em>Answer key (labelled programs) · Harness (pinned, isolated scanner runs) · Scoring (precision, recall, CBOM validity) · Leaderboard (reproducible results)</em>
</p>

---

## What GROUND is

**G**raded **R**eproducible **O**pen **U**nbiased **N**egative-aware **D**iscovery. Every letter is a design constraint the benchmark is built around:

- **G — Graded:** scanners are scored per category (direct calls, wrappers, aliases, runtime config), not with one vanity number. You see *where* a tool breaks.
- **R — Reproducible:** every scanner runs at a pinned version in its own container with the network off. Every published number traces to a run manifest with tool versions and a corpus hash.
- **O — Open:** corpus, labels, harness and scoring are all public. Anyone can rerun the leaderboard or add a scanner with a single adapter.
- **U — Unbiased:** labels are written by hand, independently of any scanner. A tool's own output is never used as the answer key, because that hides what it missed.
- **N — Negative-aware:** the corpus includes cases with crypto words but no real crypto (comments, strings, misleading names), so false positives are measured, not guessed.
- **D — Discovery:** the target is cryptographic *discovery*, the first step of every post-quantum migration. You can't migrate what you haven't found.

---

## Why this exists

Post-quantum migration starts with an inventory, and **more than 20 open-source scanners now promise one.** They detect RSA and ECC, emit CycloneDX CBOMs, and score your "quantum readiness".

**Nobody measures whether they're right.** Their accuracy claims live in READMEs.

The research says the same:

- The TLS side has a benchmark: [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) ([arXiv:2612.05462](https://arxiv.org/abs/2612.05462)) found real reporting errors in widely used TLS scanners. It covers TLS endpoints only.
- A 2026 survey of cryptographic asset discovery ([arXiv:2612.11211](https://arxiv.org/abs/2612.11211)) found **no head-to-head accuracy comparison of code-level CBOM or post-quantum scanners.** It calls for benchmarks with known answers, cases that should come back empty, and crypto hidden behind wrappers and aliases.

**groundtruth-pqc is that benchmark for source code.** It gives scanners an answer key and publishes the score.

---

## Features

### Answer key: the heart of the benchmark
- **Labelled test programs:** each case lists every crypto asset it contains (algorithm family, primitive, file, line).
- **Five categories:** *direct* calls, *wrapper* (crypto behind a helper), *alias* (renamed imports, misleading names), *runtime config* (algorithm chosen from config or environment), *negative* (crypto words, no crypto).
- **Hand-written labels:** never derived from any scanner's output.

### Harness
- **Pinned, isolated runs:** one container per scanner, network off.
- **One adapter per scanner:** adding a tool touches nothing else.
- **First targets:** CBOMkit, Semgrep crypto rules, cryptosweep, plus a naive regex baseline (`cryptoscan.py`) the real tools should beat.

### Scoring
- **Normalizer:** CBOM, SARIF or tool-specific JSON → canonical `(file, line, algorithm_family, primitive)` tuples.
- **Matcher:** same file, same algorithm family, line within a small window.
- **Metrics:** precision, recall and F1, overall and per category, against the full answer key, so recall has a real denominator.
- **CBOM validity:** each CBOM checked against the CycloneDX schema, scored separately from detection.

### Results
- **Leaderboard:** markdown and HTML.
- **Run manifest:** tool versions, corpus hash and timestamps for every run.

---

## What it looks like

| Stage | What it does |
|---|---|
| **Answer key** | Labelled Python programs (Java, Go and C later), each with a `labels.yaml` of expected assets. |
| **Harness** | Runs each scanner at a pinned version and collects its native output. |
| **Scoring** | Converts output to a common shape, matches it against the labels, and computes per-category metrics. |
| **Leaderboard** | Publishes a reproducible results table, like the layout below. |

Leaderboard layout. **No results yet:** the values are placeholders until the first run.

| Scanner | Version | Precision | Recall | F1 | Wrapper recall | Negative FP rate | Valid CBOM |
|---|---|---|---|---|---|---|---|
| CBOMkit | pinned | — | — | — | — | — | — |
| Semgrep crypto rules | pinned | — | — | — | — | — | — |
| cryptosweep | pinned | — | — | — | — | — | — |
| regex baseline | this repo | — | — | — | — | — | — |

---

## Architecture (one minute)

```
┌──────────────────────────────────────────────────────────────────┐
│                        Answer key (corpus/)                      │
│   test programs · labels.yaml · direct/wrapper/alias/config/neg  │
└────────────────────┬─────────────────────────────────────────────┘
                     │ cases
┌────────────────────▼─────────────────────────────────────────────┐
│                         Harness (harness/)                       │
│   pinned versions · one container per scanner · network off      │
│   adapters: CBOMkit · Semgrep · cryptosweep · regex baseline     │
└────────────────────┬─────────────────────────────────────────────┘
                     │ raw scanner output            labels ───┐
┌────────────────────▼─────────────────────────────────────────▼───┐
│                         Scoring (scoring/)                       │
│   normalizer → matcher → precision · recall · F1 per category    │
│   CycloneDX schema validator                                     │
└────────────────────┬─────────────────────────────────────────────┘
                     │
┌────────────────────▼─────────────────────────────────────────────┐
│                         Results (results/)                       │
│   results.json · leaderboard (md + html) · run manifest          │
└──────────────────────────────────────────────────────────────────┘
```

Full diagram and the reasoning behind each design decision: [docs/architecture.md](docs/architecture.md).

---

## Getting started

**Status:** early. The design and the regex baseline are in place; the corpus and harness are next.

### Requirements
- Python 3.10+
- Docker (for the harness, once it lands)

### Run the baseline
```bash
git clone <this-repo>
cd groundtruth-pqc
python3 test_cryptoscan.py
python3 cryptoscan.py code <dir>
python3 cryptoscan.py tls example.com
```

---

## Roadmap

- [x] **Problem framing:** gap confirmed against the 2026 literature.
- [x] **Architecture:** answer key → harness → scoring → leaderboard.
- [x] **Regex baseline:** `cryptoscan.py`, the floor every real scanner should clear.
- [ ] **Python answer key:** labelled cases across all five categories.
- [ ] **Harness v1:** CBOMkit, Semgrep crypto rules and cryptosweep adapters.
- [ ] **Scoring v1:** normalizer, matcher, per-category metrics, CycloneDX validation.
- [ ] **First leaderboard:** published, reproducible results.
- [ ] **More languages:** Java (cross-checked with CryptoAPI-Bench), Go, C.
- [ ] **More scanners:** Open Quantum Secure, mirasec, qscan and others, via community adapters.

Out of scope: TLS endpoint scanning, which [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) already covers.

---

## Credits

- **Siva Chandra AV:** Security Architect and Researcher.

## License

Not chosen yet.

## Topics

`post-quantum-cryptography` · `pqc` · `cbom` · `cyclonedx` · `cryptographic-inventory` · `benchmark` · `ground-truth` · `security-research` · `crypto-agility` · `ml-kem` · `sast`

---

<p align="center">
  <strong>Scanners make claims. groundtruth-pqc checks them.</strong>
</p>
