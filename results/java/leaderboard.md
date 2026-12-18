# Leaderboard: Java

Corpus `fb667772a9ea` · 79 cases, 79 labelled assets · run 2026-12-18T20:48:25Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 51% | 67% | 57% | 75% | 40% | 0% | 0 | ✅ |
| torvon | 0.1.2 | 100% | 47% | 64% | 59% | 62% | 20% | 0% | 0 | ✅ |
| cryptoscan | 1.5.0 | 76% | 39% | 52% | 35% | 50% | 47% | 43% | 5 | ✅ |
| codeql | 2.27.7 · experimental crypto inventory | 93% | 33% | 49% | 22% | 38% | 53% | 57% | 0 | — |
| pqblocks-scan | 0.1.0 | 71% | 34% | 46% | 35% | 25% | 47% | 14% | 11 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 29% | 45% | 43% | 0% | 7% | 14% | 0 | ✅ |
| cipherscope | 0.3.0 | 95% | 23% | 37% | 27% | 25% | 13% | 14% | 0 | — |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 70% | 24% | 36% | 22% | 25% | 40% | 0% | 8 | ✅ |
| regex-baseline | repo | 73% | 20% | 32% | 16% | 25% | 33% | 14% | 6 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 13% | 22% | 18% | 12% | 0% | 0% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 100% | 6% | 12% | 8% | 12% | 0% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 100% | 6% | 12% | 10% | 0% | 0% | 0% | 0 | ❌ 11 errors |
| pqswitch | 1.0.10 | 100% | 3% | 5% | 4% | 0% | 0% | 0% | 0 | — |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
