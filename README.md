<div align="center">

<img src="docs/preview/hero.svg" alt="groundtruth-pqc: answer key, harness, scoring, leaderboard" width="100%">

### Scanners make claims. groundtruth-pqc checks them.

**The answer key for post-quantum cryptography scanners.**<br>
An open, reproducible accuracy benchmark for tools that find crypto in source code and report it as a CycloneDX CBOM.

![status](https://img.shields.io/badge/status-v0.1%20%C2%B7%20Python%20answer%20key-orange)
![scope](https://img.shields.io/badge/scope-source%20code%20crypto%20discovery-0a8c99)
![output](https://img.shields.io/badge/scores-CycloneDX%20CBOM-2ea44f)
![python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![license](https://img.shields.io/badge/license-not%20chosen%20yet-lightgrey)

</div>

---

Post-quantum migration starts with an inventory, and more than 20 open-source scanners now promise one. They detect RSA and ECC, emit CBOMs, and score your "quantum readiness". **Nobody measures whether they're right.** groundtruth-pqc gives them an answer key and publishes the score.

## What GROUND is

> **G**raded **R**eproducible **O**pen **U**nbiased **N**egative-aware **D**iscovery benchmark

Every letter is a design constraint the benchmark is built around:

- **G — Graded:** scanners are scored per category (direct calls, wrappers, aliases, runtime config), not with one vanity number. You see *where* a tool breaks.
- **R — Reproducible:** every scanner runs at a pinned version in its own container with the network off. Every published number traces to a run manifest with tool versions and a corpus hash.
- **O — Open:** corpus, labels, harness and scoring are all public. Anyone can rerun the leaderboard or add a scanner with a single adapter.
- **U — Unbiased:** labels are written by hand, independently of any scanner. A tool's own output is never used as the answer key, because that hides what it missed.
- **N — Negative-aware:** the corpus includes cases with crypto words but no real crypto (comments, strings, misleading names), so false positives are measured, not guessed.
- **D — Discovery:** the target is cryptographic *discovery*, the first step of every post-quantum migration. You can't migrate what you haven't found.

## Why groundtruth-pqc?

- **The gap is documented.** A 2026 survey of cryptographic asset discovery ([arXiv:2612.11211](https://arxiv.org/abs/2612.11211)) found no head-to-head accuracy comparison of code-level CBOM or post-quantum scanners. It calls for benchmarks with known answers, empty cases, and crypto hidden behind wrappers and aliases.
- **The TLS side proved it matters.** [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) ([arXiv:2612.05462](https://arxiv.org/abs/2612.05462)) found real reporting errors in widely used TLS scanners. Source code has no equivalent yet.
- **Recall with a real denominator.** Misses are counted against the full answer key, not against what a tool chose to report.
- **False positives are measured.** Negative cases show which tools flag the word "RSA" in a comment.
- **Format is scored separately from finding crypto.** A valid CycloneDX CBOM that misses half the crypto shouldn't look good, and neither should accurate findings in a broken CBOM.
- **Built for maintainers too.** Scanner authors get a regression suite and a public score to improve against.

## How it compares

An honest comparison. These projects are good at what they do; groundtruth-pqc covers the part none of them does.

| | groundtruth-pqc | [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) | CryptoAPI-Bench | Scanner READMEs |
|---|---|---|---|---|
| What it tests | code-level crypto inventory scanners | TLS scanners' ML-KEM reporting | Java crypto-API misuse detectors | — |
| Post-quantum inventory focus | ✅ | ✅ key exchange only | — | ✅ claimed |
| Source code | ✅ Python first, more languages planned | — | ✅ Java | ✅ claimed |
| CBOM output scored | ✅ CycloneDX validity | — | — | — |
| Wrapper and alias cases | ✅ dedicated categories | — | partial | — |
| Negative cases | ✅ dedicated category | — | — | — |
| Independent of the tools scored | ✅ | ✅ | ✅ | — self-reported |
| Maturity | early, design stage | ✅ released dataset | ✅ established (2019) | varies |

## A look around

<table>
  <tr>
    <td width="50%"><b>Answer key.</b> Labelled test programs in <code>corpus/</code>, with every crypto asset listed in <code>labels/&lt;lang&gt;.json</code>: algorithm family, primitive, file and line. The labels live outside the scanned folder, so no scanner ever sees the answer key. Five categories: direct, wrapper, alias, runtime config, negative.</td>
    <td width="50%"><b>Harness.</b> Each scanner runs at a pinned version in its own container, network off. One adapter per scanner; adding a tool touches nothing else.</td>
  </tr>
  <tr>
    <td width="50%"><b>Scoring.</b> CBOM, SARIF or tool-specific JSON becomes canonical <code>(file, line, algorithm_family, primitive)</code> tuples, matched against the labels. Precision, recall and F1, overall and per category.</td>
    <td width="50%"><b>Leaderboard.</b> A reproducible results table plus a run manifest: tool versions, corpus hash, timestamps.</td>
  </tr>
</table>

<details open>
<summary><b>Leaderboard</b> (v0.1: Python answer key, 26 cases, 23 labelled assets)</summary>

| Scanner | Version | Precision | Recall | F1 | direct | alias | wrapper | runtime-config | Negative FPs |
|---|---|---|---|---|---|---|---|---|---|
| regex baseline | this repo | 68% | 65% | 67% | 67% | 50% | 80% | 50% | 7 |

Category columns are recall. Third-party scanners (CBOMkit, Semgrep crypto rules, cryptosweep) are next. Regenerate with `python3 -m harness.run`; the full table and run manifest are in [`results/`](results/).

</details>

<details>
<summary><b>The five case categories</b>, with examples</summary>

| Category | Example | What it catches |
|---|---|---|
| **direct** | `rsa.generate_private_key(key_size=2048)` | baseline detection |
| **wrapper** | `make_signer()` that calls ECDSA two files away | interprocedural reach |
| **alias** | `from cryptography.hazmat.primitives.asymmetric import ec as curves` | name-based shortcuts |
| **runtime config** | algorithm read from `config.yaml` or an environment variable | config-blind tools |
| **negative** | `# TODO: migrate off RSA` in a comment, no crypto call | false positives |

</details>

## How it works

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

Repository layout:

```
corpus/       test programs that scanners scan
labels/       the answer key, kept outside corpus/
harness/      runner + one adapter per scanner
scoring/      normalizer, matcher, metrics
results/      per-scanner results, leaderboard, run manifest
tests/        self-checks for the answer key and the scorer
docs/         architecture diagram and design decisions
cryptoscan.py naive regex baseline the real tools should beat
```

Full diagram and the reasoning behind each design decision: [docs/architecture.md](docs/architecture.md).

## Getting started

<details open>
<summary><b>Run the benchmark</b> (Python 3.10+, stdlib only)</summary>

```bash
git clone https://github.com/staraysiv/groundtruth-pqc.git
cd groundtruth-pqc
python3 tests/test_bench.py      # check the answer key and the scorer
python3 -m harness.run           # score every scanner, write results/leaderboard.md
```

</details>

Third-party scanners will run in pinned, network-off Docker containers. In v0.1 the regex baseline runs in-process.

## Status & roadmap

groundtruth-pqc is at **v0.1**: the Python answer key, scorer and harness work end to end, with the regex baseline as the first scored entry. Third-party scanners come next.

- [x] **Problem framing:** gap confirmed against the 2026 literature.
- [x] **Architecture:** answer key → harness → scoring → leaderboard.
- [x] **Regex baseline:** `cryptoscan.py`, the floor every real scanner should clear.
- [x] **Python answer key:** 26 labelled cases across all five categories.
- [x] **Harness v0.1:** runner, adapter interface, regex baseline adapter.
- [ ] **Harness v1:** CBOMkit, Semgrep crypto rules and cryptosweep adapters in pinned containers.
- [x] **Scoring v0.1:** normalizer, matcher, per-category metrics.
- [ ] **CBOM validation:** CycloneDX schema checks for scanners that emit CBOMs.
- [ ] **First leaderboard:** published, reproducible results.
- [ ] **More languages:** Java (cross-checked with CryptoAPI-Bench), Go, C.
- [ ] **More scanners:** Open Quantum Secure, mirasec, qscan and others, via community adapters.

Out of scope: TLS endpoint scanning, which [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) already covers.

## Help it grow

- **Star the repo.** It helps teams planning a post-quantum migration find evidence instead of READMEs.
- **Write a test case.** Especially the tricky ones: wrappers, aliases, crypto chosen at runtime, misleading names.
- **Add a scanner adapter.** One file, and your tool is on the leaderboard.
- **Maintain a scanner?** Run it against the answer key and open an issue with what you see.

## Credits

- **Siva Chandra AV:** Security Architect and Researcher.

## Topics

`post-quantum-cryptography` · `pqc` · `cbom` · `cyclonedx` · `cryptographic-inventory` · `benchmark` · `ground-truth` · `security-research` · `crypto-agility` · `ml-kem` · `sast`

---

<p align="center">
  <strong>You can't migrate what you haven't found.</strong>
</p>
