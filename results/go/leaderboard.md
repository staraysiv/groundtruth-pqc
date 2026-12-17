# Leaderboard: Go

Corpus `ff7eeb0bb4cf` · 35 cases, 35 labelled assets · run 2026-12-17T10:19:49Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cryptosweep | 0.2.0 · 57e542a | 100% | 37% | 54% | 50% | 0% | 20% | 0% | 0 | ✅ |
| regex-baseline | repo | 65% | 43% | 52% | 29% | 100% | 80% | 0% | 4 | — |
| semgrep | 1.189.0 · rules bcee624 | 86% | 17% | 29% | 21% | 25% | 0% | 0% | 0 | — |
| cbomkit | no go support | | | | | | | | | |
| codeql | no go support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
