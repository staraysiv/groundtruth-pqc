# Leaderboard: Python

Corpus `0425f4ff1541` · 67 cases, 61 labelled assets · run 2026-12-18T00:20:30Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cryptoscan | 1.5.0 | 90% | 61% | 73% | 62% | 50% | 78% | 40% | 3 | ✅ |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 85% | 56% | 67% | 44% | 50% | 89% | 100% | 6 | ✅ |
| cipherscope | 0.3.0 | 100% | 43% | 60% | 62% | 0% | 22% | 0% | 0 | — |
| pqblocks-scan | 0.1.0 | 90% | 43% | 58% | 36% | 38% | 78% | 40% | 3 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 36% | 53% | 54% | 0% | 11% | 0% | 0 | ✅ |
| regex-baseline | repo | 77% | 38% | 51% | 31% | 38% | 67% | 40% | 7 | — |
| codeql | 2.27.7 · experimental crypto inventory | 81% | 36% | 50% | 28% | 62% | 67% | 0% | 0 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 28% | 44% | 41% | 0% | 11% | 0% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 83% | 16% | 27% | 18% | 25% | 11% | 0% | 0 | — |
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 11% | 21% | 15% | 12% | 0% | 0% | 0 | ✅ |
| pqswitch | 1.0.10 | 83% | 8% | 15% | 5% | 25% | 11% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 67% | 7% | 12% | 10% | 0% | 0% | 0% | 0 | ❌ 17 errors |
| torvon | no python support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
