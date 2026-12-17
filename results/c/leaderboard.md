# Leaderboard: C

Corpus `000a3836d46b` · 64 cases, 66 labelled assets · run 2026-12-17T11:38:34Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| codeql | 2.27.7 · experimental crypto inventory | 93% | 21% | 35% | 25% | 17% | 11% | 0% | 0 | — |
| regex-baseline | repo | 65% | 23% | 34% | 23% | 0% | 22% | 67% | 4 | — |
| semgrep | no c support | | | | | | | | | |
| cryptosweep | no c support | | | | | | | | | |
| cbomkit | no c support | | | | | | | | | |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead. Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).
