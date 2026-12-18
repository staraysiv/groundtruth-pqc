# Leaderboard: Python

Corpus `40af634ecbf3` · 69 cases, 63 labelled assets · run 2026-12-18T01:09:14Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cryptoscan | 1.5.0 | 91% | 62% | 74% | 62% | 50% | 78% | 50% | 3 | ✅ |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 85% | 56% | 67% | 42% | 50% | 89% | 100% | 6 | ✅ |
| cipherscope | 0.3.0 | 100% | 43% | 60% | 62% | 0% | 22% | 0% | 0 | — |
| pqblocks-scan | 0.1.0 | 90% | 41% | 57% | 35% | 38% | 78% | 33% | 3 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 37% | 53% | 52% | 0% | 11% | 17% | 0 | ✅ |
| regex-baseline | repo | 77% | 37% | 49% | 30% | 38% | 67% | 33% | 7 | — |
| codeql | 2.27.7 · experimental crypto inventory | 79% | 35% | 48% | 28% | 62% | 67% | 0% | 0 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 29% | 44% | 40% | 0% | 11% | 17% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 83% | 16% | 27% | 18% | 25% | 11% | 0% | 0 | — |
| cbomkit | action v2.4.0 · sha256:e8a8cfbfbfe4 | 100% | 13% | 23% | 18% | 12% | 0% | 0% | 0 | ✅ |
| pqswitch | 1.0.10 | 83% | 8% | 14% | 5% | 25% | 11% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 71% | 8% | 14% | 10% | 0% | 0% | 17% | 0 | ❌ 19 errors |
| torvon | no python support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
