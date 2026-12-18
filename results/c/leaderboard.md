# Leaderboard: C

Corpus `760947ec9c05` · 101 cases, 112 labelled assets · run 2026-12-18T01:03:19Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| pqblocks-scan | 0.1.0 | 83% | 44% | 57% | 45% | 56% | 17% | 67% | 6 | ✅ |
| cipherscope | 0.3.0 | 100% | 26% | 41% | 29% | 33% | 8% | 0% | 0 | — |
| cryptoscan | 1.5.0 | 86% | 21% | 34% | 19% | 22% | 25% | 50% | 2 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 18% | 30% | 22% | 0% | 8% | 0% | 0 | ✅ |
| codeql | 2.27.7 · experimental crypto inventory | 77% | 18% | 29% | 21% | 11% | 8% | 0% | 0 | — |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 78% | 16% | 27% | 13% | 22% | 17% | 50% | 5 | ✅ |
| regex-baseline | repo | 68% | 15% | 25% | 14% | 0% | 17% | 50% | 4 | — |
| pqswitch | 1.0.10 | 100% | 3% | 5% | 2% | 0% | 8% | 0% | 0 | — |
| semgrep | no c support | | | | | | | | | |
| cryptosweep | no c support | | | | | | | | | |
| cbomkit | no c support | | | | | | | | | |
| qcbom-scanner | no c support | | | | | | | | | |
| torvon | no c support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
