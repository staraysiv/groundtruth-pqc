"""Adapter for Torvon v0.1.2 (Rust, offline crypto scanner), run in Docker from the release binary.

Setup (one-off), checked against the release's SHA256SUMS; Torvon ships no macOS build, so its static
Linux binary runs in an image that holds nothing else:
    gh release download v0.1.2 -R TorvonHQ/torvon -D vendor/torvon -p 'torvon-x86_64-unknown-linux-musl.tar.gz' -p SHA256SUMS
    tar -xzf vendor/torvon/torvon-x86_64-unknown-linux-musl.tar.gz -C vendor/torvon
    docker build --platform linux/amd64 -f harness/docker/torvon.Dockerfile -t groundtruth/torvon:0.1.2 vendor/torvon
Of our languages it reads only Java. Where the algorithm field holds a class name (ECKeyPairGenerator),
the family comes from Torvon's own family field (elliptic-curve).
"""
import json
import subprocess
import tempfile
from pathlib import Path

from scoring.score import normalize_family

IMAGE = "groundtruth/torvon:0.1.2"
NAME = "torvon"
LANGS = ("java",)
LAST_CBOM = None
_DOCKER = ["docker", "run", "--rm", "--network", "none", "--platform", "linux/amd64"]
VERSION = "?"
if not subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode:
    VERSION = subprocess.run([*_DOCKER, IMAGE, "--version"], capture_output=True, text=True).stdout.split()[1]


def _family(f):
    """The algorithm, or Torvon's broader family ("elliptic-curve") when it names a class such as ECKeyPairGenerator."""
    return f["algorithm"] if normalize_family(f["algorithm"]) else f.get("family") or f["algorithm"]


def scan(corpus_root, lang):
    global LAST_CBOM
    with tempfile.TemporaryDirectory() as out:
        r = subprocess.run([*_DOCKER, "-v", f"{Path(corpus_root).resolve()}:/src:ro", "-v", f"{out}:/out", IMAGE,
                            "scan", "repo", "/src", "--format", "json,cbom", "--out", "/out", "--quiet"],
                           capture_output=True, text=True)
        rep = Path(out) / "torvon.findings.json"
        if not rep.exists():
            raise RuntimeError(f"torvon failed ({r.returncode}): {r.stderr[-500:]}")
        findings = json.loads(rep.read_text())["findings"]
        LAST_CBOM = json.loads((Path(out) / "torvon.cbom.json").read_text())
    return [{"file": f["file"], "line": f["line"], "family": _family(f), "raw_rule": f["rule"]}
            for f in findings if f.get("line")]
