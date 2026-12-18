# Leaderboard: C

Corpus `0425f4ff1541` · 87 cases, 93 labelled assets · run 2026-12-18T00:24:00Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| pqblocks-scan | 0.1.0 | 79% | 40% | 53% | 40% | 62% | 18% | 50% | 6 | ✅ |
| cipherscope | 0.3.0 | 100% | 31% | 48% | 36% | 38% | 9% | 0% | 0 | — |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 22% | 35% | 27% | 0% | 9% | 0% | 0 | ✅ |
| cryptoscan | 1.5.0 | 91% | 22% | 35% | 19% | 25% | 18% | 75% | 2 | ✅ |
| codeql | 2.27.7 · experimental crypto inventory | 93% | 15% | 26% | 17% | 12% | 9% | 0% | 0 | — |
| regex-baseline | repo | 65% | 16% | 26% | 16% | 0% | 18% | 50% | 4 | — |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 71% | 13% | 22% | 10% | 25% | 9% | 50% | 5 | ✅ |
| pqswitch | 1.0.10 | 100% | 3% | 6% | 3% | 0% | 9% | 0% | 0 | — |
| semgrep | no c support | | | | | | | | | |
| cryptosweep | no c support | | | | | | | | | |
| cbomkit | no c support | | | | | | | | | |
| qcbom-scanner | no c support | | | | | | | | | |
| torvon | no c support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
