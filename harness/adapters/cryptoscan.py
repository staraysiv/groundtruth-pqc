"""Adapter for CryptoScan v1.5.0 (CSNP QRAMM toolkit), pinned in vendor/cryptoscan.

Setup (one-off), checked against the release's checksums.txt:
    gh release download v1.5.0 -R csnp/cryptoscan -D vendor/cryptoscan -p cryptoscan_1.5.0_darwin_arm64.tar.gz -p checksums.txt
Runs with --no-config, so a .cryptoscan.yaml in the scanned tree can't hide findings. CryptoScan names
every elliptic-curve algorithm "ECC"; the answer key keeps Ed25519 and X25519 apart from the NIST curves,
so for "ECC" the family comes from the text CryptoScan matched (as the Semgrep adapter falls back to
the matched code for generic rule names).
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

from scoring.score import normalize_family

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / "vendor" / "cryptoscan" / "cryptoscan"

NAME = "cryptoscan"
LANGS = ("python", "java", "go", "c")
LAST_CBOM = None
VERSION = (subprocess.run([BIN, "version"], capture_output=True, text=True).stdout.split() or ["", "?"])[1] \
    if BIN.exists() else "not installed"


def _run(corpus_root, fmt, out):
    r = subprocess.run([str(BIN), "scan", str(corpus_root), "--no-config", "--format", fmt, "--output", str(out)],
                       capture_output=True, text=True)
    if not out.exists():
        raise RuntimeError(f"cryptoscan failed ({r.returncode}): {r.stderr[-500:]}")
    return json.loads(out.read_text())


def scan(corpus_root, lang):
    global LAST_CBOM
    root = Path(corpus_root).resolve()
    with tempfile.TemporaryDirectory() as out:
        report = _run(root, "json", Path(out) / "r.json")
        LAST_CBOM = _run(root, "cbom", Path(out) / "cbom.json")
    def family(f):
        alg = f.get("algorithm") or f.get("type") or f.get("match")
        return f["match"] if alg == "ECC" and normalize_family(f.get("match")) else alg
    return [{"file": os.path.relpath(Path(f["file"]).resolve(), root), "line": f["line"], "family": family(f),
             "raw_rule": f["id"].split("-1-")[0]}
            for f in report.get("findings") or [] if f.get("line")]
