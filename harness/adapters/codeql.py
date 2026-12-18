"""Adapter for CodeQL with its experimental crypto inventory queries (C, Python, Java).

Setup (one-off, macOS; pick the bundle for your OS):
    B=https://github.com/github/codeql-action/releases/download/codeql-bundle-v2.27.7
    curl -fLO $B/codeql-bundle-osx64.tar.zst && curl -fLO $B/codeql-bundle-osx64.tar.zst.checksum.txt
    shasum -a 256 -c codeql-bundle-osx64.tar.zst.checksum.txt && zstd -dc codeql-bundle-osx64.tar.zst | tar -xf - -C vendor

Queries, all run unmodified from the bundle:
    C       cpp/quantum-readiness/cbom/all-cryptographic-algorithms
    Python  py/quantum-readiness/cbom/all-cryptographic-algorithms
    Java    java/quantum/slices/known-*-algorithm (Java has no single all-algorithms query)
CodeQL has no crypto inventory query for Go.

The queries are MIT; the CodeQL CLI is under the GitHub CodeQL Terms and Conditions (free for
research and open-source code), so it is downloaded by you and never committed. C needs a build: the
adapter compiles a temporary copy of each case with clang against the OpenSSL 3.5, libsodium, wolfSSL, mbedTLS and liboqs headers
(C_INCLUDES, default Homebrew's; BoringSSL's for the BoringSSL cases) while CodeQL traces the compiler. Java is compiled the same way, with
the bundle's own JDK 25 against the jars in vendor/java. Python is extracted without a build.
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
PACKS = ROOT / "vendor" / "codeql" / "qlpacks" / "codeql"
JAVAC = ROOT / "vendor" / "codeql" / "tools" / "osx64" / "java-aarch64" / "bin" / "javac"  # the bundle's JDK 25
JAVA_DEPS = ROOT / "vendor" / "java"  # the same jars CBOMkit compiles against (harness/fetch_java_deps.sh)
# Header trees for the C corpus, colon-separated in C_INCLUDES; default: Homebrew openssl@3.5, libsodium, wolfssl, mbedtls, liboqs.
C_INCLUDES = [Path(p) for p in os.environ.get("C_INCLUDES", ":".join(
    f"/opt/homebrew/opt/{f}/include" for f in ("openssl@3.5", "libsodium", "wolfssl", "mbedtls", "liboqs"))).split(":")]
# BoringSSL's headers are also named openssl/*.h, so cases whose dir name contains "boring" get them in place of OpenSSL's.
# Setup: the release tarball, checksum-checked (sha256 422f8e94...), unpacked into vendor/boringssl/src:
#   gh release download 0.20261208.0 -R google/boringssl -p 'boringssl-0.20261208.0.tar.gz' -D vendor/boringssl
BORINGSSL_INCLUDE = Path(os.environ.get("BORINGSSL_INCLUDE", ROOT / "vendor" / "boringssl" / "src" / "include"))


def c_includes(case_dir):
    if "boring" in Path(case_dir).name:
        return [BORINGSSL_INCLUDE, *(i for i in C_INCLUDES if "openssl" not in str(i))]
    return C_INCLUDES
INVENTORY = "experimental/cryptography/inventory/new_models/AllCryptoAlgorithms.ql"
SLICES = "experimental/quantum/InventorySlices/Known{}Algorithm.ql"
QUERIES = {"c": ("cpp", [INVENTORY]), "python": ("python", [INVENTORY]),
           "java": ("java", [SLICES.format(k) for k in
                             ("Asymmetric", "Cipher", "EllipticCurve", "Hashing", "KeyDerivation", "SymmetricCipher")])}

NAME = "codeql"
LANGS = tuple(QUERIES)


def _version():
    if not BIN.exists():
        return "not installed"
    out = subprocess.run([BIN, "version", "--format=json"], capture_output=True, text=True).stdout
    return f"{json.loads(out)['version']} · experimental crypto inventory"


VERSION = _version()


def _run(*args):
    r = subprocess.run([str(BIN), *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"codeql {args[0]} failed ({r.returncode}): {(r.stderr or r.stdout)[-1500:]}")
    return r.stdout


def _xcrun(*args):
    if not shutil.which("xcrun"):
        return None  # not macOS: plain clang finds its own headers
    r = subprocess.run(["xcrun", *args], capture_output=True, text=True)
    return r.stdout.strip() or None


def _c_build(src):
    # CodeQL's tracer runs under Rosetta on Apple silicon: it can't load the arm64-only xcrun shim
    # or follow SIP-protected /bin/sh, so each compile is its own --command naming the real clang
    # and the SDK. Compiles are slow to start under the tracer, so cases share one clang call per
    # header set; a case with its own headers gets its own call, so same-named headers can't clash.
    # Objects are thrown away: only the extraction counts.
    cc = _xcrun("--find", "clang") or "clang"
    sdk = _xcrun("--show-sdk-path")
    groups = {}
    for d in sorted(p for p in src.iterdir() if p.is_dir()):
        own = [d] if any(d.glob("*.h")) else []
        groups.setdefault((tuple(c_includes(d)), tuple(own)), []).extend(sorted(d.glob("*.c")))
    cmds = [f"--working-dir={src.parent}"]  # where clang drops the objects
    for (incs, own), files in groups.items():
        argv = [cc, "-c", *(["-isysroot", sdk] if sdk else []), "-Wno-deprecated-declarations",
                *(f"-I{i}" for i in (*incs, *own)), *map(str, files)]
        cmds.append("--command=" + " ".join(shlex.quote(a) for a in argv))
    return cmds


def _java_build(src, classes):
    # Buildless Java needs a JDK on PATH and has no classpath, so library types would go unresolved:
    # compile the cases with the bundle's javac against the pinned jars, as the CBOMkit adapter does.
    javac = JAVAC if JAVAC.exists() else Path(shutil.which("javac") or "javac")
    # One javac for every case: each case is its own package, so their classes can't clash.
    args = src.parent / "all.javac"  # an @argfile: CodeQL passes shell quotes through literally
    args.write_text("\n".join(f'"{a}"' for a in ["-nowarn", "-cp", f"{JAVA_DEPS}/*", "-d", classes, *sorted(src.rglob("*.java"))]))
    return [f"--command={shlex.quote(str(javac))} @{shlex.quote(str(args))}"]


def scan(corpus_root, lang):
    pack, queries = QUERIES[lang]
    findings = []
    with tempfile.TemporaryDirectory() as tmp:
        src, db = Path(tmp).resolve() / "src", Path(tmp) / "db"  # resolved: macOS reports /private/var
        shutil.copytree(corpus_root, src)
        build = {"c": lambda: _c_build(src), "java": lambda: _java_build(src, Path(tmp) / "classes"),
                 "python": lambda: ["--build-mode=none"]}[lang]()
        _run("database", "create", db, f"--language={pack}",
             f"--source-root={src}", *build, "--overwrite")
        for q in queries:
            path = next(PACKS.glob(f"{pack}-queries/*/{q}"))
            bqrs = Path(tmp) / f"{path.stem}.bqrs"
            _run("query", "run", f"--database={db}", f"--output={bqrs}", "--threads=0", path)
            rows = json.loads(_run("bqrs", "decode", "--format=json", "--entities=url", bqrs))["#select"]["tuples"]
            for element, name, *_ in rows:  # select <element>, <algorithm name or message>
                url = element.get("url") if isinstance(element, dict) else None
                if not url or not url.get("uri", "").startswith("file://"):
                    continue  # no source location (e.g. an element inside a library jar)
                rel = os.path.relpath(url["uri"].removeprefix("file://"), src)
                if rel.startswith(".."):
                    continue  # inside a library's own headers (BoringSSL's sha2.h macros), not the case
                findings.append({"file": rel,
                                 "line": url["startLine"], "family": str(name).removeprefix("Use of algorithm "),
                                 "raw_rule": f"{pack}/{path.stem}"})
    return findings
