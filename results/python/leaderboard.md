# Leaderboard: Python

Corpus `2b3485b79673` · 26 cases, 23 labelled assets · run 2026-12-17T08:35:03Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| regex-baseline | repo | 68% | 65% | 67% | 67% | 50% | 80% | 50% | 7 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 35% | 52% | 58% | 0% | 20% | 0% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 100% | 30% | 47% | 33% | 50% | 20% | 0% | 0 | — |
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 22% | 36% | 33% | 25% | 0% | 0% | 0 | ✅ |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
