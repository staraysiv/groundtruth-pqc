<div align="center">

<img src="docs/preview/hero.svg" alt="groundtruth-pqc: answer key, harness, scoring, leaderboard" width="100%">

### Scanners make claims. groundtruth-pqc checks them.

**The answer key for post-quantum cryptography scanners.**<br>
An open, reproducible accuracy benchmark for tools that find crypto in source code and report it as a CycloneDX CBOM.

![status](https://img.shields.io/badge/status-v0.22%20%C2%B7%20Python%20%C2%B7%20Java%20%C2%B7%20Go%20%C2%B7%20C%20%C2%B7%2013%20scanners-orange)
![scope](https://img.shields.io/badge/scope-source%20code%20crypto%20discovery-0a8c99)
![output](https://img.shields.io/badge/scores-CycloneDX%20CBOM-2ea44f)
![python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![java](https://img.shields.io/badge/java-JCA%20%C2%B7%20Bouncy%20Castle%20%C2%B7%20Spring%20%C2%B7%20JWT-b07219)
![go](https://img.shields.io/badge/go-1.27%20stdlib-00ADD8)
![c](https://img.shields.io/badge/c-OpenSSL%203.5-555555)
![license](https://img.shields.io/badge/license-Apache--2.0-blue)

</div>

---

Post-quantum migration starts with an inventory, and more than 20 open-source scanners now promise one. They detect RSA and ECC, emit CBOMs, and score your "quantum readiness". **Nobody measures whether they're right.** groundtruth-pqc gives them an answer key and publishes the score.

## Try it locally

<img src="docs/demo.gif" alt="The groundtruth-pqc app: overview, leaderboard, cases, a case's source with what each scanner found, score history with why each score moved, and scoring an uploaded CBOM" width="100%">

The app runs on any machine with Python 3.10 or later (macOS, Linux, Windows): nothing to install, no packages, no network. (With `pip install jsonschema` it also checks an uploaded CBOM against the CycloneDX schema.)

```bash
git clone https://github.com/staraysiv/groundtruth-pqc.git
cd groundtruth-pqc
python3 -m app        # opens http://127.0.0.1:8765; --port to change it, --no-browser to skip opening
```

**How to use it**

1. **Overview.** F1 for every scanner in every language, as a chart per language and as one table, plus the cross-check.
2. **Leaderboards** (sidebar). Precision, recall, recall per category, false alarms on negative cases and CBOM validity for one language. Click a column header to sort; *Export CSV* downloads the table as you see it.
3. **Cases** (sidebar). All 318 test programs. Filter by algorithm, category or language; "Found by" shows how many scanners found each one. Open a case to see its source with the answer key's lines highlighted, and pick a scanner on the left to see what it reported on each line (green: matched an asset, red: false alarm, amber: a name that maps to no algorithm) and what it missed.
4. **Score history** (sidebar). Each scanner's F1 at every benchmark release that changed its result, from the git history of `results/`, and your own scanner's gate runs with `python3 -m app --gate-history FILE` (written by `python3 -m scoring.gate --history FILE`). Every move says why: the answer key changed (and by how many cases), the scanner changed, your commit, or none of these, with the assets it stopped or started finding, each linked to its case.
5. **Score your scanner.** Run your scanner on `corpus/` (or `corpus/<lang>/`), save its CycloneDX CBOM or SARIF output, and drop the file on the page. You get precision, recall and F1, the rank it would take on the leaderboard, and the result for every case, exportable as CSV. *Try a sample CBOM* shows the flow with PQBlocks cbom-scanner's output.
6. **Search** from any screen: press `/` or Ctrl+K (⌘K on a Mac) and type a case, an algorithm such as ML-KEM, or a scanner.

Reported paths can be absolute, relative or `file://` URIs, from any operating system, as long as they contain the case folder; language is detected from them, or pick it. If something goes wrong (the app was stopped, a link points nowhere, a file isn't a CBOM or SARIF) the page says what happened and how to fix it, with a *Try again* button. Everything works from the keyboard. The app listens on 127.0.0.1 only, refuses requests addressed to any other host name, reads nothing outside the repository and sends nothing anywhere. Refresh the demo with `python3 app/record_demo.py` (needs Chrome and Pillow).

**Working on the app.** The front end is a React + TypeScript app in `app/web`, built with Vite into `app/static`. The build is committed, so running the app needs only Python; changing it needs Node 20 or later:

```bash
python3 -m app --no-browser &      # the API, on port 8765
cd app/web && npm ci               # pinned versions from package-lock.json
npm run dev                        # http://127.0.0.1:5173, reloads as you edit; /api goes to the Python app
npm test                           # component tests
npm run build                      # type-check, then write app/static: commit it with your change
```

## Use it in CI/CD

`python3 -m scoring.gate` fails a build when a crypto scanner misses too much, raises too many false alarms, or got worse than a stored baseline, and names each asset it lost. It comes as a GitHub Action (`action.yml`), a GitLab CI template and a Docker image, with JUnit, JSON and Markdown reports. `--overlay` adds your organisation's own private cases to the public ones. See [docs/ci.md](docs/ci.md).

```bash
python3 -m scoring.gate scan.cdx.json --min-recall 40% --max-false-alarms 5 --baseline ci/groundtruth-baseline.json
```

## What GROUND is

> **G**raded **R**eproducible **O**pen **U**nbiased **N**egative-aware **D**iscovery benchmark

Every letter is a design constraint the benchmark is built around:

- **G — Graded:** scanners are scored per category (direct calls, wrappers, aliases, runtime config), not with one vanity number. You see *where* a tool breaks.
- **R — Reproducible:** every scanner runs at a pinned version in its own container with the network off. Every published number traces to a run manifest with tool versions and a corpus hash.
- **O — Open:** corpus, labels, harness and scoring are all public. Anyone can rerun the leaderboard or add a scanner with a single adapter.
- **U — Unbiased:** labels are written by hand, independently of any scanner. A tool's own output is never used as the answer key, because that hides what it missed.
- **N — Negative-aware:** the corpus includes cases with crypto words but no real crypto (comments, strings, misleading names), so false positives are measured, not guessed.
- **D — Discovery:** the target is cryptographic *discovery*, the first step of every post-quantum migration. You can't migrate what you haven't found.

## Why groundtruth-pqc?

- **The gap is documented.** A 2026 survey of cryptographic asset discovery ([arXiv:2612.11211](https://arxiv.org/abs/2612.11211)) found no head-to-head accuracy comparison of code-level CBOM or post-quantum scanners. It calls for benchmarks with known answers, empty cases, and crypto hidden behind wrappers and aliases.
- **The TLS side proved it matters.** [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) ([arXiv:2612.05462](https://arxiv.org/abs/2612.05462)) found real reporting errors in widely used TLS scanners. Source code has no equivalent yet.
- **Recall with a real denominator.** Misses are counted against the full answer key, not against what a tool chose to report.
- **False positives are measured.** Negative cases show which tools flag the word "RSA" in a comment.
- **Format is scored separately from finding crypto.** A valid CycloneDX CBOM that misses half the crypto shouldn't look good, and neither should accurate findings in a broken CBOM.
- **Built for maintainers too.** Scanner authors get a regression suite and a public score to improve against.

## How it compares

An honest comparison. These projects are good at what they do; groundtruth-pqc covers the part none of them does.

| | groundtruth-pqc | [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) | CryptoAPI-Bench | Scanner READMEs |
|---|---|---|---|---|
| What it tests | code-level crypto inventory scanners | TLS scanners' ML-KEM reporting | Java crypto-API misuse detectors | — |
| Post-quantum inventory focus | ✅ ML-KEM, ML-DSA, SLH-DSA, Falcon and hybrid cases | ✅ key exchange only | — | ✅ claimed |
| Source code | ✅ Python, Java, Go and C; cross-checked against CryptoAPI-Bench | — | ✅ Java | ✅ claimed |
| CBOM output scored | ✅ CycloneDX validity | — | — | — |
| Wrapper and alias cases | ✅ dedicated categories | — | partial | — |
| Negative cases | ✅ dedicated category | — | — | — |
| Independent of the tools scored | ✅ | ✅ | ✅ | — self-reported |
| Maturity | working: 318 cases, 13 scanners scored, results reproducible | ✅ released dataset | ✅ established (2019) | varies |

## A look around

<table>
  <tr>
    <td width="50%"><b>Answer key.</b> Labelled test programs in <code>corpus/</code>, with every crypto asset listed in <code>labels/&lt;lang&gt;.json</code>: algorithm family, primitive, file and line. The labels live outside the scanned folder, so no scanner ever sees the answer key. Five categories: direct, wrapper, alias, runtime config, negative.</td>
    <td width="50%"><b>Harness.</b> Each scanner runs at a pinned version, in a network-off container where it ships as one, all scanners in parallel. One adapter per scanner; adding a tool touches nothing else.</td>
  </tr>
  <tr>
    <td width="50%"><b>Scoring.</b> CBOM, SARIF or tool-specific JSON becomes canonical <code>(file, line, algorithm_family, primitive)</code> tuples, matched against the labels. Precision, recall and F1, overall and per category.</td>
    <td width="50%"><b>Leaderboard.</b> A reproducible results table plus a run manifest: tool versions, corpus hash, timestamps.</td>
  </tr>
</table>

**F1 by language** (higher is better; — means the scanner doesn't read that language), ranked by the average over all four languages with an unreadable one counting as 0, and cases found on the independent CryptoAPI-Bench cross-check. Full leaderboards, per-category recall and per-library splits are in the collapsed sections below.

<!-- summary -->
| Scanner | Python | Java | Go | C | CryptoAPI-Bench (67) |
|---|---:|---:|---:|---:|---:|
| CryptoScan (CSNP) | **72%** | 52% | **66%** | 35% | 37 |
| PQBlocks cbom-scanner | 57% | 46% | 60% | **59%** | 12 |
| cipherscope | 58% | 37% | 56% | 42% | 18 |
| pqc-cbom-scan | 64% | 36% | 48% | 27% | 29 |
| Open Quantum Secure (oqs-scanner) | 51% | 45% | 48% | 31% | 22 |
| regex baseline | 48% | 32% | 39% | 25% | 29 |
| CodeQL | 46% | 49% | — | 28% | **51** |
| cryptosweep | 42% | 22% | 35% | — | 11 |
| CBOMkit | 21% | **67%** | — | — | 42 |
| Torvon | — | 64% | — | — | 40 |
| Semgrep CE | 25% | 12% | 16% | — | 8 |
| PQSwitch | 14% | 5% | 25% | 5% | 10 |
| qcbom-scanner | 13% | 12% | 11% | — | 5 |
<!-- /summary -->

<details>
<summary><b>Leaderboard: Java</b> (79 cases, 79 labelled assets; standard JCA, Bouncy Castle 1.87, Spring Security Crypto, three JWT libraries and Google Tink 1.24, including ML-DSA and SLH-DSA)</summary>

| Scanner | Version | Precision | Recall | F1 | direct | alias | wrapper | runtime-config | Negative FPs | Valid CBOM | JCA | Bouncy Castle | Spring + JWT | Tink |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CBOMkit | action v2.4.0 | 100% | 51% | 67% | 57% | 75% | 40% | 0% | 0 | ✅ | 26/39 | 14/17 | 0/18 | 0/5 |
| Torvon | 0.1.2 | 100% | 47% | 64% | 59% | 62% | 20% | 0% | 0 | ✅ | 20/39 | 16/17 | 1/18 | 0/5 |
| CryptoScan (CSNP) | 1.5.0 | 76% | 39% | 52% | 35% | 50% | 47% | 43% | 5 | ✅ | 22/39 | 5/17 | 0/18 | 4/5 |
| CodeQL + Java crypto inventory slices | 2.27.7 | 93% | 33% | 49% | 22% | 38% | 53% | 57% | 0 | — | 25/39 | 1/17 | 0/18 | 0/5 |
| PQBlocks cbom-scanner | 0.1.0 | 71% | 34% | 46% | 35% | 25% | 47% | 14% | 11 | ✅ | 17/39 | 8/17 | 0/18 | 2/5 |
| Open Quantum Secure (oqs-scanner) | v2.2.1 · ast-grep 0.51.4 | 100% | 29% | 45% | 43% | 0% | 7% | 14% | 0 | ✅ | 17/39 | 1/17 | 5/18 | 0/5 |
| cipherscope | 0.3.0 | 95% | 23% | 37% | 27% | 25% | 13% | 14% | 0 | — | 17/39 | 1/17 | 0/18 | 0/5 |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 70% | 24% | 36% | 22% | 25% | 40% | 0% | 8 | ✅ | 17/39 | 0/17 | 2/18 | 0/5 |
| regex baseline | this repo | 73% | 20% | 32% | 16% | 25% | 33% | 14% | 6 | — | 15/39 | 1/17 | 0/18 | 0/5 |
| cryptosweep | 0.2.0 · `57e542a` | 100% | 13% | 22% | 18% | 12% | 0% | 0% | 0 | ✅ | 10/39 | 0/17 | 0/18 | 0/5 |
| qcbom-scanner | 0.1.1 | 100% | 6% | 12% | 10% | 0% | 0% | 0% | 0 | ❌ 11 errors | 4/39 | 1/17 | 0/18 | 0/5 |
| Semgrep CE + crypto rules | 1.189.0 · rules `bcee624` | 100% | 6% | 12% | 8% | 12% | 0% | 0% | 0 | — | 5/39 | 0/17 | 0/18 | 0/5 |
| PQSwitch | 1.0.10 | 100% | 3% | 5% | 4% | 0% | 0% | 0% | 0 | — | 2/39 | 0/17 | 0/18 | 0/5 |

The last three columns split recall by library. Spring + JWT covers Spring Security Crypto 7.2.0 (bcrypt, PBKDF2, scrypt, Argon2, `Encryptors`) and jjwt 0.13.0, Auth0 java-jwt 4.6.2 and Nimbus JOSE+JWT 10.11.1 (HS256, RS256, ES256, EdDSA, JWE). A library a scanner has no rules for is a scope gap rather than a detection failure; the benchmark still scores it on the full answer key, because an inventory that misses a library misses its crypto.

</details>

<details>
<summary><b>Leaderboard: Go</b> (64 cases, 70 labelled assets; Go 1.27 standard library, including ML-KEM, ML-DSA and hybrid HPKE, golang.org/x/crypto v0.62.0, Cloudflare CIRCL v1.6.5 and Google Tink v2.9.0)</summary>

| Scanner | Version | Precision | Recall | F1 | direct | alias | wrapper | runtime-config | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| CryptoScan (CSNP) | 1.5.0 | 84% | 54% | 66% | 51% | 86% | 57% | 43% | 2 | ✅ |
| PQBlocks cbom-scanner | 0.1.0 | 79% | 49% | 60% | 51% | 57% | 43% | 29% | 9 | ✅ |
| cipherscope | 0.3.0 | 100% | 39% | 56% | 45% | 14% | 57% | 0% | 0 | — |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 80% | 34% | 48% | 27% | 71% | 57% | 29% | 6 | ✅ |
| Open Quantum Secure (oqs-scanner) | v2.2.1 · ast-grep 0.51.4 | 100% | 31% | 48% | 41% | 0% | 29% | 0% | 0 | ✅ |
| regex baseline | this repo | 70% | 27% | 39% | 20% | 57% | 57% | 14% | 4 | — |
| cryptosweep | 0.2.0 · `57e542a` | 100% | 21% | 35% | 29% | 0% | 14% | 0% | 0 | ✅ |
| PQSwitch | 1.0.10 | 100% | 14% | 25% | 8% | 57% | 29% | 0% | 0 | — |
| Semgrep CE + crypto rules | 1.189.0 · rules `bcee624` | 86% | 9% | 16% | 10% | 14% | 0% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 100% | 6% | 11% | 6% | 0% | 14% | 0% | 0 | ❌ 18 errors |
| CBOMkit | action v2.4.0 | no Go support | | | | | | | | |
| CodeQL | 2.27.7 | no Go crypto query | | | | | | | | |
| Torvon | 0.1.2 | no Go support | | | | | | | | |

On the 16 `golang.org/x/crypto` cases (ChaCha20-Poly1305, Argon2id, bcrypt, scrypt, NaCl box and sign, Curve25519, Blowfish, MD4, SSH key exchange, ciphers and fingerprints) CryptoScan found 9 of 21 assets and cipherscope 6; no tool saw SSH's hybrid `mlkem768x25519-sha256` key exchange.

In Go the package is the algorithm (`crypto/md5`, `crypto/rsa`), so a finding on the import line counts as well as one on the call. Semgrep's precision drops because its one DES rule also reports `des.NewTripleDESCipher` as DES.

</details>

<details>
<summary><b>Leaderboard: C</b> (101 cases, 109 labelled assets; OpenSSL 3.5, including ML-KEM, ML-DSA and the X25519MLKEM768 TLS group, libsodium 1.0.22, wolfSSL 5.9.4, mbedTLS 4.3, liboqs 0.17 and BoringSSL 0.20261208.0)</summary>

| Scanner | Version | Precision | Recall | F1 | direct | alias | wrapper | runtime-config | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| PQBlocks cbom-scanner | 0.1.0 | 89% | 44% | 59% | 45% | 56% | 17% | 67% | 6 | ✅ |
| cipherscope | 0.3.0 | 100% | 27% | 42% | 30% | 33% | 8% | 0% | 0 | — |
| CryptoScan (CSNP) | 1.5.0 | 86% | 22% | 35% | 20% | 22% | 25% | 50% | 2 | ✅ |
| Open Quantum Secure (oqs-scanner) | v2.2.1 · ast-grep 0.51.4 | 100% | 18% | 31% | 23% | 0% | 8% | 0% | 0 | ✅ |
| CodeQL + C/C++ crypto inventory query | 2.27.7 | 76% | 17% | 28% | 21% | 11% | 8% | 0% | 0 | — |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 78% | 17% | 27% | 13% | 22% | 17% | 50% | 5 | ✅ |
| regex baseline | this repo | 68% | 16% | 25% | 15% | 0% | 17% | 50% | 4 | — |
| PQSwitch | 1.0.10 | 100% | 3% | 5% | 2% | 0% | 8% | 0% | 0 | — |
| CBOMkit | action v2.4.0 | no C support | | | | | | | | |
| cryptosweep | 0.2.0 · `57e542a` | no C support | | | | | | | | |
| Semgrep CE + crypto rules | 1.189.0 · rules `bcee624` | no C crypto rules | | | | | | | | |
| qcbom-scanner | 0.1.1 | no C support | | | | | | | | |
| Torvon | 0.1.2 | no C support | | | | | | | | |

| Library | assets | PQBlocks cbom-scanner | cipherscope | CryptoScan (CSNP) | Open Quantum Secure | CodeQL | pqc-cbom-scan | regex baseline | PQSwitch |
|---|---|---|---|---|---|---|---|---|---|
| OpenSSL 3.5 | 36 | 18 | 16 | 12 | 17 | 14 | 9 | 13 | 3 |
| libsodium | 11 | 3 | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| wolfSSL (including ML-KEM and the X25519MLKEM768 group) | 19 | 6 | 3 | 6 | 0 | 0 | 1 | 2 | 0 |
| mbedTLS 4 (PSA Crypto API) | 19 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| liboqs (ML-KEM, ML-DSA, SLH-DSA, Falcon) | 7 | 3 | 3 | 2 | 3 | 0 | 2 | 0 | 0 |
| BoringSSL (ML-KEM, ML-DSA, SLH-DSA, X-Wing, HPKE) | 17 | 11 | 0 | 4 | 0 | 5 | 6 | 2 | 0 |

CodeQL runs its experimental `cpp/quantum-readiness/cbom/all-cryptographic-algorithms` query; its false positives are 3DES reported as DES and BoringSSL's ML-DSA and SLH-DSA calls reported as DSA. It also reports algorithms inside BoringSSL's own headers (`sha2.h`), which the adapter drops as outside the case. CBOMkit, cryptosweep and the Semgrep rules don't read C crypto. An `#include` of a single-algorithm header (`openssl/md5.h`) counts as well as the call. BoringSSL cases are built against BoringSSL's own `openssl/*.h` headers.

</details>

<details>
<summary><b>Leaderboard: Python</b> (74 cases, 68 labelled assets; pyca/cryptography, hashlib, ssl, PyCryptodome, PyNaCl, PyJWT, python-jose, liboqs, bcrypt, argon2-cffi, Google Tink)</summary>

| Scanner | Version | Precision | Recall | F1 | direct | alias | wrapper | runtime-config | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| CryptoScan (CSNP) | 1.5.0 | 88% | 62% | 72% | 61% | 50% | 78% | 57% | 5 | ✅ |
| pqc-cbom-scan | 0.3.0 · `29c5aa6` | 85% | 51% | 64% | 39% | 50% | 89% | 86% | 6 | ✅ |
| cipherscope | 0.3.0 | 100% | 41% | 58% | 59% | 0% | 22% | 0% | 0 | — |
| PQBlocks cbom-scanner | 0.1.0 | 81% | 44% | 57% | 41% | 38% | 78% | 29% | 7 | ✅ |
| Open Quantum Secure (oqs-scanner) | v2.2.1 · ast-grep 0.51.4 | 100% | 34% | 51% | 48% | 0% | 11% | 14% | 0 | ✅ |
| regex baseline | this repo | 77% | 35% | 48% | 30% | 38% | 67% | 29% | 7 | — |
| CodeQL + Python crypto inventory query | 2.27.7 | 79% | 32% | 46% | 25% | 62% | 67% | 0% | 0 | — |
| cryptosweep | 0.2.0 · `57e542a` | 100% | 26% | 42% | 36% | 0% | 11% | 14% | 0 | ✅ |
| Semgrep CE + crypto rules | 1.189.0 · rules `bcee624` | 83% | 15% | 25% | 16% | 25% | 11% | 0% | 0 | — |
| CBOMkit | action v2.4.0 | 100% | 12% | 21% | 16% | 12% | 0% | 0% | 0 | ✅ |
| PQSwitch | 1.0.10 | 83% | 7% | 14% | 5% | 25% | 11% | 0% | 0 | — |
| qcbom-scanner | 0.1.1 | 71% | 7% | 13% | 9% | 0% | 0% | 14% | 0 | ❌ 19 errors |
| Torvon | 0.1.2 | no Python support | | | | | | | | |

Recall by library:

| Library | assets | CryptoScan (CSNP) | pqc-cbom-scan | cipherscope | PQBlocks cbom-scanner | Open Quantum Secure | regex baseline | CodeQL | cryptosweep | Semgrep CE | CBOMkit | PQSwitch | qcbom-scanner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pyca/cryptography | 16 | 12 | 6 | 12 | 4 | 8 | 6 | 6 | 7 | 2 | 8 | 0 | 3 |
| hashlib, hmac, ssl | 22 | 17 | 17 | 7 | 16 | 5 | 14 | 16 | 3 | 5 | 0 | 3 | 0 |
| PyCryptodome | 10 | 5 | 5 | 5 | 4 | 5 | 3 | 0 | 5 | 3 | 0 | 2 | 1 |
| PyNaCl | 4 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| JWT (PyJWT, python-jose) | 7 | 0 | 5 | 0 | 0 | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 1 |
| liboqs (ML-KEM, ML-DSA) | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bcrypt, argon2-cffi | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Google Tink | 5 | 3 | 0 | 1 | 4 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

CodeQL locates pyca/cryptography algorithms at the `import` line rather than the call; in Python an import needn't be used, so those count as misplaced.

</details>

<details>
<summary><b>Cross-check: CryptoAPI-Bench</b> (67 Java cases we didn't write, labelled by their authors)</summary>

[CryptoAPI-Bench](https://github.com/CryptoAPI-Bench/CryptoAPI-Bench) (SecDev 2019) is a Java crypto-misuse benchmark. Its answer key names the weak algorithm in each case, which is an inventory question, so its 67 algorithm-choice cases (broken ciphers and hashes, ECB, weak RSA, weak MACs) make an independent check on our results. Scoring is per case and recall only: a case counts as found if the scanner reports the labelled algorithm anywhere in it.

| CryptoAPI-Bench section | cases | CodeQL | CBOMkit | Torvon | CryptoScan | regex baseline | pqc-cbom-scan | Open Quantum Secure | cipherscope | PQBlocks | cryptosweep | PQSwitch | Semgrep | qcbom-scanner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| basic | 13 | 9 | 12 | 13 | 8 | 5 | 5 | 13 | 9 | 2 | 7 | 1 | 8 | 1 |
| interprocedural (2 methods) | 11 | 9 | 10 | 11 | 6 | 5 | 5 | 2 | 2 | 2 | 1 | 2 | 0 | 1 |
| interprocedural (3+ methods) | 11 | 9 | 7 | 11 | 6 | 5 | 5 | 2 | 2 | 2 | 1 | 2 | 0 | 1 |
| field sensitive | 10 | 8 | 1 | 1 | 5 | 4 | 4 | 1 | 1 | 2 | 0 | 2 | 0 | 0 |
| interprocedural + field sensitive | 11 | 7 | 2 | 2 | 6 | 5 | 5 | 2 | 2 | 2 | 1 | 1 | 0 | 1 |
| multiple classes | 11 | 9 | 10 | 2 | 6 | 5 | 5 | 2 | 2 | 2 | 1 | 2 | 0 | 1 |
| **all** | **67** | **51 (76%)** | **42 (63%)** | **40 (60%)** | **37 (55%)** | **29 (43%)** | **29 (43%)** | **22 (33%)** | **18 (27%)** | **12 (18%)** | **11 (16%)** | **10 (15%)** | **8 (12%)** | **5 (7%)** |

CodeQL leads here but trails CBOMkit on ours, because CryptoAPI-Bench uses only the JCA and our answer key adds Bouncy Castle, Spring and JWT. Torvon follows algorithms through method calls perfectly (35 of 35 basic and interprocedural cases) but loses them in a field (3 of 21) or another class (2 of 11). Open Quantum Secure found all 13 basic cases but only 9 of the other 54, and cipherscope 9 of 13 and 9 of 54: both report an algorithm where a call names it, and lose it once it travels through a method, a field or another class. CryptoScan holds up better (29 of 54). PQBlocks cbom-scanner reads Java by pattern and knows MD5 and SHA-1 but none of the broken ciphers, so it finds the 12 hash cases wherever they sit and nothing else. Regenerate with `.venv/bin/python -m crosscheck.cryptoapi_bench`; full tables are in [`results/crosscheck/`](results/crosscheck/).

</details>

Category columns are recall. Regenerate with `python3 -m harness.run --lang all`, then `python3 -m harness.readme`; per-case results and run manifests are in [`results/`](results/).

**What it shows so far:**
- **No scanner finds most of the crypto.** The best recall in any language is 62% (CryptoScan on Python); in C the leader finds 44%.
- **The language decides who wins.** CryptoScan leads Python (F1 74%) and Go (67%), CBOMkit leads Java (70%, Torvon 67%) and PQBlocks cbom-scanner leads C (59%, cipherscope 42%). No tool is in the top three of every language it reads.
- **Precise tools miss more; text matchers find more and flag more.** Nine of the twelve real scanners raised no false alarm on any negative case. CryptoScan flags algorithm names in log strings (up to 3 per language); pqc-cbom-scan and PQBlocks cbom-scanner match lines against patterns, so like the regex baseline they also flag comments and docs (3–9 per language).
- **Post-quantum code is found by name, not by analysis.** Of 33 post-quantum assets (ML-KEM, ML-DSA, SLH-DSA, Falcon), PQBlocks cbom-scanner found 24 by matching `ml[-_]?kem[-_]?768` and `ml[-_]?dsa[-_]?65` in any text, which also catches 6 of the 7 hybrid key exchanges. CryptoScan found 18, pqc-cbom-scan 16, Open Quantum Secure 11, cipherscope 5, Torvon 4 (every Java one) and CBOMkit 2; CodeQL, cryptosweep, Semgrep, PQSwitch and qcbom-scanner none. Nobody found liboqs's SLH-DSA call or BoringSSL's X-Wing KEM, whose `XWING_*` names mention neither half; only Open Quantum Secure and cipherscope found Falcon.
- **Library coverage is the hidden variable.** On Java's JCA, CBOMkit found 26 of 39 assets and CodeQL 25; on Bouncy Castle, Torvon found 16 of 17 and CBOMkit 14, and nobody else more than 8. In C, cipherscope found 7 of 11 libsodium assets and CryptoScan 6 of 19 wolfSSL ones; only PQBlocks cbom-scanner found anything in mbedTLS 4 (7 of 20, mostly SHA-256 matched inside `PSA_ALG_SHA_256`), and it led BoringSSL (12 of 19), where cipherscope found none. In Python, only CryptoScan found bcrypt and argon2-cffi, and PyNaCl peaked at 1 of 4. A team on a library its scanner doesn't model gets a near-empty inventory with no warning.
- **Crypto behind a framework is nearly invisible.** Spring Security and the JWT libraries pick real algorithms (bcrypt, PBKDF2, HS256, RS256, ES256, AES-GCM) in one readable line. Of their 18 assets, Open Quantum Secure found 5 (JWT signing in jjwt and Nimbus), pqc-cbom-scan 2 and Torvon 1; nobody found Spring Security's password encoders or a JWE encryption algorithm. The libraries call the JCA inside their own jars, where source scanners don't look.
- **Runtime config is mostly missed.** Of 24 config assets (an environment default, a system property, a CLI flag, a config file, a numeric HPKE id), CryptoScan and pqc-cbom-scan found 10 each and PQBlocks cbom-scanner 8; the regex baseline 7, and CodeQL resolved 4 of Java's 6; every other tool found 2 or fewer.
- **Data flow is where analysers split.** On CryptoAPI-Bench, Torvon and CBOMkit follow an algorithm through method calls but lose it in a class field, while CodeQL follows fields but finds fewer basic calls; our seven field-flow cases confirm it. In Go, where the package is named after the algorithm, plain text search goes surprisingly far.
- **Misuse rules are not an inventory.** Semgrep's JWT rules fired twice: once correctly (a token decoded without verification) and once calling an AES-GCM encrypted token "unsigned". Neither names an algorithm.

The corpus is small, so treat these as early signals, not verdicts.

<details>
<summary><b>The five case categories</b>, with examples</summary>

| Category | Example | What it catches |
|---|---|---|
| **direct** | `rsa.generate_private_key(key_size=2048)`, `KeyPairGenerator.getInstance("ML-KEM-768")` | baseline detection |
| **wrapper** | `make_signer()` that calls ECDSA two files away; `new Hasher("SHA-1")` stored in a field | interprocedural reach; in Java also an algorithm carried by a class field |
| **alias** | `import ec as curves`; in Java, `getInstance(FINGERPRINT_ALG)` via a constant | name-based shortcuts |
| **runtime config** | algorithm read from `settings.json`, `crypto.properties` or an environment variable | config-blind tools |
| **negative** | `# TODO: migrate off RSA` in a comment, no crypto call | false positives |

</details>

## How it works

```
┌──────────────────────────────────────────────────────────────────┐
│                        Answer key (corpus/)                      │
│   test programs · labels/*.json · direct/wrapper/alias/config/neg│
└────────────────────┬─────────────────────────────────────────────┘
                     │ cases
┌────────────────────▼─────────────────────────────────────────────┐
│                         Harness (harness/)                       │
│   pinned versions · one container per scanner · network off      │
│   adapters: CBOMkit · CodeQL · Semgrep · cryptosweep · regex     │
└────────────────────┬─────────────────────────────────────────────┘
                     │ raw scanner output            labels ───┐
┌────────────────────▼─────────────────────────────────────────▼───┐
│                         Scoring (scoring/)                       │
│   normalizer → matcher → precision · recall · F1 per category    │
│   CycloneDX schema validator                                     │
└────────────────────┬─────────────────────────────────────────────┘
                     │
┌────────────────────▼─────────────────────────────────────────────┐
│                         Results (results/)                       │
│   results.json · leaderboard (md + html) · run manifest          │
└──────────────────────────────────────────────────────────────────┘
```

Repository layout:

```
corpus/       test programs that scanners scan
labels/       the answer key, kept outside corpus/
harness/      runner + one adapter per scanner
scoring/      normalizer, matcher, metrics
crosscheck/   runs the scanners on CryptoAPI-Bench, scored with its own labels
results/      per-language scanner results, leaderboards, run manifests, cross-check
tests/        self-checks for the answer key and the scorer
docs/         architecture diagram and design decisions
cryptoscan.py naive regex baseline the real tools should beat
```

Full diagram and the reasoning behind each design decision: [docs/architecture.md](docs/architecture.md).

## Getting started

<details open>
<summary><b>Run the benchmark yourself</b> (Python 3.10+; Docker for CBOMkit and cryptosweep; no local JDK needed; Go 1.27 and the OpenSSL 3.5, libsodium, wolfSSL, mbedTLS and liboqs headers only for the optional compile self-checks)</summary>

```bash
git clone https://github.com/staraysiv/groundtruth-pqc.git
cd groundtruth-pqc
python3 tests/test_bench.py      # check the answer key and the scorer
python3 tests/test_app.py        # check the app: API, any-shape uploads, every screen in headless Chrome
python3 tests/test_gate.py       # check the CI gate: thresholds, baselines, reports, the action's input handling
python3 tests/test_history.py    # check the score history on a throwaway git repository

# optional: install the third-party scanners (skipped automatically if missing)
python3 -m venv .venv && .venv/bin/pip install semgrep
git clone --depth 1 https://github.com/semgrep/semgrep-rules vendor/semgrep-rules
git clone https://github.com/maximilliangrand/cryptosweep vendor/cryptosweep
docker build -f harness/docker/cryptosweep.Dockerfile -t groundtruth/cryptosweep:$(git -C vendor/cryptosweep rev-parse --short HEAD) .
docker pull ghcr.io/cbomkit/cbomkit-action:v2.4.0
# CodeQL for C: see the setup note in harness/adapters/codeql.py (879 MB bundle, checksum-verified)
# Open Quantum Secure, cipherscope, CryptoScan, PQSwitch, qcbom-scanner, pqc-cbom-scan, Torvon, PQBlocks: release files into vendor/,
#   one gh command each in the docstring of harness/adapters/{oqs,cipherscope,cryptoscan,pqswitch,qcbom,pqccbomscan,torvon,pqblocks}.py
brew install libsodium wolfssl mbedtls liboqs   # headers for the C self-check and the CodeQL build
# BoringSSL: its release tarball into vendor/boringssl/src (gh command in harness/adapters/codeql.py)
sh harness/fetch_java_deps.sh   # 6 pinned jars from Maven Central, SHA-1 checked; Java cases compile against them
git clone https://github.com/CryptoAPI-Bench/CryptoAPI-Bench vendor/cryptoapi-bench && git -C vendor/cryptoapi-bench checkout -q e6b6b50  # cross-check only

.venv/bin/python -m harness.run --lang all   # every scanner on every language, in parallel (about 70 s)
.venv/bin/python -m harness.run --lang java --scanners torvon   # rerun one; the others' stored results are kept
.venv/bin/python -m crosscheck.cryptoapi_bench  # cross-check: write results/crosscheck/ (about 45 s)
.venv/bin/python -m harness.readme             # refresh the README's tables from results/
```

</details>

CBOMkit, cryptosweep and Torvon run in Docker with `--network none`, at pinned versions. Semgrep runs from the project venv with metrics off and its rules pinned to a commit. CodeQL, Open Quantum Secure, cipherscope, CryptoScan, PQSwitch, qcbom-scanner, pqc-cbom-scan and PQBlocks cbom-scanner run on the host from checksum-verified release files; none is given a network target, and Open Quantum Secure runs with `--offline` and only its own engines. For Java, CBOMkit asks for compiled code, so its adapter compiles a temporary copy with the JDK inside the CBOMkit image. Scanners that aren't installed are skipped.

## Status & roadmap

groundtruth-pqc is at **v0.22**: 318 cases and 326 labelled assets across Python (pyca/cryptography, hashlib, PyCryptodome, PyNaCl, JWT libraries, liboqs, Tink), Java (JCA, Bouncy Castle, Spring Security Crypto, JWT libraries, Tink), Go (standard library, `golang.org/x/crypto`, CIRCL, Tink) and C (OpenSSL 3.5, libsodium, wolfSSL, mbedTLS, liboqs, BoringSSL), a CryptoAPI-Bench cross-check, and thirteen scanners scored on the languages they read, with their CBOMs checked against the CycloneDX 1.6 schema, plus a local app to browse the results, follow each scanner's score history and score any scanner's CBOM or SARIF, and a CI gate (GitHub Action, GitLab template, Docker image) that fails a build when a scanner regresses, takes an organisation's own private cases, and keeps a history of its runs. Every planned item is done; the git log records how each version grew the answer key.

Out of scope: TLS endpoint scanning, which [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) already covers.

## Help it grow

- **Star the repo.** It helps teams planning a post-quantum migration find evidence instead of READMEs.
- **Write a test case.** Especially the tricky ones: wrappers, aliases, crypto chosen at runtime, misleading names.
- **Add a scanner adapter.** One file, and your tool is on the leaderboard.
- **Maintain a scanner?** Run it against the answer key and open an issue with what you see.

## License

Copyright 2026 Siva Chandra AV. Licensed under the [Apache License 2.0](LICENSE): the answer key, scorer, harness and results may be used, changed and redistributed, including commercially, provided the licence and notices are kept.

## Third-party licenses

Scanners are downloaded by you and run as-is; none of their code is committed here.

| Component | License | Notes |
|---|---|---|
| Semgrep CE | LGPL-2.1 | open source |
| Semgrep community rules | Semgrep Rules License v1.0 | **source-available, not OSI open source**; used unmodified, never redistributed |
| CBOMkit / cbomkit-action | Apache-2.0 | bundles SonarSource components under LGPL-3.0 |
| cryptosweep | MIT | open source |
| CodeQL CLI | GitHub CodeQL Terms and Conditions | **free for research and open-source code, not open source**; downloaded by you, never committed |
| CodeQL queries (`github/codeql`) | MIT | run unmodified from the bundle |
| Bouncy Castle (`bcprov-jdk18on` 1.87) | Bouncy Castle License (MIT-style) | only on the compile classpath for the Java cases; downloaded, never committed |
| Spring Security Crypto 7.2.0, jjwt 0.13.0, Nimbus JOSE+JWT 10.11.1 | Apache-2.0 | same |
| Auth0 java-jwt 4.6.2 | MIT | same |
| `golang.org/x/crypto` v0.62.0, `golang.org/x/sys` v0.51.0 | BSD-3-Clause | pinned in `corpus/go/go.mod`; fetched by the Go toolchain, never committed |
| libsodium 1.0.22 | ISC | headers for the C self-check and CodeQL build (`brew install libsodium`); never committed |
| wolfSSL 5.9.4 | GPL-3.0-or-later | same (`brew install wolfssl`); our test programs are only compiled locally, never linked or shipped |
| mbedTLS 4.3.0 | Apache-2.0 | same (`brew install mbedtls`); never committed |
| liboqs 0.17.0 | MIT | same (`brew install liboqs`, which pulls in OpenSSL 4); never committed |
| BoringSSL 0.20261208.0 | Apache-2.0 | release tarball, checksum-verified; its headers for the C self-check and CodeQL build; never committed |
| CryptoAPI-Bench (`e6b6b50`) | MIT | cross-check corpus; cloned by you, never committed |
| Open Quantum Secure (`oqs-scanner` v2.2.1) | MIT | release binary, checksum-verified; downloaded by you, never committed |
| ast-grep 0.51.4 | MIT | Open Quantum Secure's source engine; same |
| cipherscope v0.3.0 | MIT | same |
| CryptoScan v1.5.0 (CSNP) | Apache-2.0 | same |
| PQSwitch v1.0.10 | MIT | same, plus its rules file from the v1.0.10 tag |
| qcbom-scanner v0.1.1 | MIT | same |
| pqc-cbom-scan v0.3.0 (`29c5aa6`) | MIT | its four source files at the tag, each checked against its git blob hash; same |
| PQBlocks cbom-scanner (pqblocks-scan 0.1.0) | Apache-2.0 | release wheel; matches GitHub's asset digest and the hash its release workflow signed with sigstore, not the release's SHA256SUMS.txt; same |
| Torvon v0.1.2 | Apache-2.0 | Linux release binary, checksum-verified, run in a local Docker image built from it alone; same |
| CycloneDX 1.6 JSON schemas (`scoring/schemas/`) | Apache-2.0 | vendored for offline validation |

## Credits

- **Siva Chandra AV:** Security Architect and Researcher.

## Topics

`post-quantum-cryptography` · `pqc` · `cbom` · `cyclonedx` · `cryptographic-inventory` · `benchmark` · `ground-truth` · `security-research` · `crypto-agility` · `ml-kem` · `sast`

---

<p align="center">
  <strong>You can't migrate what you haven't found.</strong>
</p>
