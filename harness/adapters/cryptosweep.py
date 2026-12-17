"""Adapter for cryptosweep (MIT), run in Docker with --network none and the corpus read-only.

Setup (one-off):
    git clone https://github.com/maximilliangrand/cryptosweep vendor/cryptosweep
    docker build -f harness/docker/cryptosweep.Dockerfile -t groundtruth/cryptosweep:<commit> .
"""
import json
import subprocess
import tempfile
from pathlib import Path

from scoring.score import normalize_family

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "vendor" / "cryptosweep"
LANGS = ("python", "java", "go")  # cryptosweep 0.2.0 classifies no other source language
NAME = "cryptosweep"
LAST_CBOM = None  # the CBOM from the most recent scan, for the CycloneDX validity check


def _commit():
    if not SRC.exists():
        return None
    return subprocess.run(["git", "-C", SRC, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


COMMIT = _commit()
IMAGE = f"groundtruth/cryptosweep:{COMMIT}"


def _version():
    if not COMMIT or subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode:
        return "not installed"
    v = subprocess.run(["docker", "run", "--rm", "--network", "none", IMAGE, "version"],
                       capture_output=True, text=True).stdout.strip()
    return f"{v} · {COMMIT}"


VERSION = _version()


def scan(corpus_root, lang=None):
    global LAST_CBOM
    with tempfile.TemporaryDirectory() as out:
        Path(out).chmod(0o777)  # the container runs as the unprivileged 'node' user
        subprocess.run(["docker", "run", "--rm", "--network", "none",
                        "-v", f"{corpus_root}:/corpus:ro", "-v", f"{out}:/out", IMAGE,
                        "scan", "/corpus", "--out", "/out/report.json", "--cbom", "/out/cbom.json"],
                       capture_output=True, text=True, check=True)
        report = json.loads((Path(out) / "report.json").read_text())
        LAST_CBOM = json.loads((Path(out) / "cbom.json").read_text())
    findings = []
    for f in report["findings"]:
        loc = f.get("location") or {}
        if not loc.get("path") or not loc.get("line"):
            continue
        family = next((s for s in (f.get("algorithm"), f.get("ruleId"), f.get("title")) if normalize_family(s)),
                      f.get("algorithm") or f.get("ruleId"))
        findings.append({"file": loc["path"], "line": loc["line"], "family": family, "raw_rule": f.get("ruleId")})
    return findings
