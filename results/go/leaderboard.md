# Leaderboard: Go

Corpus `000a3836d46b` · 51 cases, 56 labelled assets · run 2026-12-17T11:51:48Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| cryptoscan | 1.5.0 | 86% | 57% | 69% | 55% | 83% | 50% | 50% | 0 | ✅ |
| cipherscope | 0.3.0 | 100% | 45% | 62% | 50% | 17% | 67% | 0% | 0 | — |
| oqs-scanner | v2.2.1 · ast-grep 0.51.4 | 100% | 34% | 51% | 45% | 0% | 17% | 0% | 0 | ✅ |
| regex-baseline | repo | 70% | 34% | 46% | 25% | 67% | 67% | 25% | 4 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 27% | 42% | 35% | 0% | 17% | 0% | 0 | ✅ |
| pqswitch | 1.0.10 | 100% | 18% | 30% | 10% | 67% | 33% | 0% | 0 | — |
| semgrep | 1.189.0 · rules bcee624 | 86% | 11% | 19% | 12% | 17% | 0% | 0% | 0 | — |
| cbomkit | no go support | | | | | | | | | |
| codeql | no go support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
