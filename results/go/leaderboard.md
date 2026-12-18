# Leaderboard: Go

Corpus `8461b0f6d0d5` · 53 cases, 58 labelled assets · run 2026-12-18T01:09:14Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cryptoscan | 1.5.0 | 86% | 55% | 67% | 55% | 83% | 50% | 33% | 0 | ✅ |
| cipherscope | 0.3.0 | 100% | 43% | 60% | 50% | 17% | 67% | 0% | 0 | — |
| pqblocks-scan | 0.1.0 | 83% | 43% | 57% | 42% | 67% | 50% | 17% | 5 | ✅ |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 33% | 49% | 45% | 0% | 17% | 0% | 0 | ✅ |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 82% | 31% | 45% | 25% | 67% | 50% | 17% | 4 | ✅ |
| regex-baseline | repo | 70% | 33% | 45% | 25% | 67% | 67% | 17% | 4 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 26% | 41% | 35% | 0% | 17% | 0% | 0 | ✅ |
| pqswitch | 1.0.10 | 100% | 17% | 29% | 10% | 67% | 33% | 0% | 0 | — |
| semgrep | 1.189.0 · rules bcee624 | 86% | 10% | 18% | 12% | 17% | 0% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 100% | 7% | 13% | 8% | 0% | 17% | 0% | 0 | ❌ 18 errors |
| cbomkit | no go support | | | | | | | | | |
| codeql | no go support | | | | | | | | | |
| torvon | no go support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
