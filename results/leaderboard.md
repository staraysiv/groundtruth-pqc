# Leaderboard

Corpus `fd646d8ac176` · 26 cases, 23 labelled assets · run 2026-12-17T02:30:52Z

| Scanner | Version | Precision | Recall | F1 | direct recall | alias recall | wrapper recall | runtime-config recall | Negative FPs |
|---|---|---|---|---|---|---|---|---|---|
| regex-baseline | repo | 68% | 65% | 67% | 67% | 50% | 80% | 50% | 7 |
| semgrep | 1.189.0 · rules bcee624 | 100% | 30% | 47% | 33% | 50% | 20% | 0% | 0 |

Precision, recall and F1 count every labelled asset. Per-category columns are recall; negative cases have no assets, so they report false positives instead.
