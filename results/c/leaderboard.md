# Leaderboard: C

Corpus `ff7eeb0bb4cf` · 38 cases, 36 labelled assets · run 2026-12-17T10:19:52Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| codeql | 2.27.7 · experimental crypto inventory | 93% | 39% | 55% | 50% | 25% | 17% | 0% | 0 | — |
| regex-baseline | repo | 76% | 36% | 49% | 42% | 0% | 33% | 50% | 4 | — |
| semgrep | no c support | | | | | | | | | |
| cryptosweep | no c support | | | | | | | | | |
| cbomkit | no c support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
