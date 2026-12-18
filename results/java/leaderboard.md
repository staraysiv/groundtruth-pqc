# Leaderboard: Java

Corpus `58451c704c81` · 73 cases, 74 labelled assets · run 2026-12-18T01:09:14Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 54% | 70% | 61% | 86% | 40% | 0% | 0 | ✅ |
| torvon | 0.1.2 | 100% | 50% | 67% | 63% | 71% | 20% | 0% | 0 | ✅ |
| codeql | 2.27.7 · experimental crypto inventory | 93% | 35% | 51% | 24% | 43% | 53% | 67% | 0 | — |
| cryptoscan | 1.5.0 | 79% | 36% | 50% | 33% | 43% | 47% | 33% | 2 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 31% | 47% | 46% | 0% | 7% | 17% | 0 | ✅ |
| pqblocks-scan | 0.1.0 | 74% | 34% | 46% | 33% | 29% | 47% | 17% | 9 | ✅ |
| cipherscope | 0.3.0 | 95% | 24% | 39% | 28% | 29% | 13% | 17% | 0 | — |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 73% | 26% | 38% | 24% | 29% | 40% | 0% | 7 | ✅ |
| regex-baseline | repo | 73% | 22% | 33% | 17% | 29% | 33% | 17% | 6 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 14% | 24% | 20% | 14% | 0% | 0% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 100% | 7% | 13% | 9% | 14% | 0% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 100% | 7% | 13% | 11% | 0% | 0% | 0% | 0 | ❌ 11 errors |
| pqswitch | 1.0.10 | 100% | 3% | 5% | 4% | 0% | 0% | 0% | 0 | — |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
