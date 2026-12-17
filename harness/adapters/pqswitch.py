"""Adapter for PQSwitch v1.0.10, pinned in vendor/pqswitch.

Setup (one-off), checked against the release's checksums.txt and the rules file's git blob hash:
    gh release download v1.0.10 -R pqswitch/scanner -D vendor/pqswitch -p pqswitch_1.0.10_darwin_arm64.tar.gz -p checksums.txt
    gh api -H "Accept: application/vnd.github.raw" \\
      "repos/pqswitch/scanner/contents/internal/scanner/rules/crypto_rules.yaml?ref=v1.0.10" \\
      > vendor/pqswitch/internal/scanner/rules/crypto_rules.yaml
The release binary loads its rules from internal/scanner/rules relative to the working directory, so it
runs from vendor/pqswitch. It gets an empty config: the sample .pqswitch.yaml disables the MD5 rule.
Everything else is at its defaults (L0 regex + L1 AST, minimum confidence 0.5).
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT / "vendor" / "pqswitch"
BIN = HOME / "pqswitch"

NAME = "pqswitch"
LANGS = ("python", "java", "go", "c")
VERSION = (subprocess.run([BIN, "--version"], capture_output=True, text=True).stdout.split() or ["?"] * 3)[2] \
    if BIN.exists() else "not installed"


def scan(corpus_root, lang):
    root = Path(corpus_root).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        cfg, out = Path(tmp) / "empty.yaml", Path(tmp) / "r.json"
        cfg.write_text("rules:\n  enabled_rules: []\n  disabled_rules: []\n")
        r = subprocess.run([str(BIN), "scan", str(root), "--config", str(cfg), "--output", "json", "--output-file", str(out)],
                           cwd=HOME, capture_output=True, text=True)
        if not out.exists():
            raise RuntimeError(f"pqswitch failed ({r.returncode}): {r.stderr[-500:]}")
        report = json.loads(out.read_text())
    return [{"file": os.path.relpath(Path(f["file"]).resolve(), root), "line": f["line"],
             "family": f.get("algorithm") or f.get("metadata", {}).get("match_text") or f["rule_id"], "raw_rule": f["rule_id"]}
            for f in report.get("crypto_findings") or [] if f.get("line")]
