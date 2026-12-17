# Leaderboard: Java

Corpus `b0322fa481dc` · 45 cases, 45 labelled assets · run 2026-12-17T04:40:50Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 80% | 89% | 90% | 100% | 57% | 0% | 0 | ✅ |
| regex-baseline | repo | 68% | 29% | 41% | 27% | 20% | 43% | 33% | 6 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 22% | 36% | 30% | 20% | 0% | 0% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 100% | 11% | 20% | 13% | 20% | 0% | 0% | 0 | — |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
