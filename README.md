<div align="center">

<img src="docs/preview/hero.svg" alt="groundtruth-pqc: answer key, harness, scoring, leaderboard" width="100%">

### Scanners make claims. groundtruth-pqc checks them.

**The answer key for post-quantum cryptography scanners.**<br>
An open, reproducible accuracy benchmark for tools that find crypto in source code and report it as a CycloneDX CBOM.

![status](https://img.shields.io/badge/status-v0.12%20%C2%B7%20Python%20%C2%B7%20Java%20%C2%B7%20Go%20%C2%B7%20C%20%C2%B7%205%20scanners-orange)
![scope](https://img.shields.io/badge/scope-source%20code%20crypto%20discovery-0a8c99)
![output](https://img.shields.io/badge/scores-CycloneDX%20CBOM-2ea44f)
![python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![java](https://img.shields.io/badge/java-JCA%20%C2%B7%20Bouncy%20Castle%20%C2%B7%20Spring%20%C2%B7%20JWT-b07219)
![go](https://img.shields.io/badge/go-1.27%20stdlib-00ADD8)
![c](https://img.shields.io/badge/c-OpenSSL%203.5-555555)
![license](https://img.shields.io/badge/license-not%20chosen%20yet-lightgrey)

</div>

---

Post-quantum migration starts with an inventory, and more than 20 open-source scanners now promise one. They detect RSA and ECC, emit CBOMs, and score your "quantum readiness". **Nobody measures whether they're right.** groundtruth-pqc gives them an answer key and publishes the score.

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
| Post-quantum inventory focus | ✅ incl. ML-KEM / ML-DSA cases | ✅ key exchange only | — | ✅ claimed |
| Source code | ✅ Python, Java, Go and C; cross-checked against CryptoAPI-Bench | — | ✅ Java | ✅ claimed |
| CBOM output scored | ✅ CycloneDX validity | — | — | — |
| Wrapper and alias cases | ✅ dedicated categories | — | partial | — |
| Negative cases | ✅ dedicated category | — | — | — |
| Independent of the tools scored | ✅ | ✅ | ✅ | — self-reported |
| Maturity | early, design stage | ✅ released dataset | ✅ established (2019) | varies |

## A look around

<table>
  <tr>
    <td width="50%"><b>Answer key.</b> Labelled test programs in <code>corpus/</code>, with every crypto asset listed in <code>labels/&lt;lang&gt;.json</code>: algorithm family, primitive, file and line. The labels live outside the scanned folder, so no scanner ever sees the answer key. Five categories: direct, wrapper, alias, runtime config, negative.</td>
    <td width="50%"><b>Harness.</b> Each scanner runs at a pinned version in its own container, network off. One adapter per scanner; adding a tool touches nothing else.</td>
  </tr>
  <tr>
    <td width="50%"><b>Scoring.</b> CBOM, SARIF or tool-specific JSON becomes canonical <code>(file, line, algorithm_family, primitive)</code> tuples, matched against the labels. Precision, recall and F1, overall and per category.</td>
    <td width="50%"><b>Leaderboard.</b> A reproducible results table plus a run manifest: tool versions, corpus hash, timestamps.</td>
  </tr>
</table>

<details open>
<summary><b>Leaderboard: Java</b> (v0.10: 70 cases, 71 labelled assets; standard JCA, Bouncy Castle 1.87, Spring Security Crypto and three JWT libraries)</summary>

| Scanner | Version | Precision | Recall | F1 | direct | alias | wrapper | runtime-config | Negative FPs | Valid CBOM | JCA | Bouncy Castle | Spring + JWT |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CBOMkit | action v2.4.0 | 100% | 55% | 71% | 60% | 86% | 40% | 0% | 0 | ✅ | 25/36 | 14/17 | 0/18 |
| CodeQL + Java crypto inventory slices | 2.27.7 | 92% | 34% | 49% | 22% | 43% | 53% | 75% | 0 | — | 23/36 | 1/17 | 0/18 |
| regex baseline | this repo | 73% | 23% | 34% | 18% | 29% | 33% | 25% | 6 | — | 15/36 | 1/17 | 0/18 |
| cryptosweep | 0.2.0 · `57e542a` | 100% | 14% | 25% | 20% | 14% | 0% | 0% | 0 | ✅ | 10/36 | 0/17 | 0/18 |
| Semgrep CE + crypto rules | 1.189.0 · rules `bcee624` | 100% | 7% | 13% | 9% | 14% | 0% | 0% | 0 | — | 5/36 | 0/17 | 0/18 |

The last three columns split recall by library. Spring + JWT covers Spring Security Crypto 7.2.0 (bcrypt, PBKDF2, scrypt, Argon2, `Encryptors`) and jjwt 0.13.0, Auth0 java-jwt 4.6.2 and Nimbus JOSE+JWT 10.11.1 (HS256, RS256, ES256, EdDSA, JWE). A library a scanner has no rules for is a scope gap rather than a detection failure; the benchmark still scores it on the full answer key, because an inventory that misses a library misses its crypto.

</details>

<details open>
<summary><b>Leaderboard: Go</b> (v0.12: 51 cases, 56 labelled assets; Go 1.27 standard library, including ML-KEM, ML-DSA and hybrid HPKE, and golang.org/x/crypto v0.62.0)</summary>

| Scanner | Version | Precision | Recall | F1 | direct | alias | wrapper | runtime-config | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| regex baseline | this repo | 70% | 34% | 46% | 25% | 67% | 67% | 25% | 4 | — |
| cryptosweep | 0.2.0 · `57e542a` | 100% | 27% | 42% | 35% | 0% | 17% | 0% | 0 | ✅ |
| Semgrep CE + crypto rules | 1.189.0 · rules `bcee624` | 86% | 11% | 19% | 12% | 17% | 0% | 0% | 0 | — |
| CBOMkit | action v2.4.0 | no Go support | | | | | | | | |
| CodeQL | 2.27.7 | no Go crypto query | | | | | | | | |

On the 16 `golang.org/x/crypto` cases (ChaCha20-Poly1305, Argon2id, bcrypt, scrypt, NaCl box and sign, Curve25519, Blowfish, MD4, SSH key exchange, ciphers and fingerprints) the best tool, the regex, found 4 of 21 assets; cryptosweep found 2 and Semgrep none. No tool saw SSH's hybrid `mlkem768x25519-sha256` key exchange. The standard-library cases score as before.

In Go the package is the algorithm (`crypto/md5`, `crypto/rsa`), so a finding on the import line counts as well as one on the call. Semgrep's precision drops because its one DES rule also reports `des.NewTripleDESCipher` as DES.

</details>

<details open>
<summary><b>Leaderboard: C</b> (v0.12: 64 cases, 66 labelled assets; OpenSSL 3.5, including ML-KEM, ML-DSA and the X25519MLKEM768 TLS group, libsodium 1.0.22 and wolfSSL 5.9.4)</summary>

| Scanner | Version | Precision | Recall | F1 | direct | alias | wrapper | runtime-config | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| CodeQL + C/C++ crypto inventory query | 2.27.7 | 93% | 21% | 35% | 25% | 17% | 11% | 0% | 0 | — |
| regex baseline | this repo | 65% | 23% | 34% | 23% | 0% | 22% | 67% | 4 | — |
| CBOMkit | action v2.4.0 | no C support | | | | | | | | |
| cryptosweep | 0.2.0 · `57e542a` | no C support | | | | | | | | |
| Semgrep CE + crypto rules | 1.189.0 · rules `bcee624` | no C crypto rules | | | | | | | | |

| Library | assets | CodeQL | regex baseline |
|---|---|---|---|
| OpenSSL 3.5 | 36 | 14 | 13 |
| libsodium | 11 | 0 | 0 |
| wolfSSL (including ML-KEM and the X25519MLKEM768 group) | 19 | 0 | 2 |

CodeQL runs its experimental `cpp/quantum-readiness/cbom/all-cryptographic-algorithms` query; its one false positive is 3DES reported as DES. The other three real scanners don't read C crypto. An `#include` of a single-algorithm header (`openssl/md5.h`) counts as well as the call.

</details>

<details open>
<summary><b>Leaderboard: Python</b> (v0.11: 67 cases, 61 labelled assets; pyca/cryptography, hashlib, ssl, PyCryptodome, PyNaCl, PyJWT, python-jose, liboqs, bcrypt, argon2-cffi)</summary>

| Scanner | Version | Precision | Recall | F1 | direct | alias | wrapper | runtime-config | Negative FPs | Valid CBOM |
|---|---|---|---|---|---|---|---|---|---|---|
| regex baseline | this repo | 77% | 38% | 51% | 31% | 38% | 67% | 40% | 7 | — |
| CodeQL + Python crypto inventory query | 2.27.7 | 81% | 36% | 50% | 28% | 62% | 67% | 0% | 0 | — |
| cryptosweep | 0.2.0 · `57e542a` | 100% | 28% | 44% | 41% | 0% | 11% | 0% | 0 | ✅ |
| Semgrep CE + crypto rules | 1.189.0 · rules `bcee624` | 83% | 16% | 27% | 18% | 25% | 11% | 0% | 0 | — |
| CBOMkit | action v2.4.0 | 100% | 11% | 21% | 15% | 12% | 0% | 0% | 0 | ✅ |

Recall by library:

| Library | assets | CodeQL | regex baseline | cryptosweep | Semgrep | CBOMkit |
|---|---|---|---|---|---|---|
| pyca/cryptography | 14 | 6 | 6 | 6 | 2 | 7 |
| hashlib, hmac, ssl | 22 | 16 | 14 | 3 | 5 | 0 |
| PyCryptodome | 10 | 0 | 3 | 5 | 3 | 0 |
| PyNaCl | 4 | 0 | 0 | 0 | 0 | 0 |
| JWT (PyJWT, python-jose) | 7 | 0 | 0 | 3 | 0 | 0 |
| liboqs (ML-KEM, ML-DSA) | 2 | 0 | 0 | 0 | 0 | 0 |
| bcrypt, argon2-cffi | 2 | 0 | 0 | 0 | 0 | 0 |

v0.11 grew Python from 26 cases to 67. On the original 26 every score is unchanged; on the 41 new ones the best tool, cryptosweep, found 9 of 38 assets. CodeQL locates pyca/cryptography algorithms at the `import` line rather than the call; in Python an import needn't be used, so those count as misplaced.

</details>

<details open>
<summary><b>Cross-check: CryptoAPI-Bench</b> (67 Java cases we didn't write, labelled by their authors)</summary>

[CryptoAPI-Bench](https://github.com/CryptoAPI-Bench/CryptoAPI-Bench) (SecDev 2019) is a Java crypto-misuse benchmark. Its answer key names the weak algorithm in each case, which is an inventory question, so its 67 algorithm-choice cases (broken ciphers and hashes, ECB, weak RSA, weak MACs) make an independent check on our results. Scoring is per case and recall only: a case counts as found if the scanner reports the labelled algorithm anywhere in it.

| CryptoAPI-Bench section | cases | CodeQL | CBOMkit | regex baseline | cryptosweep | Semgrep |
|---|---|---|---|---|---|---|
| basic | 13 | 9 | 12 | 5 | 7 | 8 |
| interprocedural (2 methods) | 11 | 9 | 10 | 5 | 1 | 0 |
| interprocedural (3+ methods) | 11 | 9 | 7 | 5 | 1 | 0 |
| field sensitive | 10 | 8 | 1 | 4 | 0 | 0 |
| interprocedural + field sensitive | 11 | 7 | 2 | 5 | 1 | 0 |
| multiple classes | 11 | 9 | 10 | 5 | 1 | 0 |
| **all** | **67** | **51 (76%)** | **42 (63%)** | **29 (43%)** | **11 (16%)** | **8 (12%)** |

Without CodeQL the ranking matches our Java leaderboard exactly; CodeQL leads here but trails CBOMkit on ours, because CryptoAPI-Bench uses only the JCA and our answer key adds Bouncy Castle, Spring and JWT. Regenerate with `.venv/bin/python -m crosscheck.cryptoapi_bench`; full tables are in [`results/crosscheck/`](results/crosscheck/).

</details>

Category columns are recall. Regenerate with `python3 -m harness.run --lang java` (or `go`, `c`, `python`); per-case results and run manifests are in [`results/`](results/).

**What it shows so far:**
- **Every real scanner is precise.** None raised a single false alarm on the negative cases in any language. The naive regex flags crypto words in comments, log strings and docs 4–7 times per language.
- **The language decides who wins.** CBOMkit leads Java by a wide margin (F1 71%) and comes last on Python (21%), where the naive regex (51%) and CodeQL (50%) lead. Its analysis is built for Java's JCA, and on Python it covers only pyca/cryptography (7 of 14 assets), not `hashlib` or any other library. On Go, which CBOMkit doesn't scan at all, cryptosweep leads (54%) only just ahead of the naive regex (52%).
- **Post-quantum code is mostly invisible.** Java 24+ ships ML-KEM and ML-DSA, and Bouncy Castle has its own. Only CBOMkit reported any of them, and only the JCA ones (CodeQL found none either): it missed Bouncy Castle's ML-KEM and ML-DSA, although it claims full coverage of Bouncy Castle's lightweight API. The others missed all four, so an inventory from them would show no post-quantum crypto at all. Go 1.27's standard library ships ML-KEM, ML-DSA and hybrid X25519MLKEM768 HPKE; no tool found any of them. In Python, liboqs's ML-KEM and ML-DSA went unseen too.
- **Beyond each language's main library, inventories go dark.** CodeQL models OpenSSL only: it found nothing in libsodium or wolfSSL, and nothing else reads C crypto. In Go, `golang.org/x/crypto` (Argon2, bcrypt, NaCl, SSH) got 4 of 21 assets at best, from the regex.
- **Python's popular libraries beyond pyca and hashlib are dark.** No tool found anything in PyNaCl (libsodium), bcrypt, argon2-cffi or liboqs; only cryptosweep found PyJWT and python-jose algorithms (3 of 7), and PyCryptodome peaked at 5 of 10.
- **Library coverage is the hidden variable.** On Bouncy Castle, CBOMkit found 14 of 17 assets, and every other tool found at most one. CodeQL matches CBOMkit on the JCA (23 vs 25 of 36) but sees almost nothing beyond it. A team on Bouncy Castle that picks a JCA-only scanner gets a near-empty inventory with no warning.
- **Crypto behind a framework is invisible to every tool.** Spring Security password hashing and JWT signing select real algorithms (bcrypt, PBKDF2, HS256, RS256, ES256, AES-GCM) in one readable line, yet no tool found any of the 18. CBOMkit's only report in those cases was a plain `SecureRandom`. The libraries call JCA inside their own jars, where source scanners don't look, so the algorithm a team actually ships never reaches the inventory.
- **Misuse rules are not an inventory.** Semgrep's JWT rules fired twice on these cases: once correctly (a token decoded without verification) and once wrongly, calling an AES-GCM encrypted token "unsigned". Neither names an algorithm, so neither counts.
- **An independent corpus agrees, and finds a gap in ours.** On CryptoAPI-Bench the four tools rank exactly as on our Java answer key. But CBOMkit, which follows algorithms through method calls and across classes (39 of 46), loses them once they pass through a class field (3 of 21). Our answer key had no field-flow case, so v0.6 adds seven. They confirm it: CBOMkit finds an algorithm held in a static field or a field set where it's declared (3 of 8 assets), and loses it when the value arrives through a constructor, a setter, a builder, a record or a field in another class. CBOMkit also never reported MD4, even when called directly. CodeQL is the opposite: it follows fields (15 of 21 field-flow cases on CryptoAPI-Bench, 7 of 8 assets on ours) but finds fewer basic calls.
- **In Go, plain text search goes surprisingly far.** Go names the package after the algorithm, so the regex baseline caught every import alias and 4 of 5 wrappers, where cryptosweep caught 0 and 1. cryptosweep's Go rules cover asymmetric keys and weak hashes and ciphers, but not AES, SHA-256, HMAC, SHA-3 or the KDFs.
- **C, the language OpenSSL is written in, is barely covered.** CBOMkit, cryptosweep and the Semgrep rules don't scan C crypto at all. CodeQL's C/C++ inventory query does, and beats the naive regex only narrowly (F1 55% vs 49%). It finds algorithm constructors such as `EVP_sha256()` and the legacy `MD5()` and `RSA_generate_key_ex`, but none of the algorithms OpenSSL 3 selects by name (`EVP_PKEY_Q_keygen(..., "ML-KEM-768")`, `EVP_CIPHER_fetch`), so it misses RSA, EC, Ed25519, X25519, ML-KEM, ML-DSA and the hybrid TLS group in modern code.
- **Runtime config is almost always missed.** An algorithm in an environment-variable default, a JWT setting, a `.properties` file or a numeric HPKE id in JSON went unseen by every tool in every language, with one exception: CodeQL resolved the Java environment default and the `.properties` value (3 of 4 Java config assets). Config cases count the configured value, the line that reads it, or the crypto call it reaches.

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
<summary><b>Run the benchmark</b> (Python 3.10+; Docker for CBOMkit and cryptosweep; no local JDK needed; Go 1.27 and OpenSSL 3.5 headers only for the optional compile self-checks)</summary>

```bash
git clone https://github.com/staraysiv/groundtruth-pqc.git
cd groundtruth-pqc
python3 tests/test_bench.py      # check the answer key and the scorer

# optional: install the third-party scanners (skipped automatically if missing)
python3 -m venv .venv && .venv/bin/pip install semgrep
git clone --depth 1 https://github.com/semgrep/semgrep-rules vendor/semgrep-rules
git clone https://github.com/maximilliangrand/cryptosweep vendor/cryptosweep
docker build -f harness/docker/cryptosweep.Dockerfile -t groundtruth/cryptosweep:$(git -C vendor/cryptosweep rev-parse --short HEAD) .
docker pull ghcr.io/cbomkit/cbomkit-action:v2.4.0
# CodeQL for C: see the setup note in harness/adapters/codeql.py (879 MB bundle, checksum-verified)
sh harness/fetch_java_deps.sh   # 6 pinned jars from Maven Central, SHA-1 checked; Java cases compile against them
git clone https://github.com/CryptoAPI-Bench/CryptoAPI-Bench vendor/cryptoapi-bench && git -C vendor/cryptoapi-bench checkout -q e6b6b50  # cross-check only

.venv/bin/python -m harness.run              # Python: write results/python/leaderboard.md
.venv/bin/python -m harness.run --lang java  # Java:   write results/java/leaderboard.md
.venv/bin/python -m harness.run --lang go    # Go:     write results/go/leaderboard.md
.venv/bin/python -m harness.run --lang c     # C:      write results/c/leaderboard.md
.venv/bin/python -m crosscheck.cryptoapi_bench  # cross-check: write results/crosscheck/
```

</details>

CBOMkit and cryptosweep run in Docker with `--network none`, at pinned versions. Semgrep runs from the project venv with metrics off and its rules pinned to a commit. For Java, CBOMkit asks for compiled code, so its adapter compiles a temporary copy with the JDK inside the CBOMkit image. Scanners that aren't installed are skipped.

## Status & roadmap

groundtruth-pqc is at **v0.12**: Python, Java (JCA, Bouncy Castle, Spring Security Crypto, JWT libraries), Go (standard library, `golang.org/x/crypto`) and C (OpenSSL 3.5, libsodium, wolfSSL) answer keys, a CryptoAPI-Bench cross-check, scorer and harness work end to end, with five scanners scored on the languages they support and CBOMs checked against the CycloneDX 1.6 schema.

- [x] **Problem framing:** gap confirmed against the 2026 literature.
- [x] **Architecture:** answer key → harness → scoring → leaderboard.
- [x] **Regex baseline:** `cryptoscan.py`, the floor every real scanner should clear.
- [x] **Python answer key:** 26 labelled cases across all five categories.
- [x] **Harness v0.1:** runner, adapter interface, regex baseline adapter.
- [x] **Harness v0.2:** CBOMkit, Semgrep crypto rules and cryptosweep adapters, pinned; CBOMkit and cryptosweep network-off in Docker.
- [x] **Scoring v0.1:** normalizer, matcher, per-category metrics.
- [x] **CBOM validation:** CycloneDX 1.6 schema checks for scanners that emit CBOMs.
- [x] **Bigger Python corpus:** 67 cases across ten libraries, including PyCryptodome, PyNaCl, JWT libraries and liboqs.
- [x] **First leaderboard:** reproducible results for four scanners.
- [x] **Java answer key:** 29 cases on standard JCA, including JDK 24+ ML-KEM and ML-DSA.
- [x] **Bouncy Castle:** 16 cases on the lightweight API and the BC provider, including BC's own ML-KEM and ML-DSA.
- [x] **Spring Security and JWT:** 18 cases on Spring Security Crypto, jjwt, Auth0 java-jwt and Nimbus JOSE+JWT.
- [x] **CryptoAPI-Bench cross-check:** 67 algorithm-choice cases, scored with their authors' labels.
- [x] **Field-flow cases:** 7 cases where the algorithm travels through a class field, the gap the cross-check found.
- [x] **Go answer key:** 35 cases on the Go 1.27 standard library, including ML-KEM, ML-DSA and hybrid HPKE.
- [x] **C answer key:** 38 cases on OpenSSL 3.5, EVP and legacy APIs, including ML-KEM, ML-DSA and hybrid TLS groups.
- [x] **C-capable scanner:** CodeQL with its C/C++ crypto inventory query.
- [x] **CodeQL on Python and Java:** its experimental crypto inventory queries; it has none for Go.
- [x] **More libraries:** Go's `golang.org/x/crypto`, libsodium and wolfSSL.
- [ ] **More C libraries:** mbedTLS, BoringSSL, liboqs.
- [ ] **More scanners:** Open Quantum Secure, mirasec, qscan and others, via community adapters.

Out of scope: TLS endpoint scanning, which [pqc-tls-benchmark-dataset](https://github.com/securagenai/pqc-tls-benchmark-dataset) already covers.

## Help it grow

- **Star the repo.** It helps teams planning a post-quantum migration find evidence instead of READMEs.
- **Write a test case.** Especially the tricky ones: wrappers, aliases, crypto chosen at runtime, misleading names.
- **Add a scanner adapter.** One file, and your tool is on the leaderboard.
- **Maintain a scanner?** Run it against the answer key and open an issue with what you see.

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
| CryptoAPI-Bench (`e6b6b50`) | MIT | cross-check corpus; cloned by you, never committed |
| CycloneDX 1.6 JSON schemas (`scoring/schemas/`) | Apache-2.0 | vendored for offline validation |

## Credits

- **Siva Chandra AV:** Security Architect and Researcher.

## Topics

`post-quantum-cryptography` · `pqc` · `cbom` · `cyclonedx` · `cryptographic-inventory` · `benchmark` · `ground-truth` · `security-research` · `crypto-agility` · `ml-kem` · `sast`

---

<p align="center">
  <strong>You can't migrate what you haven't found.</strong>
</p>
