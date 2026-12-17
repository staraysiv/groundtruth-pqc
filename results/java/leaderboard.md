# Leaderboard: Java

Corpus `2b3485b79673` · 63 cases, 63 labelled assets · run 2026-12-17T08:33:58Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 57% | 73% | 60% | 83% | 50% | 0% | 0 | ✅ |
| regex-baseline | repo | 68% | 21% | 32% | 18% | 17% | 38% | 25% | 6 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 16% | 27% | 20% | 17% | 0% | 0% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 100% | 8% | 15% | 9% | 17% | 0% | 0% | 0 | — |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
