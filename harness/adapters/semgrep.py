"""Adapter for Semgrep CE with the community crypto rules, pinned in vendor/semgrep-rules.

Setup (one-off):
    python3 -m venv .venv && .venv/bin/pip install semgrep
    git clone --depth 1 https://github.com/semgrep/semgrep-rules vendor/semgrep-rules

The rules are under the Semgrep Rules License (not OSI open source): they are run as-is and never
committed to this repo. Semgrep is a misuse detector, not an inventory tool, so it reports only
weak or misused crypto. The benchmark scores it on the same full answer key as everyone else.
"""
import json
import os
import subprocess
from pathlib import Path

from scoring.score import normalize_family

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / ".venv" / "bin" / "semgrep"
RULES = ROOT / "vendor" / "semgrep-rules"
CONFIGS = {"python": ["python/cryptography", "python/lang/security", "python/pycryptodome", "python/jwt"],
           "java": ["java/lang/security/audit/crypto", "java/java-jwt", "java/jjwt"],
           "go": ["go/lang/security/audit/crypto"]}

NAME = "semgrep"
LANGS = tuple(CONFIGS)  # the community rules have no crypto rules for C


def _version():
    if not BIN.exists() or not RULES.exists():
        return "not installed"
    eng = subprocess.run([BIN, "--version"], capture_output=True, text=True).stdout.strip()
    rules = subprocess.run(["git", "-C", RULES, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    return f"{eng} · rules {rules}"


VERSION = _version()


def scan(corpus_root, lang):
    cmd = [str(BIN), "scan", "--json", "--quiet", "--metrics=off", "--disable-version-check", "--no-git-ignore"]
    for c in CONFIGS[lang]:
        if (RULES / c).exists():
            cmd += ["--config", str(RULES / c)]
    out = subprocess.run(cmd + [str(corpus_root)], capture_output=True, text=True)
    if out.returncode not in (0, 1):  # 1 = findings present
        raise RuntimeError(f"semgrep failed ({out.returncode}): {out.stderr[-500:]}")
    findings = []
    for r in json.loads(out.stdout)["results"]:
        rule = r["check_id"].rsplit(".", 1)[-1]
        # Rule ids usually name the algorithm (insecure-hash-algorithm-md5); generic ones
        # (insecure-hash-function) don't, so fall back to Semgrep's message, then the matched code.
        extra = r.get("extra", {})
        family = next((s for s in (rule, extra.get("message"), extra.get("lines")) if normalize_family(s)), rule)
        findings.append({"file": os.path.relpath(r["path"], corpus_root), "line": r["start"]["line"],
                         "family": family, "raw_rule": r["check_id"]})
    return findings
