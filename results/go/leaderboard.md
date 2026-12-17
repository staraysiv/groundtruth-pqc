# Leaderboard: Go

Corpus `000a3836d46b` · 51 cases, 56 labelled assets · run 2026-12-17T11:38:30Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| regex-baseline | repo | 70% | 34% | 46% | 25% | 67% | 67% | 25% | 4 | — |
| cryptosweep | 0.2.0 · 57e542a | 100% | 27% | 42% | 35% | 0% | 17% | 0% | 0 | ✅ |
| semgrep | 1.189.0 · rules bcee624 | 86% | 11% | 19% | 12% | 17% | 0% | 0% | 0 | — |
| cbomkit | no go support | | | | | | | | | |
| codeql | no go support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
