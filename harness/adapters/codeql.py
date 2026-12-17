"""Adapter for CodeQL with its C/C++ crypto inventory query (cpp/quantum-readiness/cbom/all-cryptographic-algorithms).

Setup (one-off, macOS; pick the bundle for your OS):
    B=https://github.com/github/codeql-action/releases/download/codeql-bundle-v2.27.7
    curl -fLO $B/codeql-bundle-osx64.tar.zst && curl -fLO $B/codeql-bundle-osx64.tar.zst.checksum.txt
    shasum -a 256 -c codeql-bundle-osx64.tar.zst.checksum.txt && zstd -dc codeql-bundle-osx64.tar.zst | tar -xf - -C vendor

The queries are MIT; the CodeQL CLI is under the GitHub CodeQL Terms and Conditions (free for
research and open-source code), so it is downloaded by you and never committed. CodeQL needs a build
to see C code: the adapter compiles a temporary copy of each case with clang against OpenSSL 3.5
headers (OPENSSL_INCLUDE, default Homebrew's openssl@3.5) while CodeQL traces the compiler.
# ponytail: runs on the host like Semgrep, not in a network-off container.
"""
import json
import os
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / "vendor" / "codeql" / "codeql"
QUERY = "experimental/cryptography/inventory/new_models/AllCryptoAlgorithms.ql"
INCLUDE = Path(os.environ.get("OPENSSL_INCLUDE", "/opt/homebrew/opt/openssl@3.5/include"))

NAME = "codeql"
LANGS = ("c",)


def _version():
    if not BIN.exists():
        return "not installed"
    out = subprocess.run([BIN, "version", "--format=json"], capture_output=True, text=True).stdout
    return f"{json.loads(out)['version']} · cpp-queries inventory"


VERSION = _version()


def _run(*args):
    r = subprocess.run([str(BIN), *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"codeql {args[0]} failed ({r.returncode}): {(r.stderr or r.stdout)[-1500:]}")


def _xcrun(*args):
    if not shutil.which("xcrun"):
        return None  # not macOS: plain clang finds its own headers
    r = subprocess.run(["xcrun", *args], capture_output=True, text=True)
    return r.stdout.strip() or None


def scan(corpus_root, lang):
    query = next((ROOT / "vendor" / "codeql" / "qlpacks" / "codeql").glob(f"cpp-queries/*/{QUERY}"))
    with tempfile.TemporaryDirectory() as tmp:
        src, db, sarif = Path(tmp) / "src", Path(tmp) / "db", Path(tmp) / "out.sarif"
        shutil.copytree(corpus_root, src)
        # CodeQL's tracer runs under Rosetta on Apple silicon: it can't load the arm64-only xcrun shim
        # or follow SIP-protected /bin/sh, so each compile is its own --command naming the real clang
        # and the SDK. One object per file: every case is its own program.
        cc = _xcrun("--find", "clang") or "clang"
        sdk = _xcrun("--show-sdk-path")
        cmds = []
        for f in sorted(src.glob("*/*.c")):
            argv = [cc, "-c", *(["-isysroot", sdk] if sdk else []), "-Wno-deprecated-declarations",
                    f"-I{INCLUDE}", f"-I{f.parent}", str(f), "-o", f"{f}.o"]
            cmds.append("--command=" + " ".join(shlex.quote(a) for a in argv))
        _run("database", "create", db, "--language=cpp", f"--source-root={src}", *cmds, "--overwrite")
        _run("database", "analyze", db, query, "--format=sarif-latest", f"--output={sarif}", "--threads=0")
        results = json.loads(sarif.read_text())["runs"][0]["results"]
    findings = []
    for r in results:
        loc = r["locations"][0]["physicalLocation"]
        # results at one location share a message: "AES256\nUse of algorithm GCM" is two algorithms
        for name in r["message"]["text"].removeprefix("Use of algorithm ").split("\nUse of algorithm "):
            findings.append({"file": loc["artifactLocation"]["uri"], "line": loc["region"]["startLine"],
                             "family": name, "raw_rule": r.get("ruleId")})
    return findings
