"""Regenerates the README's result tables and leaderboard headings from results/.

    python3 -m harness.readme      # after harness.run and crosscheck.cryptoapi_bench
"""
import json
import re
from pathlib import Path

from scoring.score import load_cases

ROOT = Path(__file__).resolve().parent.parent
LANGS = [("python", "Python"), ("java", "Java"), ("go", "Go"), ("c", "C")]
NAMES = {"regex-baseline": ("regex baseline", "this repo"),
         "semgrep": ("Semgrep CE + crypto rules", "1.189.0 · rules `bcee624`"),
         "cryptosweep": ("cryptosweep", "0.2.0 · `57e542a`"),
         "cbomkit": ("CBOMkit", "action v2.4.0"),
         "codeql": ("CodeQL + {} crypto inventory {}", "2.27.7"),
         "oqs-scanner": ("Open Quantum Secure (oqs-scanner)", "v2.2.1 · ast-grep 0.51.4"),
         "cipherscope": ("cipherscope", "0.3.0"),
         "cryptoscan": ("CryptoScan (CSNP)", "1.5.0"),
         "pqswitch": ("PQSwitch", "1.0.10"),
         "qcbom-scanner": ("qcbom-scanner", "0.1.1"),
         "pqc-cbom-scan": ("pqc-cbom-scan", "0.3.0 · `29c5aa6`"),
         "torvon": ("Torvon", "0.1.2"),
         "pqblocks-scan": ("PQBlocks cbom-scanner", "0.1.0")}
CODEQL = {"python": ("Python", "query"), "java": ("Java", "slices"), "c": ("C/C++", "query")}
TV = ("Torvon", "0.1.2")
UNSUPPORTED = {"python": [(*TV, "no Python support")],
               "go": [("CBOMkit", "action v2.4.0", "no Go support"), ("CodeQL", "2.27.7", "no Go crypto query"), (*TV, "no Go support")],
               "c": [("CBOMkit", "action v2.4.0", "no C support"), ("cryptosweep", "0.2.0 · `57e542a`", "no C support"),
                     ("Semgrep CE + crypto rules", "1.189.0 · rules `bcee624`", "no C crypto rules"),
                     ("qcbom-scanner", "0.1.1", "no C support"), (*TV, "no C support")]}
CATS = ["direct", "alias", "wrapper", "runtime-config"]


def java_lib(cid):
    if "tink" in cid:
        return "Tink"
    if "_bc_" in cid:
        return "Bouncy Castle"
    if re.search("spring|jjwt|jwt|auth0|nimbus", cid):
        return "Spring + JWT"
    return "JCA"


PY_LIBS = {"pyca/cryptography": "d01 d02 d03 d04 d07 d08 d11 a01 a04 d12 d13 d14 d15 w08 d38 c06",
           "hashlib, hmac, ssl": "d05 d06 d09 d10 a02 a03 w01 w02 w03 w04 c01 d16 d17 d18 d19 a07 w05 w07 c03 c04",
           "PyCryptodome": "d20 d21 d22 d23 d24 d25 d26 d27 a05", "PyNaCl": "d28 d29 d30 a08",
           "JWT (PyJWT, python-jose)": "d31 d32 d33 a06 w06 c05 c02", "liboqs (ML-KEM, ML-DSA)": "d34 d35",
           "bcrypt, argon2-cffi": "d36 d37", "Google Tink": "d39 d40 d41 c07"}
C_LIBS = {"OpenSSL 3.5": lambda c: not any(k in c for k in ("sodium", "wolf", "mbed", "oqs", "boring")),
          "libsodium": lambda c: "sodium" in c,
          "wolfSSL (including ML-KEM and the X25519MLKEM768 group)": lambda c: "wolf" in c,
          "mbedTLS 4 (PSA Crypto API)": lambda c: "mbed" in c,
          "liboqs (ML-KEM, ML-DSA, SLH-DSA, Falcon)": lambda c: "oqs" in c,
          "BoringSSL (ML-KEM, ML-DSA, SLH-DSA, X-Wing, HPKE)": lambda c: "boring" in c}


def pct(x):
    return "—" if x is None else f"{x:.0%}"


def runs(lang):
    out = []
    for f in sorted((ROOT / "results" / lang).glob("*.json")):
        if f.name != "manifest.json":
            out.append((f.stem, json.loads(f.read_text())["score"]))
    return sorted(out, key=lambda r: -(r[1]["overall"]["f1"] or 0))


def frac(cases, keep):
    cs = [c for c in cases if keep(c["case"])]
    return f'{sum(c["tp"] for c in cs)}/{sum(c["tp"] + c["fn"] for c in cs)}'


def name(sc, lang):
    n, v = NAMES[sc]
    return (n.format(*CODEQL[lang]) if sc == "codeql" else n), v


def table(lang):
    libs = ["JCA", "Bouncy Castle", "Spring + JWT", "Tink"] if lang == "java" else []
    head = ["Scanner", "Version", "Precision", "Recall", "F1", *CATS, "Negative FPs", "Valid CBOM", *libs]
    rows = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for sc, s in runs(lang):
        o, cats = s["overall"], s["categories"]
        cbom = "—" if s.get("cbom") is None else ("✅" if s["cbom"]["valid"] else f"❌ {s['cbom']['errors']} errors")
        n, v = name(sc, lang)
        cells = [n, v, pct(o["precision"]), pct(o["recall"]), pct(o["f1"]),
                 *(pct(cats.get(c, {}).get("recall")) for c in CATS), str(cats.get("negative", {}).get("fp", 0)), cbom,
                 *(frac(s["cases"], lambda cid, L=L: java_lib(cid) == L) for L in libs)]
        rows.append("| " + " | ".join(cells) + " |")
    for n, v, why in UNSUPPORTED.get(lang, []):
        rows.append(f"| {n} | {v} | {why} |" + " |" * (len(head) - 3))
    return "\n".join(rows)


def lib_table(lang, libs):
    rs = runs(lang)
    head = ["Library", "assets", *(name(sc, lang)[0].split(" + ")[0].replace(" (oqs-scanner)", "") for sc, _ in rs)]
    rows = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for lib, keep in libs.items():
        keep = keep if callable(keep) else (lambda cid, ids=keep.split(): cid[:3] in ids)
        counts = [frac(s["cases"], keep) for _, s in rs]
        rows.append(f"| {lib} | {counts[0].split('/')[1]} | " + " | ".join(c.split("/")[0] for c in counts) + " |")
    return "\n".join(rows)


def summary():
    """F1 per language for every scanner, plus the cross-check; the best per column in bold."""
    f1 = {lang: {sc: s["overall"]["f1"] for sc, s in runs(lang)} for lang, _ in LANGS}
    cc = json.loads((ROOT / "results" / "crosscheck" / "cryptoapi-bench.json").read_text())
    hits = {sc: len(r["hits"]) for sc, r in cc["scanners"].items()}
    total = len(cc["cases"])
    names = sorted(NAMES, key=lambda sc: -sum(f1[lang].get(sc) or 0 for lang, _ in LANGS))  # a language it can't read counts as 0
    best = {lang: max(v for v in f1[lang].values() if v is not None) for lang, _ in LANGS}
    head = ["Scanner", *(label for _, label in LANGS), f"CryptoAPI-Bench ({total})"]
    rows = ["| " + " | ".join(head) + " |", "|---|" + "---:|" * (len(head) - 1)]
    for sc in names:
        cells = []
        for lang, _ in LANGS:
            v = f1[lang].get(sc)
            cells.append("—" if v is None else (f"**{v:.0%}**" if v == best[lang] else f"{v:.0%}"))
        h = hits.get(sc)
        cells.append("—" if h is None else (f"**{h}**" if h == max(hits.values()) else str(h)))
        rows.append(f"| {name(sc, 'c' if sc == 'codeql' else 'python')[0].split(' + ')[0]} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def counts(lang):
    cases = load_cases(lang)
    return f"{len(cases)} cases, {sum(1 for c in cases for a in c['assets'] if not a.get('optional'))} labelled assets"


def replace_table(s, start_marker, new):
    i = s.index(start_marker)
    j = s.index("\n| ", i) + 1
    k = s.index("\n\n", j)
    return s[:j] + new + s[k:]


def update(s):
    """The README text s with every generated table and count brought up to date from results/."""
    i, j = s.index("<!-- summary -->") + len("<!-- summary -->"), s.index("<!-- /summary -->")
    s = s[:i] + "\n" + summary() + "\n" + s[j:]
    for lang, label in LANGS:  # leaderboard headings carry the current counts
        s = re.sub(rf"(<summary><b>Leaderboard: {label}</b> \()[^;]*;", rf"\g<1>{counts(lang)};", s)
    for lang, marker in [("java", "<summary><b>Leaderboard: Java</b>"), ("go", "<summary><b>Leaderboard: Go</b>"),
                         ("c", "<summary><b>Leaderboard: C</b>"), ("python", "<summary><b>Leaderboard: Python</b>")]:
        s = replace_table(s, marker, table(lang))
    s = replace_table(s, "Recall by library:", lib_table("python", PY_LIBS))
    i = s.index("<summary><b>Leaderboard: C</b>")
    j = s.index("| Library | assets |", i)
    k = s.index("\n\n", j)
    s = s[:j] + lib_table("c", C_LIBS) + s[k:]
    return s


if __name__ == "__main__":
    p = ROOT / "README.md"
    p.write_text(update(p.read_text()))
    print(summary())
