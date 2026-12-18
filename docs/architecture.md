# Architecture

groundtruth-pqc scores cryptographic inventory scanners against an answer key. Every scanner runs on the same labelled test cases. Its output is turned into a common shape and compared with the labels, and the results are published as a leaderboard.

```mermaid
flowchart LR
    subgraph CORPUS["1. Answer key (corpus/)"]
        direction TB
        C1["Test cases<br/>small programs per language"]
        C2["labels/LANG.json<br/>expected assets, kept outside the corpus"]
        C3["Categories<br/>direct · wrapper · alias ·<br/>runtime config · negative"]
        C1 --- C2 --- C3
    end

    subgraph RUN["2. Harness (harness/)"]
        direction TB
        R1["Runner<br/>pinned scanner versions,<br/>one container per scanner"]
        R2["Adapters<br/>one per scanner:<br/>CBOMkit · Semgrep · cryptosweep · CodeQL ·<br/>Open Quantum Secure · cipherscope ·<br/>CryptoScan · PQSwitch · qcbom-scanner ·<br/>pqc-cbom-scan · Torvon · PQBlocks ·<br/>regex baseline"]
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
| **Answer key** | Test programs in `corpus/`; every crypto asset is listed in `labels/<lang>.json` (family, primitive, location). Each location is an *anchor*, a unique piece of code on the line, so labels survive edits. An asset sits on the line where its algorithm is chosen: the call, or the literal or config value that picks it. *Optional* assets are implied by another (SHA-512 inside Ed25519): reporting one is not a false positive, and missing it is not a miss. | Labels are written by hand, independently of any scanner. A tool's own output is never used as the answer key, because that hides its misses (the survey, arXiv:2612.11211). |
| **Categories** | *direct* calls, *wrapper* (crypto behind a helper function), *alias* (renamed imports, misleading names), *runtime config* (algorithm chosen from config or environment), *negative* (crypto words in comments or strings, no real use). | Negative cases make false positives measurable, and per-category scores show *where* each tool breaks. |
| **Runner** | Runs each scanner at a pinned version, all scanners and languages in parallel; `--scanners` reruns some and keeps the others' stored results when the corpus hash matches. CBOMkit, cryptosweep and Torvon run in Docker with `--network none` and the corpus read-only; Semgrep runs from a project venv with metrics off and rules pinned to a commit; the regex baseline runs in-process. CBOMkit only scans code inside a project, so its adapter scans a temporary copy dressed as one: a minimal `pyproject.toml` for Python; a `pom.xml`, Maven layout and classes compiled with the JDK in the CBOMkit image for Java. The corpus itself is identical for every scanner. Open Quantum Secure, cipherscope, CryptoScan, PQSwitch, qcbom-scanner, pqc-cbom-scan and PQBlocks cbom-scanner run on the host from checksum-verified release files, with no network targets and Open Quantum Secure limited to its own engines with `--offline`. CodeQL runs on the host and traces one javac call for all Java cases and one clang call per C header set, naming the real compiler and SDK because its tracer can't follow macOS's xcrun shim or SIP-protected `/bin/sh`. | Pinned and isolated runs mean anyone can reproduce the leaderboard. |
| **Adapters** | Invoke one scanner and collect its native output. | Adding a scanner means writing one adapter. Nothing else changes. |
| **Normalizer** | Converts CBOM, SARIF or tool-specific JSON into canonical tuples: `(file, line, algorithm_family, primitive)`. | Scanners are compared on what they found, not on their output format. |
| **Matcher** | Pairs each finding with a label one-to-one: same file, same algorithm family, line within ±1. Duplicate findings count once; an extra finding of an algorithm already credited in the same file (e.g. the import line) is *redundant*, neither TP nor FP. | A line window allows for multi-line calls. Algorithm families (e.g. `RSA`, `EC`, `ML-KEM`) avoid penalising naming differences. The redundancy rule keeps inventories that report imports as well as calls from being punished. |
| **Metrics** | True positives, false positives and misses give precision, recall and F1, overall and per category. | Misses are counted against the full answer key, so recall has a real denominator. |
| **CBOM validator** | Checks each scanner's CBOM against the CycloneDX schema. | Valid output is scored separately from finding crypto correctly. |
| **App** | `python3 -m app`: a server on 127.0.0.1 (standard library only) with a React + TypeScript front end (`app/web`, built into `app/static` and committed), to browse the stored results case by case and to score an uploaded CBOM or SARIF file with the same matcher. Its score history (`app/history.py`) reads every past version of `results/` from git in one `git cat-file --batch` call and explains each move by comparing scanner version, answer-key hash and the case set. | Anyone can check a scanner without installing the harness, any scanner or Node. |
| **CI gate** | `python3 -m scoring.gate` (standard library only) scores a scan with the same matcher, checks thresholds and a stored baseline, and writes JUnit, JSON and Markdown reports; `action.yml`, `ci/gitlab/groundtruth-gate.yml` and the `Dockerfile` wrap it. Reading scanner output (`scoring/ingest.py`) is shared with the app. | The answer key becomes a regression test for a scanner: a build fails on the exact asset it stopped finding. |
| **Results** | Raw outcomes, a leaderboard, and a manifest of tool versions and the corpus hash. | Every published number traces back to a specific run. |

## Scope

- **First version:** Python corpus, 3 scanners plus the regex baseline (`cryptoscan.py`).
- **Now:** 318 cases. Python; Java (standard JCA, Bouncy Castle 1.87, Spring Security Crypto, three JWT libraries and Google Tink), each case its own package so Java tools see 79 distinct cases, with the pinned jars (`harness/fetch_java_deps.sh`) on CBOMkit's classpath; Go (1.27 standard library, `golang.org/x/crypto`, Cloudflare CIRCL and Google Tink, one module, `go vet` in the self-checks); and C (OpenSSL 3.5, libsodium, wolfSSL, mbedTLS 4, liboqs and BoringSSL, one program per case, syntax-checked by clang against the header trees in `C_INCLUDES`).
- **Cross-check:** CryptoAPI-Bench's 67 algorithm-choice cases, scored per case with its authors' labels (`crosscheck/`).
- **Later:** more C and Go libraries, and binaries.
- **Out of scope:** TLS endpoint scanning, which [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) already covers.
