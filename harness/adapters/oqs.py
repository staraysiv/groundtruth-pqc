"""Adapter for Open Quantum Secure (oqs-scanner) v2.2.1 with its own ast-grep rule packs.

Setup (one-off), into vendor/ (gitignored), checked against the releases' checksums:
    gh release download v2.2.1 -R jimbo111/open-quantum-secure -D vendor/oqs -p oqs-scanner-darwin-arm64 -p checksums.txt
    gh release download 0.51.4 -R ast-grep/ast-grep -D vendor/astgrep -p app-aarch64-apple-darwin.zip  # then unzip

It runs only its own engines (astgrep, config-scanner, keyfile), so the cipherscope and CryptoScan
binaries in vendor/ don't leak into its score, with --offline and --no-config.
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / "vendor" / "oqs" / "oqs-scanner-darwin-arm64"
ASTGREP = ROOT / "vendor" / "astgrep"

NAME = "oqs-scanner"
LANGS = ("python", "java", "go", "c")
LAST_CBOM = None


def _version():
    if not BIN.exists():
        return "not installed"
    v = subprocess.run([BIN, "version"], capture_output=True, text=True).stdout.splitlines()[0].split()
    ag = subprocess.run([ASTGREP / "ast-grep", "--version"], capture_output=True, text=True).stdout.split()
    return f"{v[-1]} · ast-grep {ag[-1]}"


VERSION = _version()


def scan(corpus_root, lang):
    global LAST_CBOM
    env = {**os.environ, "PATH": f"{ASTGREP}:{os.environ['PATH']}"}
    with tempfile.TemporaryDirectory() as out:
        out = Path(out)
        cmd = [str(BIN), "scan", "--path", str(corpus_root), "--engine", "astgrep,config-scanner,keyfile",
               "--offline", "--no-config", "--no-cache", "--format", "json", "--output", str(out / "r.json"),
               "--output-format", f"cbom={out / 'cbom.json'}"]
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        if not (out / "r.json").exists():
            raise RuntimeError(f"oqs-scanner failed ({r.returncode}): {r.stderr[-500:]}")
        report = json.loads((out / "r.json").read_text())
        LAST_CBOM = json.loads((out / "cbom.json").read_text()) if (out / "cbom.json").exists() else None
    return [{"file": f["location"]["file"], "line": f["location"]["line"],
             "family": (f.get("algorithm") or {}).get("name") or f.get("rawIdentifier") or f["ruleId"],
             "raw_rule": f.get("rawIdentifier") or f["ruleId"]}
            for f in report.get("findings") or [] if f.get("location", {}).get("line")]
