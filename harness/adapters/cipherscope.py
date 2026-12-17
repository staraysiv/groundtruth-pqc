"""Adapter for cipherscope v0.3.0 (Tree-sitter crypto inventory), pinned in vendor/cipherscope.

Setup (one-off), checked against the release asset's SHA-256:
    gh release download v0.3.0 -R script3r/cipherscope -D vendor/cipherscope -p 'cipherscope-v0.3.0-aarch64-apple-darwin.tar.gz'
Only "algorithm" assets are scored; "library" assets (an import of a crypto library) name no algorithm.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / "vendor" / "cipherscope" / "cipherscope"

NAME = "cipherscope"
LANGS = ("python", "java", "go", "c")
VERSION = (subprocess.run([BIN, "--version"], capture_output=True, text=True).stdout.split() or ["", "?"])[-1] \
    if BIN.exists() else "not installed"


def scan(corpus_root, lang):
    r = subprocess.run([str(BIN), "-r", ".", "--gitignore", "false", "-o", "-"], cwd=corpus_root, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"cipherscope failed ({r.returncode}): {r.stderr[-500:]}")
    rows = [json.loads(line) for line in r.stdout.splitlines() if line.startswith("{")]
    return [{"file": str(Path(x["path"])), "line": x["evidence"]["line"], "family": x["identifier"],
             "raw_rule": x.get("metadata", {}).get("primitive", "")}
            for x in rows if x.get("assetType") == "algorithm"]
