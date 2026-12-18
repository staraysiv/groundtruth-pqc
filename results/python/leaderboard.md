# Leaderboard: Python

Corpus `ad56129cd1c3` · 74 cases, 68 labelled assets · run 2026-12-18T20:49:26Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cryptoscan | 1.5.0 | 88% | 62% | 72% | 61% | 50% | 78% | 57% | 5 | ✅ |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 85% | 51% | 64% | 39% | 50% | 89% | 86% | 6 | ✅ |
| cipherscope | 0.3.0 | 100% | 41% | 58% | 59% | 0% | 22% | 0% | 0 | — |
| pqblocks-scan | 0.1.0 | 81% | 44% | 57% | 41% | 38% | 78% | 29% | 7 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 34% | 51% | 48% | 0% | 11% | 14% | 0 | ✅ |
| regex-baseline | repo | 77% | 35% | 48% | 30% | 38% | 67% | 29% | 7 | — |
| codeql | 2.27.7 · experimental crypto inventory | 79% | 32% | 46% | 25% | 62% | 67% | 0% | 0 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 26% | 42% | 36% | 0% | 11% | 14% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 83% | 15% | 25% | 16% | 25% | 11% | 0% | 0 | — |
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 12% | 21% | 16% | 12% | 0% | 0% | 0 | ✅ |
| pqswitch | 1.0.10 | 83% | 7% | 14% | 5% | 25% | 11% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 71% | 7% | 13% | 9% | 0% | 0% | 14% | 0 | ❌ 19 errors |
| torvon | no python support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
