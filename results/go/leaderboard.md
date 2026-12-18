# Leaderboard: Go

Corpus `f4a7938a2f44` · 64 cases, 70 labelled assets · run 2026-12-18T20:52:09Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cryptoscan | 1.5.0 | 84% | 54% | 66% | 51% | 86% | 57% | 43% | 2 | ✅ |
| pqblocks-scan | 0.1.0 | 79% | 49% | 60% | 51% | 57% | 43% | 29% | 9 | ✅ |
| cipherscope | 0.3.0 | 100% | 39% | 56% | 45% | 14% | 57% | 0% | 0 | — |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 80% | 34% | 48% | 27% | 71% | 57% | 29% | 6 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 31% | 48% | 41% | 0% | 29% | 0% | 0 | ✅ |
| regex-baseline | repo | 70% | 27% | 39% | 20% | 57% | 57% | 14% | 4 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 21% | 35% | 29% | 0% | 14% | 0% | 0 | ✅ |
| pqswitch | 1.0.10 | 100% | 14% | 25% | 8% | 57% | 29% | 0% | 0 | — |
| semgrep | 1.189.0 · rules bcee624 | 86% | 9% | 16% | 10% | 14% | 0% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 100% | 6% | 11% | 6% | 0% | 14% | 0% | 0 | ❌ 18 errors |
| cbomkit | no go support | | | | | | | | | |
| codeql | no go support | | | | | | | | | |
| torvon | no go support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
