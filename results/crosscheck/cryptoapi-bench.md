# Cross-check: CryptoAPI-Bench

CryptoAPI-Bench `e6b6b50`, 67 algorithm-choice cases, labels from its own answer key. A case counts as found when the scanner reports the labelled algorithm family anywhere in the case's files (recall only). Versions: codeql 2.27.7 · experimental crypto inventory, cbomkit action v2.4.0 · sha256:e8a8cfbfbfe4, torvon 0.1.2, cryptoscan 1.5.0, regex-baseline repo, pqc-cbom-scan 0.3.0 · `29c5aa6`, oqs-scanner v2.2.1 · ast-grep 0.51.4, cipherscope 0.3.0, pqblocks-scan 0.1.0, cryptosweep 0.2.0 · 57e542a, pqswitch 1.0.10, semgrep 1.189.0 · rules bcee624, qcbom-scanner 0.1.1.

## By CryptoAPI-Bench section

| section | cases | codeql | cbomkit | torvon | cryptoscan | regex-baseline | pqc-cbom-scan | oqs-scanner | cipherscope | pqblocks-scan | cryptosweep | pqswitch | semgrep | qcbom-scanner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| basic | 13 | 9/13 | 12/13 | 13/13 | 8/13 | 5/13 | 5/13 | 13/13 | 9/13 | 2/13 | 7/13 | 1/13 | 8/13 | 1/13 |
| interprocedural (2 methods) | 11 | 9/11 | 10/11 | 11/11 | 6/11 | 5/11 | 5/11 | 2/11 | 2/11 | 2/11 | 1/11 | 2/11 | 0/11 | 1/11 |
| interprocedural (3+ methods) | 11 | 9/11 | 7/11 | 11/11 | 6/11 | 5/11 | 5/11 | 2/11 | 2/11 | 2/11 | 1/11 | 2/11 | 0/11 | 1/11 |
| field sensitive | 10 | 8/10 | 1/10 | 1/10 | 5/10 | 4/10 | 4/10 | 1/10 | 1/10 | 2/10 | 0/10 | 2/10 | 0/10 | 0/10 |
| interprocedural + field sensitive | 11 | 7/11 | 2/11 | 2/11 | 6/11 | 5/11 | 5/11 | 2/11 | 2/11 | 2/11 | 1/11 | 1/11 | 0/11 | 1/11 |
| multiple classes | 11 | 9/11 | 10/11 | 2/11 | 6/11 | 5/11 | 5/11 | 2/11 | 2/11 | 2/11 | 1/11 | 2/11 | 0/11 | 1/11 |
| **all** | 67 | **51/67** | **42/67** | **40/67** | **37/67** | **29/67** | **29/67** | **22/67** | **18/67** | **12/67** | **11/67** | **10/67** | **8/67** | **5/67** |

## By weakness

| group | cases | codeql | cbomkit | torvon | cryptoscan | regex-baseline | pqc-cbom-scan | oqs-scanner | cipherscope | pqblocks-scan | cryptosweep | pqswitch | semgrep | qcbom-scanner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ECB mode | 6 | 6/6 | 6/6 | 6/6 | 6/6 | 0/6 | 0/6 | 6/6 | 6/6 | 0/6 | 0/6 | 0/6 | 1/6 | 0/6 |
| broken cipher | 30 | 30/30 | 20/30 | 15/30 | 12/30 | 12/30 | 12/30 | 5/30 | 3/30 | 0/30 | 3/30 | 0/30 | 4/30 | 0/30 |
| weak RSA | 5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 0/5 | 5/5 | 0/5 | 1/5 | 5/5 |
| broken hash | 24 | 10/24 | 9/24 | 12/24 | 12/24 | 12/24 | 12/24 | 4/24 | 2/24 | 12/24 | 3/24 | 10/24 | 2/24 | 0/24 |
| broken MAC | 2 | 0/2 | 2/2 | 2/2 | 2/2 | 0/2 | 0/2 | 2/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| **all** | 67 | **51/67** | **42/67** | **40/67** | **37/67** | **29/67** | **29/67** | **22/67** | **18/67** | **12/67** | **11/67** | **10/67** | **8/67** | **5/67** |
