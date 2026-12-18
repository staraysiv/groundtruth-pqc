# Leaderboard: Java

Corpus `8f1899613350` · 70 cases, 71 labelled assets · run 2026-12-18T01:03:18Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 55% | 71% | 60% | 86% | 40% | 0% | 0 | ✅ |
| torvon | 0.1.2 | 100% | 51% | 67% | 62% | 71% | 20% | 0% | 0 | ✅ |
| codeql | 2.27.7 · experimental crypto inventory | 92% | 34% | 49% | 22% | 43% | 53% | 75% | 0 | — |
| cryptoscan | 1.5.0 | 78% | 35% | 49% | 31% | 43% | 47% | 25% | 2 | ✅ |
| pqblocks-scan | 0.1.0 | 74% | 35% | 48% | 33% | 29% | 47% | 25% | 9 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 31% | 47% | 44% | 0% | 7% | 25% | 0 | ✅ |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 73% | 27% | 39% | 24% | 29% | 40% | 0% | 7 | ✅ |
| cipherscope | 0.3.0 | 94% | 24% | 38% | 27% | 29% | 13% | 25% | 0 | — |
| regex-baseline | repo | 73% | 23% | 34% | 18% | 29% | 33% | 25% | 6 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 14% | 25% | 20% | 14% | 0% | 0% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 100% | 7% | 13% | 9% | 14% | 0% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 100% | 7% | 13% | 11% | 0% | 0% | 0% | 0 | ❌ 11 errors |
| pqswitch | 1.0.10 | 100% | 3% | 5% | 4% | 0% | 0% | 0% | 0 | — |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
