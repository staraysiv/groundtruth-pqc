"""Adapter for qcbom-scanner v0.1.1 (Go crypto inventory MVP), pinned in vendor/qcbom.

Setup (one-off), checked against the release's checksums.txt:
    gh release download v0.1.1 -R roottusk/qcbom-scanner -D vendor/qcbom -p 'qcbom-scanner_0.1.1_darwin_arm64.tar.gz' -p checksums.txt
Its detectors cover Python, Java, Go, TypeScript/JavaScript and C#; not C.
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

from scoring.score import normalize_family

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / "vendor" / "qcbom" / "qcbom"

NAME = "qcbom-scanner"
LANGS = ("python", "java", "go")
LAST_CBOM = None
VERSION = (subprocess.run([BIN, "version"], capture_output=True, text=True).stdout.split() or ["", "?"])[-1] \
    if BIN.exists() else "not installed"


def _family(c):
    """The name ("RSA", "ECDSA"), or the parameter set when the name is generic."""
    return c["name"] if normalize_family(c["name"]) else c.get("parameter_set") or c["name"]


def scan(corpus_root, lang):
    global LAST_CBOM
    with tempfile.TemporaryDirectory() as out:
        r = subprocess.run([str(BIN), "scan", str(corpus_root), "--out", out], capture_output=True, text=True)
        if not (Path(out) / "findings.json").exists():
            raise RuntimeError(f"qcbom failed ({r.returncode}): {r.stderr[-500:]}")
        findings = json.loads((Path(out) / "findings.json").read_text())
        LAST_CBOM = json.loads((Path(out) / "cbom.json").read_text())
    return [{"file": os.path.normpath(f["location"]["path"]), "line": f["location"]["start_line"],
             "family": _family(f["crypto"]), "raw_rule": f["crypto"].get("primitive", "")}
            for f in findings if f.get("surface") == "source" and f["location"].get("start_line")]
