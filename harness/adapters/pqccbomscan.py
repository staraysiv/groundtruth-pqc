"""Adapter for pqc-cbom-scan v0.3.0 (line-by-line regex scanner), pinned in vendor/pqccbomscan.

Setup (one-off): the four files of src/pqc_cbom_scan at tag v0.3.0 (commit 29c5aa6), each checked against
its git blob hash, since the project publishes no release files:
    gh api 'repos/miladsaraf/pqc-cbom-scan/contents/src/pqc_cbom_scan/<file>?ref=29c5aa6cff4e'
Some of its rules name a group ("ECDSA/ECDH" also matches Ed25519 and X25519, "ML-KEM/ML-DSA" both PQC
schemes); for those the family comes from the text its own rule matched on the line.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from scoring.score import normalize_family

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "vendor" / "pqccbomscan" / "src"

NAME = "pqc-cbom-scan"
LANGS = ("python", "java", "go", "c")
LAST_CBOM = None
VERSION = "0.3.0 · `29c5aa6`" if SRC.exists() else "not installed"
_CLI = "import sys; sys.path.insert(0, sys.argv.pop(1)); from pqc_cbom_scan.cli import main; sys.exit(main())"


def _rules():
    sys.path.insert(0, str(SRC))
    try:
        from pqc_cbom_scan.scanner import _RULES
    finally:
        sys.path.remove(str(SRC))
    return {algo: rx for algo, _, _, rx in _RULES}


def scan(corpus_root, lang):
    global LAST_CBOM
    rules = _rules()
    with tempfile.TemporaryDirectory() as out:
        rep, cbom = Path(out) / "r.json", Path(out) / "cbom.json"
        r = subprocess.run([sys.executable, "-I", "-c", _CLI, str(SRC), "scan", str(corpus_root),
                            "--json-out", str(rep), "--cbom-out", str(cbom)], capture_output=True, text=True)
        if not rep.exists():
            raise RuntimeError(f"pqc-cbom-scan failed ({r.returncode}): {r.stderr[-500:]}")
        report = json.loads(rep.read_text())
        LAST_CBOM = json.loads(cbom.read_text())

    def family(f):
        algo = f["algorithm"]
        if "/" in algo:
            m = rules[algo].search(f["snippet"])
            if m and normalize_family(m.group(0)):
                return m.group(0)
        return algo
    return [{"file": os.path.normpath(f["file"]), "line": f["line"], "family": family(f), "raw_rule": f["algorithm"]}
            for f in report["findings"]]
