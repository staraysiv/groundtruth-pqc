# Leaderboard: Python

Corpus `b098bcf9045a` · 67 cases, 61 labelled assets · run 2026-12-17T10:59:09Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| regex-baseline | repo | 77% | 38% | 51% | 31% | 38% | 67% | 40% | 7 | — |
| codeql | 2.27.7 · experimental crypto inventory | 81% | 36% | 50% | 28% | 62% | 67% | 0% | 0 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 28% | 44% | 41% | 0% | 11% | 0% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 83% | 16% | 27% | 18% | 25% | 11% | 0% | 0 | — |
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 11% | 21% | 15% | 12% | 0% | 0% | 0 | ✅ |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
