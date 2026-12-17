# Architecture

groundtruth-pqc scores cryptographic inventory scanners against an answer key. Every scanner runs on the same labelled test cases. Its output is turned into a common shape and compared with the labels, and the results are published as a leaderboard.

```mermaid
flowchart LR
    subgraph CORPUS["1. Answer key (corpus/)"]
        direction TB
        C1["Test cases<br/>small programs per language"]
        C2["labels.yaml<br/>expected crypto assets per case"]
        C3["Categories<br/>direct · wrapper · alias ·<br/>runtime config · negative"]
        C1 --- C2 --- C3
    end

    subgraph RUN["2. Harness (harness/)"]
        direction TB
        R1["Runner<br/>pinned scanner versions,<br/>one container per scanner"]
        R2["Adapters<br/>one per scanner:<br/>CBOMkit · Semgrep · cryptosweep ·<br/>regex baseline · ..."]
        R1 --> R2
    end

    subgraph SCORE["3. Scoring (scoring/)"]
        direction TB
        S1["Normalizer<br/>CBOM / SARIF / JSON →<br/>canonical asset tuples"]
        S2["Matcher<br/>file · line window ·<br/>algorithm family · primitive"]
        S3["Metrics<br/>precision · recall · F1<br/>per category"]
        S4["CBOM validator<br/>CycloneDX schema check"]
        S1 --> S2 --> S3
        S1 --> S4
    end

    subgraph OUT["4. Results (results/)"]
        direction TB
        O1["results.json<br/>raw per-case outcomes"]
        O2["Leaderboard<br/>markdown + HTML"]
        O3["Run manifest<br/>tool versions · corpus hash ·<br/>timestamps"]
    end

    CORPUS -->|"cases"| RUN
    RUN -->|"raw scanner output"| SCORE
    CORPUS -->|"labels"| SCORE
    SCORE --> OUT
```

## Components

| Stage | What it does | Design decision |
|---|---|---|
| **Answer key** | Labelled test programs. Each case lists every crypto asset it contains (algorithm, primitive, location). | Labels are written by hand, independently of any scanner. A tool's own output is never used as the answer key, because that hides its misses (the survey, arXiv:2612.11211). |
| **Categories** | *direct* calls, *wrapper* (crypto behind a helper function), *alias* (renamed imports, misleading names), *runtime config* (algorithm chosen from config or environment), *negative* (crypto words in comments or strings, no real use). | Negative cases make false positives measurable, and per-category scores show *where* each tool breaks. |
| **Runner** | Runs each scanner at a pinned version, one isolated container per scanner, with network access off. | Pinned and isolated runs mean anyone can reproduce the leaderboard. |
| **Adapters** | Invoke one scanner and collect its native output. | Adding a scanner means writing one adapter. Nothing else changes. |
| **Normalizer** | Converts CBOM, SARIF or tool-specific JSON into canonical tuples: `(file, line, algorithm_family, primitive)`. | Scanners are compared on what they found, not on their output format. |
| **Matcher** | Pairs each finding with a label. A match needs the same file, the same algorithm family, and a line within a small window. | A line window allows for multi-line calls. Algorithm families (e.g. `RSA`, `ECDSA`, `ML-KEM`) avoid penalising naming differences. |
| **Metrics** | True positives, false positives and misses give precision, recall and F1, overall and per category. | Misses are counted against the full answer key, so recall has a real denominator. |
| **CBOM validator** | Checks each scanner's CBOM against the CycloneDX schema. | Valid output is scored separately from finding crypto correctly. |
| **Results** | Raw outcomes, a leaderboard, and a manifest of tool versions and the corpus hash. | Every published number traces back to a specific run. |

## Scope

- **First version:** Python corpus, 3 scanners plus the regex baseline (`cryptoscan.py`).
- **Later:** Java (to compare with CryptoAPI-Bench), Go, C, and binaries.
- **Out of scope:** TLS endpoint scanning, which [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) already covers.
