# Leaderboard: Java

Corpus `5a9a2931363a` · 29 cases, 28 labelled assets · run 2026-12-17T03:29:06Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 79% | 88% | 100% | 100% | 40% | 0% | 0 | ✅ |
| cryptosweep | 0.2.0 · 57e542a | 100% | 36% | 53% | 56% | 25% | 0% | 0% | 0 | ✅ |
| regex-baseline | repo | 67% | 43% | 52% | 44% | 25% | 60% | 33% | 6 | — |
| semgrep | 1.189.0 · rules bcee624 | 100% | 18% | 30% | 25% | 25% | 0% | 0% | 0 | — |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
