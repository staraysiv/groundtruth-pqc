# Leaderboard: C

Corpus `2a2c3dbc19af` · 101 cases, 109 labelled assets · run 2026-12-18T01:09:15Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| pqblocks-scan | 0.1.0 | 89% | 44% | 59% | 45% | 56% | 17% | 67% | 6 | ✅ |
| cipherscope | 0.3.0 | 100% | 27% | 42% | 30% | 33% | 8% | 0% | 0 | — |
| cryptoscan | 1.5.0 | 86% | 22% | 35% | 20% | 22% | 25% | 50% | 2 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 18% | 31% | 23% | 0% | 8% | 0% | 0 | ✅ |
| codeql | 2.27.7 · experimental crypto inventory | 76% | 17% | 28% | 21% | 11% | 8% | 0% | 0 | — |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 78% | 17% | 27% | 13% | 22% | 17% | 50% | 5 | ✅ |
| regex-baseline | repo | 68% | 16% | 25% | 15% | 0% | 17% | 50% | 4 | — |
| pqswitch | 1.0.10 | 100% | 3% | 5% | 2% | 0% | 8% | 0% | 0 | — |
| semgrep | no c support | | | | | | | | | |
| cryptosweep | no c support | | | | | | | | | |
| cbomkit | no c support | | | | | | | | | |
| qcbom-scanner | no c support | | | | | | | | | |
| torvon | no c support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
