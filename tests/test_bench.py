"""Self-checks for the answer key and the scorer.  Run: python3 tests/test_bench.py (or pytest)"""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness.adapters import baseline  # noqa: E402
from harness.adapters.codeql import BORINGSSL_INCLUDE, C_INCLUDES, c_includes  # noqa: E402
from scoring.score import CORPUS, load_cases, normalize_family, score, validate_cbom  # noqa: E402


LANGS = ("python", "java", "go", "c")
PREFIX = {"d": "direct", "a": "alias", "w": "wrapper", "c": "runtime-config", "n": "negative"}


def check_answer_key(lang):
    cases = load_cases(lang)  # raises if any anchor is missing or ambiguous
    ids = {c["id"] for c in cases}
    dirs = {p.name for p in (CORPUS / lang).iterdir() if p.is_dir()}
    assert ids == dirs, f"labels and corpus disagree: {ids ^ dirs}"
    assert {c["category"] for c in cases} == {"direct", "alias", "wrapper", "runtime-config", "negative"}
    assert all(not c["assets"] for c in cases if c["category"] == "negative")
    for c in cases:
        assert PREFIX[c["id"][0]] == c["category"], f'{c["id"]}: id prefix must match category {c["category"]}'
        required = [a for a in c["assets"] if not a.get("optional")]
        assert c["category"] == "negative" or required, f'{c["id"]}: no required asset'
        keys = [(a["file"], tuple(a["lines"]), a["family"]) for a in c["assets"]]
        assert len(keys) == len(set(keys)), f'{c["id"]}: duplicate asset'
        for a in c["assets"]:
            assert normalize_family(a["family"]) == a["family"], f'{c["id"]}: family {a["family"]} is not canonical'
    assert not any("label" in p.name for p in CORPUS.rglob("*")), "answer key must not live inside the scanned corpus"
    assert not any((CORPUS / lang).rglob("__pycache__")), "build artefacts in the scanned corpus"
    for p in (CORPUS / lang).rglob("*.py"):
        compile(p.read_text(), str(p), "exec")  # in memory: no __pycache__ in the scanned corpus
    if lang == "go" and shutil.which("go"):  # the cheap check: vet type-checks every case
        subprocess.run(["go", "vet", "./..."], cwd=CORPUS / "go", check=True)
    if lang == "c" and shutil.which("clang") and all(i.exists() for i in (*C_INCLUDES, BORINGSSL_INCLUDE)):  # syntax-check every case
        def syntax(p):
            r = subprocess.run(["clang", "-fsyntax-only", "-Wno-deprecated-declarations",
                                *(f"-I{i}" for i in c_includes(p.parent)), f"-I{p.parent}", str(p)],
                               capture_output=True, text=True)
            return p, r.returncode, r.stderr
        with ThreadPoolExecutor() as pool:
            for p, rc, err in pool.map(syntax, sorted((CORPUS / "c").rglob("*.c"))):
                assert rc == 0, f"{p}: {err}"
    for p in (CORPUS / lang).rglob("*.java"):  # javac runs in the CBOMkit adapter; here, the cheap check
        assert p.read_text().startswith(f"package {p.parent.name};"), f"{p}: package must match its case dir"
    return cases


def test_answer_keys():
    for lang in LANGS:
        check_answer_key(lang)


def test_normalize():
    expect = {"SHA-1": "SHA1", "sha1": "SHA1", "SHA256": "SHA2", "secp256r1": "EC", "ECDSA": "EC",
              "RS256": "RSA", "RSA-2048": "RSA", "Ed25519": "EdDSA", "X25519": "X25519", "TripleDES": "3DES",
              "DESede": "3DES", "md5": "MD5", "AES-GCM": "AES", "HMAC-SHA256": "HMAC", "ML-KEM-768": "ML-KEM", "ML-DSA-65": "ML-DSA", "DSA-2048": "DSA",
              "PBKDF2WithHmacSHA256": "PBKDF2", "bcrypt": "BCRYPT", "SCRYPT": "SCRYPT", "Argon2id": "ARGON2", "HS256": "HMAC",
              "Blowfish": "BLOWFISH", "RC2": "RC2", "IDEA": "IDEA", "MD4": "MD4", "MD2": "MD2", "HmacMD5": "HMAC", "HKDF-SHA256": "HKDF", "DES3": "3DES", "ECC": "EC", "SHA-3": "SHA3", "SHA-384": "SHA2", "SHA3-384": "SHA3", "SLH-DSA-SHA2-128s": "SLH-DSA", "SLH_DSA_PURE_SHA2_128S": "SLH-DSA", "SPHINCS+-SHA2-128s-simple": "SLH-DSA", "Falcon-512": "FN-DSA", "FN-DSA-512": "FN-DSA", "SHA1Digest": "SHA1", "SHA256Digest": "SHA2",
              "ECB": None, "": None}
    for raw, fam in expect.items():
        assert normalize_family(raw) == fam, (raw, normalize_family(raw), fam)


def test_matcher():
    cases = [{"id": "x", "category": "direct", "dir": "py/x",
              "assets": [{"file": "py/x/m.py", "lines": [3], "family": "MD5"}]},
             {"id": "n", "category": "negative", "dir": "py/n", "assets": []}]
    s = score([{"file": "py/x/m.py", "line": 4, "family": "md5"},       # within window: TP
               {"file": "py/x/m.py", "line": 4, "family": "MD5"},       # duplicate: ignored
               {"file": "py/x/m.py", "line": 9, "family": "SHA1"},      # wrong line: FP
               {"file": "py/x/m.py", "line": 1, "family": "MD5"},       # MD5 already credited in file: redundant
               {"file": "py/n/m.py", "line": 1, "family": "RSA"},       # negative case: FP
               {"file": "py/x/m.py", "line": 3, "family": "ECB"}], cases)  # no family: unclassified
    o = s["overall"]
    assert (o["tp"], o["fp"], o["fn"]) == (1, 2, 0), o
    assert s["categories"]["negative"]["fp"] == 1 and s["unclassified_findings"] == 1
    assert s["redundant_findings"] == 1
    s = score([], cases)
    assert s["overall"]["recall"] == 0.0 and s["overall"]["precision"] is None


def test_also():
    cases = [{"id": "m", "category": "wrapper", "dir": "py/m", "assets": [
        {"file": "py/m/a.py", "lines": [2], "at": [("py/m/a.py", 2), ("py/m/b.py", 7)], "family": "MD5"}]}]
    assert score([{"file": "py/m/b.py", "line": 7, "family": "MD5"}], cases)["overall"]["tp"] == 1
    assert score([{"file": "py/m/b.py", "line": 2, "family": "MD5"}], cases)["overall"]["tp"] == 0


def test_optional_and_cbom():
    cases = [{"id": "e", "category": "direct", "dir": "py/e", "assets": [
        {"file": "py/e/m.py", "lines": [3], "family": "EdDSA"},
        {"file": "py/e/m.py", "lines": [3], "family": "SHA2", "optional": True}]}]
    o = score([{"file": "py/e/m.py", "line": 3, "family": "Ed25519"},
               {"file": "py/e/m.py", "line": 3, "family": "SHA-512"}], cases)["overall"]
    assert (o["tp"], o["fp"], o["fn"]) == (1, 0, 0), o           # implied SHA-512: neither FP nor TP
    o = score([{"file": "py/e/m.py", "line": 3, "family": "Ed25519"}], cases)["overall"]
    assert o["fn"] == 0                                           # and not required
    assert validate_cbom({"bomFormat": "CycloneDX", "specVersion": "1.6"})["valid"]
    assert not validate_cbom({"bomFormat": "CycloneDX", "specVersion": "1.6",
                              "components": [{"type": "nope", "name": "x"}]})["valid"]


def test_baseline_regression():
    cases = load_cases("python")
    findings = [{**f, "file": f"python/{f['file']}"} for f in baseline.scan(CORPUS / "python", "python")]
    by_case = {d["case"]: d for d in score(findings, cases)["cases"]}
    assert by_case["d05_md5"]["tp"] == 1            # finds a plain md5 call
    assert by_case["n01_comment"]["fp"] > 0         # but flags RSA in a comment


def test_app_upload_matches_benchmark():
    """Scoring an upload in the app gives the same counts as the stored benchmark run."""
    import json
    from app.__main__ import score_upload
    stored = json.loads((ROOT / "results" / "python" / "pqblocks-scan.json").read_text())["score"]["overall"]
    got = score_upload((ROOT / "app" / "sample-cbom.json").read_bytes())  # paths like ./d05_md5/main.py
    assert {k: got["languages"]["python"]["overall"][k] for k in ("tp", "fp", "fn")} == \
           {k: stored[k] for k in ("tp", "fp", "fn")}
    for lang, prefix in (("go", "/home/ci/checkout/corpus/"), ("c", "file:///C:/work/corpus/"), ("java", "C:\\src\\corpus\\")):
        r = json.loads((ROOT / "results" / lang / "regex-baseline.json").read_text())
        sep = "\\" if "\\" in prefix else "/"
        sarif = {"version": "2.1.0", "runs": [{"results": [
            {"ruleId": f["family"], "locations": [{"physicalLocation": {
                "artifactLocation": {"uri": prefix + f["file"].replace("/", sep)}, "region": {"startLine": f["line"]}}}]}
            for f in r["findings"]]}]}
        got = score_upload(json.dumps(sarif).encode())["languages"][lang]["overall"]
        assert {k: got[k] for k in ("tp", "fp", "fn")} == {k: r["score"]["overall"][k] for k in ("tp", "fp", "fn")}, lang


if __name__ == "__main__":
    for lang in LANGS:
        cs = check_answer_key(lang)
        print(f"ok {lang}: {len(cs)} cases, {sum(1 for c in cs for x in c['assets'] if not x.get('optional'))} assets")
    for name, fn in list(globals().items()):
        if name.startswith("test_") and name != "test_answer_keys":
            fn()
    print("ok scorer")
