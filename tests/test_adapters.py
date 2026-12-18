"""Unit checks for every scanner adapter's output parsing, with the scanner's process faked: no scanner,
Docker or network is needed. Run: python3 tests/test_adapters.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from harness.adapters import (baseline, cbomkit, cipherscope, codeql, cryptoscan, cryptosweep, oqs, pqblocks,  # noqa: E402
                              pqccbomscan, pqswitch, qcbom, semgrep, torvon)


def done(stdout="", rc=0, stderr="boom"):
    return subprocess.CompletedProcess([], rc, stdout, stderr)


def arg(argv, flag):
    return argv[argv.index(flag) + 1]


def mount(argv, inside):
    """The host side of a docker -v host:inside mount."""
    return next(a.split(":")[0] for a in argv if a.endswith(":" + inside))


def write(path, obj):
    Path(path).write_text(json.dumps(obj))


def fails(fn, *a, match=""):
    try:
        fn(*a)
    except RuntimeError as e:
        assert match in str(e), e
        return
    raise AssertionError(f"{fn.__module__}.{fn.__name__} did not fail")


def faked(module, run):
    return mock.patch.object(module.subprocess, "run", side_effect=lambda argv, **kw: run([str(a) for a in argv], kw))


def test_baseline(tmp):
    (tmp / "a").mkdir()
    (tmp / "a" / "x.py").write_text("import hashlib\nh = hashlib.md5(b'x')\n")
    assert baseline.scan(tmp) == [{"file": "a/x.py", "line": 2, "family": "md5", "raw_rule": "md5"}]


def test_cipherscope(tmp):
    rows = [{"assetType": "algorithm", "path": "a/./x.py", "identifier": "AES", "evidence": {"line": 3},
             "metadata": {"primitive": "block-cipher"}},
            {"assetType": "library", "path": "a/x.py", "identifier": "openssl", "evidence": {"line": 1}},
            {"assetType": "algorithm", "path": "b.py", "identifier": "MD5", "evidence": {"line": 9}}]
    out = "log line\n" + "\n".join(map(json.dumps, rows))
    with faked(cipherscope, lambda argv, kw: done(out)):
        assert cipherscope.scan(tmp, "python") == [
            {"file": "a/x.py", "line": 3, "family": "AES", "raw_rule": "block-cipher"},
            {"file": "b.py", "line": 9, "family": "MD5", "raw_rule": ""}]
    with faked(cipherscope, lambda argv, kw: done(rc=2)):
        fails(cipherscope.scan, tmp, "python", match="cipherscope failed (2)")


def test_cryptoscan(tmp):
    report = {"findings": [
        {"file": str(tmp / "a" / "x.go"), "line": 4, "algorithm": "ECC", "match": "ed25519", "id": "ecc-1-abc"},
        {"file": str(tmp / "a" / "x.go"), "line": 5, "algorithm": "ECC", "match": "curve stuff", "id": "ecc-1-def"},
        {"file": str(tmp / "a" / "y.go"), "line": 6, "type": "RSA", "id": "rsa"},
        {"file": str(tmp / "a" / "y.go"), "line": 0, "algorithm": "AES", "id": "aes"}]}
    def run(argv, kw):
        write(arg(argv, "--output"), report if arg(argv, "--format") == "json" else {"bomFormat": "CycloneDX"})
        return done()
    with faked(cryptoscan, run):
        assert cryptoscan.scan(tmp, "go") == [
            {"file": "a/x.go", "line": 4, "family": "ed25519", "raw_rule": "ecc"},   # ECC narrowed by the matched text
            {"file": "a/x.go", "line": 5, "family": "ECC", "raw_rule": "ecc"},       # nothing better to narrow to
            {"file": "a/y.go", "line": 6, "family": "RSA", "raw_rule": "rsa"}]       # lineless finding dropped
        assert cryptoscan.LAST_CBOM == {"bomFormat": "CycloneDX"}
    with faked(cryptoscan, lambda argv, kw: done(rc=1)):
        fails(cryptoscan.scan, tmp, "go", match="cryptoscan failed (1)")


def test_pqblocks(tmp):
    cbom = {"components": [{"name": "ML-KEM-768", "evidence": {"occurrences": [{"location": "a/./k.py", "line": 2},
                                                                               {"location": "b/k.py", "line": 7}]}}]}
    def run(argv, kw):
        write(arg(argv, "--cbom"), cbom)
        return done()
    with faked(pqblocks, run):
        assert pqblocks.scan(tmp, "python") == [
            {"file": "a/k.py", "line": 2, "family": "ML-KEM-768", "raw_rule": "ML-KEM-768"},
            {"file": "b/k.py", "line": 7, "family": "ML-KEM-768", "raw_rule": "ML-KEM-768"}]
        assert pqblocks.LAST_CBOM == cbom
    with faked(pqblocks, lambda argv, kw: done(rc=1)):
        fails(pqblocks.scan, tmp, "python", match="pqblocks-scan failed (1)")


def test_pqswitch(tmp):
    report = {"crypto_findings": [
        {"file": str(tmp / "a" / "x.c"), "line": 3, "algorithm": "RSA", "rule_id": "rsa-keygen"},
        {"file": str(tmp / "a" / "x.c"), "line": 4, "metadata": {"match_text": "SHA1("}, "rule_id": "weak-hash"},
        {"file": str(tmp / "a" / "x.c"), "line": 5, "rule_id": "tls-config"},
        {"file": str(tmp / "a" / "x.c"), "rule_id": "no-line"}]}
    def run(argv, kw):
        assert "enabled_rules: []" in Path(arg(argv, "--config")).read_text()  # an empty config, so no rule is switched off
        write(arg(argv, "--output-file"), report)
        return done()
    with faked(pqswitch, run):
        assert [(f["file"], f["line"], f["family"]) for f in pqswitch.scan(tmp, "c")] == [
            ("a/x.c", 3, "RSA"), ("a/x.c", 4, "SHA1("), ("a/x.c", 5, "tls-config")]
    with faked(pqswitch, lambda argv, kw: done(rc=1)):
        fails(pqswitch.scan, tmp, "c", match="pqswitch failed (1)")


def test_qcbom(tmp):
    assert qcbom._family({"name": "RSA"}) == "RSA"
    assert qcbom._family({"name": "signature", "parameter_set": "ECDSA-P256"}) == "ECDSA-P256"
    assert qcbom._family({"name": "signature"}) == "signature"
    findings = [{"surface": "source", "location": {"path": "a/./x.py", "start_line": 2}, "crypto": {"name": "AES", "primitive": "ae"}},
                {"surface": "dependency", "location": {"path": "go.mod", "start_line": 1}, "crypto": {"name": "AES"}},
                {"surface": "source", "location": {"path": "a/x.py"}, "crypto": {"name": "AES"}}]
    def run(argv, kw):
        out = Path(arg(argv, "--out"))
        write(out / "findings.json", findings)
        write(out / "cbom.json", {"components": []})
        return done()
    with faked(qcbom, run):
        assert qcbom.scan(tmp, "python") == [{"file": "a/x.py", "line": 2, "family": "AES", "raw_rule": "ae"}]
        assert qcbom.LAST_CBOM == {"components": []}
    with faked(qcbom, lambda argv, kw: done(rc=1)):
        fails(qcbom.scan, tmp, "python", match="qcbom failed (1)")


def test_oqs(tmp):
    report = {"findings": [
        {"location": {"file": "a/x.java", "line": 3}, "algorithm": {"name": "RSA"}, "rawIdentifier": "KeyPairGenerator", "ruleId": "r1"},
        {"location": {"file": "a/x.java", "line": 4}, "algorithm": None, "rawIdentifier": "SHA-1", "ruleId": "r2"},
        {"location": {"file": "a/x.java", "line": 5}, "ruleId": "r3"},
        {"location": {"file": "a/x.java"}, "ruleId": "r4"}]}
    def run(argv, kw, cbom=True):
        assert "--offline" in argv and "--no-config" in argv
        assert kw["env"]["PATH"].startswith(str(oqs.ASTGREP))  # ast-grep comes from vendor/, not the host
        write(arg(argv, "--output"), report)
        if cbom:
            write(arg(argv, "--output-format").split("=", 1)[1], {"components": [1]})
        return done()
    with faked(oqs, run):
        assert [(f["line"], f["family"], f["raw_rule"]) for f in oqs.scan(tmp, "java")] == [
            (3, "RSA", "KeyPairGenerator"), (4, "SHA-1", "SHA-1"), (5, "r3", "r3")]
        assert oqs.LAST_CBOM == {"components": [1]}
    with faked(oqs, lambda argv, kw: run(argv, kw, cbom=False)):
        oqs.scan(tmp, "java")
        assert oqs.LAST_CBOM is None  # no CBOM written: no validity check, not a crash
    with faked(oqs, lambda argv, kw: done(rc=3)):
        fails(oqs.scan, tmp, "java", match="oqs-scanner failed (3)")


def test_pqccbomscan(tmp):
    import re
    rules = {"SHA-1/SHA1": re.compile(r"sha-?1", re.I), "ECDSA/EdDSA": re.compile(r"ed25519|ecdsa", re.I)}
    report = {"findings": [{"file": "a/./x.py", "line": 2, "algorithm": "SHA-1/SHA1", "snippet": "hashlib.sha1(b'')"},
                           {"file": "a/x.py", "line": 3, "algorithm": "ECDSA/EdDSA", "snippet": "sign(key)"},
                           {"file": "a/x.py", "line": 4, "algorithm": "AES", "snippet": "AES.new(k)"}]}
    def run(argv, kw):
        write(arg(argv, "--json-out"), report)
        write(arg(argv, "--cbom-out"), {"components": []})
        return done()
    with faked(pqccbomscan, run), mock.patch.object(pqccbomscan, "_rules", return_value=rules):
        assert [(f["file"], f["family"], f["raw_rule"]) for f in pqccbomscan.scan(tmp, "python")] == [
            ("a/x.py", "sha1", "SHA-1/SHA1"),          # a combined rule narrowed by its own regex on the snippet
            ("a/x.py", "ECDSA/EdDSA", "ECDSA/EdDSA"),  # regex finds nothing: the rule name stays
            ("a/x.py", "AES", "AES")]
    with faked(pqccbomscan, lambda argv, kw: done(rc=1)), mock.patch.object(pqccbomscan, "_rules", return_value=rules):
        fails(pqccbomscan.scan, tmp, "python", match="pqc-cbom-scan failed (1)")


def test_pqccbomscan_rules(tmp):
    pkg = tmp / "pqc_cbom_scan"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    (pkg / "scanner.py").write_text("import re\n_RULES = [('SHA-1/SHA1', 'hash', 'weak', re.compile('sha1')),"
                                    " ('AES', 'cipher', 'ok', re.compile('aes'))]\n")
    sys.modules.pop("pqc_cbom_scan", None), sys.modules.pop("pqc_cbom_scan.scanner", None)
    with mock.patch.object(pqccbomscan, "SRC", tmp):
        rules = pqccbomscan._rules()
    assert {k: v.pattern for k, v in rules.items()} == {"SHA-1/SHA1": "sha1", "AES": "aes"}
    assert str(tmp) not in sys.path  # the vendored source is taken off the path again
    sys.modules.pop("pqc_cbom_scan", None), sys.modules.pop("pqc_cbom_scan.scanner", None)


def test_semgrep(tmp):
    results = {"results": [
        {"check_id": "python.crypto.insecure-hash-algorithm-md5", "path": str(tmp / "a" / "x.py"), "start": {"line": 2}},
        {"check_id": "python.crypto.insecure-hash-function", "path": str(tmp / "a" / "x.py"), "start": {"line": 3},
         "extra": {"message": "Detected SHA1 hash", "lines": "hashlib.sha1()"}},
        {"check_id": "python.crypto.use-defused", "path": str(tmp / "a" / "x.py"), "start": {"line": 4},
         "extra": {"message": "unsafe", "lines": "Cipher(algorithms.AES(k))"}},
        {"check_id": "python.crypto.generic", "path": str(tmp / "a" / "x.py"), "start": {"line": 5}, "extra": {}}]}
    with faked(semgrep, lambda argv, kw: done(json.dumps(results), rc=1)):
        assert [(f["file"], f["line"], f["family"]) for f in semgrep.scan(tmp, "python")] == [
            ("a/x.py", 2, "insecure-hash-algorithm-md5"), ("a/x.py", 3, "Detected SHA1 hash"),
            ("a/x.py", 4, "Cipher(algorithms.AES(k))"), ("a/x.py", 5, "generic")]
    with faked(semgrep, lambda argv, kw: (_ for _ in ()).throw(AssertionError("metrics on"))
               if "--metrics=off" not in argv else done('{"results": []}')):
        assert semgrep.scan(tmp, "java") == []
    with faked(semgrep, lambda argv, kw: done(rc=2)):
        fails(semgrep.scan, tmp, "python", match="semgrep failed (2)")


def test_cryptosweep(tmp):
    report = {"findings": [{"location": {"path": "a/x.go", "line": 2}, "algorithm": "md5", "ruleId": "weak-hash"},
                           {"location": {"path": "a/x.go", "line": 3}, "algorithm": "unknown", "ruleId": "rsa-keygen", "title": "t"},
                           {"location": {"path": "a/x.go", "line": 4}, "ruleId": "custom", "title": "Uses ChaCha20"},
                           {"location": {"path": "a/x.go", "line": 5}, "algorithm": "thing", "ruleId": "other"},
                           {"location": {"path": "a/x.go"}, "algorithm": "md5"}, {"algorithm": "md5"}]}
    def run(argv, kw):
        assert "--network" in argv and arg(argv, "--network") == "none"
        out = Path(mount(argv, "/out"))
        write(out / "report.json", report)
        write(out / "cbom.json", {"components": []})
        return done()
    with faked(cryptosweep, run):
        assert [(f["line"], f["family"]) for f in cryptosweep.scan(tmp, "go")] == [
            (2, "md5"), (3, "rsa-keygen"), (4, "Uses ChaCha20"), (5, "thing")]
        assert cryptosweep.LAST_CBOM == {"components": []}


def test_torvon(tmp):
    assert torvon._family({"algorithm": "RSA"}) == "RSA"
    assert torvon._family({"algorithm": "ECKeyPairGenerator", "family": "elliptic-curve"}) == "elliptic-curve"
    assert torvon._family({"algorithm": "Thing"}) == "Thing"
    findings = {"findings": [{"file": "a/X.java", "line": 3, "algorithm": "AES", "rule": "cipher"},
                             {"file": "a/X.java", "line": None, "algorithm": "AES", "rule": "cipher"}]}
    def run(argv, kw, ok=True):
        assert arg(argv, "--network") == "none"
        out = Path(mount(argv, "/out"))
        if ok:
            write(out / "torvon.findings.json", findings)
            write(out / "torvon.cbom.json", {"components": []})
        return done()
    with faked(torvon, run):
        assert torvon.scan(tmp, "java") == [{"file": "a/X.java", "line": 3, "family": "AES", "raw_rule": "cipher"}]
    with faked(torvon, lambda argv, kw: run(argv, kw, ok=False)):
        fails(torvon.scan, tmp, "java", match="torvon failed")


def test_cbomkit(tmp):
    (tmp / "a").mkdir()
    (tmp / "a" / "x.py").write_text("x = 1\n")
    bom = {"components": [
        {"name": "AES", "cryptoProperties": {"assetType": "algorithm", "algorithmProperties": {"primitive": "ae"}},
         "evidence": {"occurrences": [{"location": "workspace/a/x.py", "line": 1}]}},
        {"name": "key@1", "cryptoProperties": {"assetType": "related-crypto-material"},
         "evidence": {"occurrences": [{"location": "workspace/a/x.py", "line": 1}]}},
        {"name": "SHA256", "cryptoProperties": {"assetType": "algorithm"}}]}
    calls = []
    def run(argv, kw, rc=0):
        calls.append(argv)
        if argv[:3] == ["docker", "run", "--rm"]:
            work = Path(mount(argv, "/workspace"))
            assert (work / "a" / "x.py").exists() and (work / "pyproject.toml").exists()
            (work / ".cbom").mkdir(exist_ok=True)
            write(work / ".cbom" / "cbom.json", bom)
        return done(rc=rc)
    with faked(cbomkit, run):
        assert cbomkit.scan(tmp, "python") == [{"file": "a/x.py", "line": 1, "family": "AES", "raw_rule": "ae"}]
        assert cbomkit.LAST_CBOM == bom
    assert sum(c[:2] == ["docker", "run"] for c in calls) == 1  # Python: no compile step
    with faked(cbomkit, lambda argv, kw: run(argv, kw, rc=125)):
        fails(cbomkit.scan, tmp, "python", match="cbomkit container failed (125)")
    with mock.patch.object(cbomkit, "JAVA_DEPS", tmp / "no-jars"):
        fails(cbomkit.scan, tmp, "java", match="no jars in")


def test_codeql(tmp):
    with mock.patch.object(codeql, "C_INCLUDES", [Path("/inc/openssl@3.5/include"), Path("/inc/libsodium/include")]), \
         mock.patch.object(codeql, "BORINGSSL_INCLUDE", Path("/inc/boringssl")):
        assert codeql.c_includes("x/c01_plain") == codeql.C_INCLUDES
        assert codeql.c_includes("x/c09_boring_mlkem") == [Path("/inc/boringssl"), Path("/inc/libsodium/include")]
        src = tmp / "csrc"
        for d, files in {"c01_plain": ["a.c"], "c02_plain": ["b.c"], "c03_own": ["c.c", "own.h"], "c04_boring": ["d.c"]}.items():
            (src / d).mkdir(parents=True)
            for f in files:
                (src / d / f).write_text("")
        with mock.patch.object(codeql, "_xcrun", return_value=None):
            cmds = codeql._c_build(src)
        assert cmds[0] == f"--working-dir={tmp}"
        assert len(cmds) == 4, cmds  # the two plain cases share a clang call; own headers and BoringSSL get their own
        assert "a.c" in cmds[1] and "b.c" in cmds[1] and "-I/inc/boringssl" in cmds[3] and "openssl@3.5" not in cmds[3]
    jsrc = tmp / "jsrc" / "src"
    (jsrc / "d01").mkdir(parents=True)
    (jsrc / "d01" / "Main.java").write_text("")
    cmd = codeql._java_build(jsrc, tmp / "classes")
    argfile = (jsrc.parent / "all.javac").read_text().splitlines()
    assert cmd[0].startswith("--command=") and cmd[0].endswith("all.javac") and argfile[0] == '"-nowarn"'
    assert any(a.endswith('Main.java"') for a in argfile)
    with mock.patch.object(codeql.shutil, "which", return_value=None):
        assert codeql._xcrun("--find", "clang") is None

    packs = tmp / "packs"
    q = packs / "python-queries" / "1.0" / codeql.INVENTORY
    q.parent.mkdir(parents=True)
    q.write_text("")
    (tmp / "py" / "a").mkdir(parents=True)
    def run(argv, kw):
        if argv[1:3] == ["bqrs", "decode"]:
            src = next(Path(a.split("=", 1)[1]) for a in seen if a.startswith("--source-root="))
            rows = [[{"url": {"uri": f"file://{src}/a/x.py", "startLine": 3}}, "Use of algorithm SHA256"],
                    [{"url": {"uri": f"file://{src.parent}/lib/h.py", "startLine": 1}}, "MD5"],  # outside the case
                    [{"url": {"uri": "jar:lib.jar!/X.class"}}, "AES"], ["no element", "RSA"]]
            return done(json.dumps({"#select": {"tuples": rows}}))
        seen.extend(argv)
        return done()
    seen = []
    with faked(codeql, run), mock.patch.object(codeql, "PACKS", packs):
        assert codeql.scan(tmp / "py", "python") == [
            {"file": "a/x.py", "line": 3, "family": "SHA256", "raw_rule": "python/AllCryptoAlgorithms"}]
    assert "--build-mode=none" in seen
    with faked(codeql, lambda argv, kw: done(rc=2, stderr="bad db")), mock.patch.object(codeql, "PACKS", packs):
        fails(codeql.scan, tmp / "py", "python", match="codeql database failed (2): bad db")


def main():
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for t in tests:
        with tempfile.TemporaryDirectory() as d:
            t(Path(d).resolve())
    print(f"ok, {len(tests)} adapters")


if __name__ == "__main__":
    main()
