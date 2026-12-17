# Cross-check: CryptoAPI-Bench

CryptoAPI-Bench `e6b6b50`, 67 algorithm-choice cases, labels from its own answer key. A case counts as found when the scanner reports the labelled algorithm family anywhere in the case's files (recall only). Versions: codeql 2.27.7 · experimental crypto inventory, cbomkit action v2.4.0 · sha256:e8a8cfbfbfe4, regex-baseline repo, cryptosweep 0.2.0 · 57e542a, semgrep 1.189.0 · rules bcee624.

## By CryptoAPI-Bench section

| section | cases | codeql | cbomkit | regex-baseline | cryptosweep | semgrep |
|---|---|---|---|---|---|---|
| basic | 13 | 9/13 | 12/13 | 5/13 | 7/13 | 8/13 |
| interprocedural (2 methods) | 11 | 9/11 | 10/11 | 5/11 | 1/11 | 0/11 |
| interprocedural (3+ methods) | 11 | 9/11 | 7/11 | 5/11 | 1/11 | 0/11 |
| field sensitive | 10 | 8/10 | 1/10 | 4/10 | 0/10 | 0/10 |
| interprocedural + field sensitive | 11 | 7/11 | 2/11 | 5/11 | 1/11 | 0/11 |
| multiple classes | 11 | 9/11 | 10/11 | 5/11 | 1/11 | 0/11 |
| **all** | 67 | **51/67** | **42/67** | **29/67** | **11/67** | **8/67** |

## By weakness

| group | cases | codeql | cbomkit | regex-baseline | cryptosweep | semgrep |
|---|---|---|---|---|---|---|
| ECB mode | 6 | 6/6 | 6/6 | 0/6 | 0/6 | 1/6 |
| broken cipher | 30 | 30/30 | 20/30 | 12/30 | 3/30 | 4/30 |
| weak RSA | 5 | 5/5 | 5/5 | 5/5 | 5/5 | 1/5 |
| broken hash | 24 | 10/24 | 9/24 | 12/24 | 3/24 | 2/24 |
| broken MAC | 2 | 0/2 | 2/2 | 0/2 | 0/2 | 0/2 |
| **all** | 67 | **51/67** | **42/67** | **29/67** | **11/67** | **8/67** |
