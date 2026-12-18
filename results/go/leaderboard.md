# Leaderboard: Go

Corpus `fcde4c24830c` · 51 cases, 56 labelled assets · run 2026-12-18T01:03:19Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cryptoscan | 1.5.0 | 86% | 57% | 69% | 55% | 83% | 50% | 50% | 0 | ✅ |
| cipherscope | 0.3.0 | 100% | 45% | 62% | 50% | 17% | 67% | 0% | 0 | — |
| pqblocks-scan | 0.1.0 | 83% | 45% | 58% | 42% | 67% | 50% | 25% | 5 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 34% | 51% | 45% | 0% | 17% | 0% | 0 | ✅ |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 82% | 32% | 46% | 25% | 67% | 50% | 25% | 4 | ✅ |
| regex-baseline | repo | 70% | 34% | 46% | 25% | 67% | 67% | 25% | 4 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 27% | 42% | 35% | 0% | 17% | 0% | 0 | ✅ |
| pqswitch | 1.0.10 | 100% | 18% | 30% | 10% | 67% | 33% | 0% | 0 | — |
| semgrep | 1.189.0 · rules bcee624 | 86% | 11% | 19% | 12% | 17% | 0% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 100% | 7% | 13% | 8% | 0% | 17% | 0% | 0 | ❌ 16 errors |
| cbomkit | no go support | | | | | | | | | |
| codeql | no go support | | | | | | | | | |
| torvon | no go support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
