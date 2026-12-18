"""Score scanner findings against the groundtruth-pqc answer key.

A finding is {"file": <corpus-relative path>, "line": int, "family": str | None}.
A label is an expected asset resolved from labels/<lang>.json. Labels live outside corpus/
so scanners never see the answer key.
"""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
LABELS = ROOT / "labels"
PREFIX = {"d": "direct", "a": "alias", "w": "wrapper", "c": "runtime-config", "n": "negative"}  # case id letter
LINE_WINDOW = 1  # a finding within +/-1 line of the label counts, for multi-line calls

# Canonical algorithm families. Tool output is normalised to these names before matching.
# Order matters: the first pattern that matches wins, so specific names come before general ones.
FAMILY_PATTERNS = [
    ("ML-KEM", r"ml-?kem|kyber"),
    ("ML-DSA", r"ml-?dsa|dilithium"),  # before DSA: "ML-DSA-65" must not read as DSA
    ("SLH-DSA", r"slh[-_]?dsa|sphincs"),  # before DSA and SHA2: "SLH-DSA-SHA2-128s"
    ("FN-DSA", r"fn[-_]?dsa|falcon"),
    ("PBKDF2", r"pbkdf2?"),  # before HMAC: "PBKDF2WithHmacSHA256" is a KDF
    ("BCRYPT", r"bcrypt"),
    ("SCRYPT", r"scrypt"),
    ("ARGON2", r"argon2"),
    ("HKDF", r"hkdf"),  # before HMAC: "HKDF-SHA256" is a KDF
    ("HMAC", r"hmac|^hs(256|384|512)$"),
    ("3DES", r"3des|des3|tripledes|desede|des-?ede3?"),
    ("DES", r"\bdes\b|^des$"),
    ("EdDSA", r"ed25519|ed448|eddsa"),
    ("X25519", r"x25519|x448"),
    ("EC", r"ecdsa|ecdh|\becc\b|\bec\b|^ec$|secp|prime256|p-?256|p-?384|p-?521|elliptic"),
    ("DH", r"diffie|\bdhe?\b|^dhe?$|ffdh"),
    ("DSA", r"\bdsa\b|^dsa$"),
    ("RSA", r"rsa|^rs(256|384|512)$|^ps(256|384|512)$"),
    ("MD5", r"md5"),
    ("MD4", r"md4"),
    ("MD2", r"md2"),
    ("SHA1", r"sha-?1(?!\d)|^sha1$"),  # "SHA1Digest" too, but not "SHA-128"
    ("SHA3", r"sha3|sha-3(?!\d)|keccak|shake"),
    ("SHA2", r"sha-?(224|256|384|512)|sha-?2\b"),
    ("AES", r"aes"),
    ("ChaCha20", r"chacha"),
    ("RC4", r"rc4|arcfour"),
    ("RC2", r"\brc2"),
    ("BLOWFISH", r"blowfish"),
    ("IDEA", r"\bidea\b"),
]
_COMPILED = [(fam, re.compile(p, re.I)) for fam, p in FAMILY_PATTERNS]


def normalize_family(name):
    """Map a tool's algorithm string (e.g. 'SHA-1', 'secp256r1', 'RS256') to a canonical family, or None."""
    if not name:
        return None
    s = str(name).strip()
    for fam, rx in _COMPILED:
        if rx.search(s):
            return fam
    return None


def _anchor_lines(path, anchors):
    lines = path.read_text().splitlines()
    out = []
    for a in anchors:
        hits = [i for i, l in enumerate(lines, 1) if a in l]
        if len(hits) != 1:
            raise ValueError(f"anchor {a!r} matches {len(hits)} lines in {path}, need exactly 1")
        out.append(hits[0])
    return out


def _read_cases(lang, corpus, labels):
    spec = json.loads((labels / f"{lang}.json").read_text())
    cases = []
    for c in spec["cases"]:
        assets = []
        for a in c["assets"]:
            anchors = a["anchor"] if isinstance(a["anchor"], list) else [a["anchor"]]
            rel = f"{lang}/{c['id']}/{a['file']}"
            lines = _anchor_lines(corpus / rel, anchors)
            at = [(rel, ln) for ln in lines]  # every (file, line) that counts; "also" adds lines in other files
            for other, anc in a.get("also", {}).items():
                ancs = anc if isinstance(anc, list) else [anc]
                at += [(f"{lang}/{c['id']}/{other}", ln) for ln in _anchor_lines(corpus / lang / c["id"] / other, ancs)]
            assets.append({**a, "file": rel, "lines": lines, "at": at})
        cases.append({"id": c["id"], "category": c["category"], "dir": f"{lang}/{c['id']}", "assets": assets})
    return cases


def check_key(lang, cases, corpus):
    """Structural rules every answer key follows, the public one and an overlay alike. Raises ValueError."""
    def need(ok, msg):
        if not ok:
            raise ValueError(f"{lang}: {msg}")
    ids = [c["id"] for c in cases]
    dirs = {p.name for p in (corpus / lang).iterdir() if p.is_dir()} if (corpus / lang).is_dir() else set()
    need(len(ids) == len(set(ids)), "a case id is used twice")
    need(set(ids) == dirs, f"labels and corpus folders disagree: {sorted(set(ids) ^ dirs)}")
    for c in cases:
        need(PREFIX.get(c["id"][:1]) == c["category"],
             f'{c["id"]}: the id must start with the letter of its category ({", ".join(f"{k}={v}" for k, v in PREFIX.items())})')
        need(c["category"] != "negative" or not c["assets"], f'{c["id"]}: a negative case has no assets')
        need(c["category"] == "negative" or any(not a.get("optional") for a in c["assets"]), f'{c["id"]}: no required asset')
        keys = [(a["file"], tuple(a["lines"]), a["family"]) for a in c["assets"]]
        need(len(keys) == len(set(keys)), f'{c["id"]}: duplicate asset')
        for a in c["assets"]:
            need(normalize_family(a["family"]) == a["family"], f'{c["id"]}: family {a["family"]} is not one of the canonical names')
    need(not any("label" in p.name for p in (corpus / lang).rglob("*")), "the answer key must not live inside the scanned corpus")


def load_cases(lang="python", overlay=None):
    """Return the cases of one language, each asset resolved to {'file', 'lines', 'family', ...}.
    overlay: a folder with its own corpus/<lang>/ and labels/<lang>.json, e.g. an organisation's private cases,
    added to the public ones. Its case ids must not clash with the public ids."""
    cases = _read_cases(lang, CORPUS, LABELS)
    if overlay is not None and (Path(overlay) / "labels" / f"{lang}.json").is_file():
        corpus = Path(overlay) / "corpus"
        mine = _read_cases(lang, corpus, Path(overlay) / "labels")
        check_key(lang, mine, corpus)
        clash = {c["id"] for c in mine} & {c["id"] for c in cases}
        if clash:
            raise ValueError(f"{lang}: overlay case ids already in the public answer key: {sorted(clash)}; rename them")
        cases += [{**c, "overlay": True} for c in mine]
    return cases


def corpus_hash(lang=None, overlay=None):
    """sha256 over corpus and labels (of one language, if given), and an overlay's, so a run manifest pins them."""
    h = hashlib.sha256()
    roots = [(ROOT, "")] + ([(Path(overlay), "overlay/")] if overlay is not None else [])
    for root, tag in roots:
        corpus, labels = root / "corpus", root / "labels"
        files = [*corpus.rglob("*"), *labels.rglob("*")] if lang is None else [*(corpus / lang).rglob("*"), labels / f"{lang}.json"]
        for p in sorted(files):
            if p.is_file() and "__pycache__" not in p.parts:
                h.update((tag + str(p.relative_to(root))).encode())
                h.update(p.read_bytes())
    return h.hexdigest()


def _case_of(path, cases):
    return next((c for c in cases if path.startswith(c["dir"] + "/")), None)


def score(findings, cases):
    """Match findings to labels one-to-one. Returns per-category and overall counts plus per-case detail."""
    # Same (file, line, family) reported twice is one finding: tools aren't penalised for duplicate rules.
    seen, clean, unclassified = set(), [], 0
    for f in findings:
        fam = normalize_family(f.get("family"))
        if fam is None:
            unclassified += 1
            continue
        key = (f["file"], int(f["line"]), fam)
        if key not in seen:
            seen.add(key)
            clean.append({"file": key[0], "line": key[1], "family": fam})

    used = set()
    detail = []
    for c in cases:
        tp = fn = 0
        misses = []
        for a in c["assets"]:
            at = a.get("at") or [(a["file"], ln) for ln in a["lines"]]
            hit = next((i for i, f in enumerate(clean) if i not in used and f["family"] == a["family"]
                        and any(f["file"] == fl and abs(f["line"] - ln) <= LINE_WINDOW for fl, ln in at)), None)
            if a.get("optional"):
                if hit is not None:
                    used.add(hit)  # optional: absorbs the finding, counts neither way
                continue
            if hit is None:
                fn += 1
                misses.append(f"{a['family']}@{a['file']}:{a['lines'][0]}")
            else:
                used.add(hit)
                tp += 1
        detail.append({"case": c["id"], "category": c["category"], "tp": tp, "fn": fn, "fp": 0,
                       "misses": misses, "false_positives": []})

    by_id = {d["case"]: d for d in detail}
    # A second finding of an algorithm already credited in the same file (e.g. the import line
    # as well as the call) is redundant for an inventory, not wrong: it is neither TP nor FP.
    credited = {(clean[i]["file"], clean[i]["family"]) for i in used}
    outside = redundant = 0
    for i, f in enumerate(clean):
        if i in used:
            continue
        if (f["file"], f["family"]) in credited:
            redundant += 1
            continue
        c = _case_of(f["file"], cases)
        if c is None:  # e.g. a dependency in go.mod: no case labels it, so it isn't scored (as in the gate)
            outside += 1
            continue
        by_id[c["id"]]["fp"] += 1
        by_id[c["id"]]["false_positives"].append(f"{f['family']}@{f['file']}:{f['line']}")

    cats = {}
    for d in detail:
        k = cats.setdefault(d["category"], {"tp": 0, "fp": 0, "fn": 0})
        for m in ("tp", "fp", "fn"):
            k[m] += d[m]
    overall = {m: sum(k[m] for k in cats.values()) for m in ("tp", "fp", "fn")}
    return {"overall": _rates(overall), "categories": {k: _rates(v) for k, v in cats.items()},
            "cases": detail, "unclassified_findings": unclassified, "redundant_findings": redundant,
            "out_of_corpus_findings": outside}


def _rates(k):
    tp, fp, fn = k["tp"], k["fp"], k["fn"]
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    f1 = 2 * p * r / (p + r) if p and r else (0.0 if p is not None and r is not None else None)
    return {**k, "precision": p, "recall": r, "f1": f1}


SCHEMAS = Path(__file__).resolve().parent / "schemas"  # CycloneDX 1.6 (Apache-2.0), vendored for offline runs


def validate_cbom(bom):
    """Check a CBOM against the CycloneDX 1.6 JSON schema. Returns {'valid', 'errors', 'first_error'}."""
    import jsonschema
    from referencing import Registry, Resource

    docs = {p.name: json.loads(p.read_text()) for p in SCHEMAS.glob("*.json")}
    registry = Registry().with_resources((d["$id"], Resource.from_contents(d)) for d in docs.values())
    validator = jsonschema.Draft7Validator(docs["bom-1.6.schema.json"], registry=registry)
    errors = sorted(validator.iter_errors(bom), key=lambda e: list(e.path))
    first = f"{'/'.join(map(str, errors[0].path)) or '(root)'}: {errors[0].message[:160]}" if errors else None
    return {"valid": not errors, "errors": len(errors), "first_error": first}
