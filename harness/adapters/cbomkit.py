"""Adapter for CBOMkit (PQCA, Apache-2.0) via its cbomkit-action image, run with --network none.

Setup (one-off):
    docker pull ghcr.io/cbomkit/cbomkit-action:v2.4.0

CBOMkit only scans Python inside a recognised project, so the adapter scans a temporary copy
of the corpus with a minimal pyproject.toml added. The corpus itself is never changed, and every
other scanner sees exactly the same files.
"""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


IMAGE = "ghcr.io/cbomkit/cbomkit-action:v2.4.0"
NAME = "cbomkit"
LAST_CBOM = None  # the CBOM from the most recent scan, for the CycloneDX validity check


def _version():
    r = subprocess.run(["docker", "image", "inspect", IMAGE, "--format", "{{index .RepoDigests 0}}"],
                       capture_output=True, text=True)
    return "not installed" if r.returncode else f"action v2.4.0 · {r.stdout.strip().rsplit('@', 1)[-1][:19]}"


VERSION = _version()


def scan(corpus_root):
    global LAST_CBOM
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "workspace"
        shutil.copytree(corpus_root, work)
        (work / "pyproject.toml").write_text('[project]\nname = "corpus"\nversion = "0.1.0"\n')
        subprocess.run(["chmod", "-R", "a+rwX", tmp], check=True)
        subprocess.run(["docker", "run", "--rm", "--network", "none", "-v", f"{work}:/workspace",
                        "-e", "GITHUB_WORKSPACE=/workspace", "-e", "GITHUB_OUTPUT=/workspace/.gh_output",
                        "-e", "CBOMKIT_OUTPUT_DIR=/workspace/.cbom", "-e", "CBOMKIT_LANGUAGES=python",
                        "-e", "CBOMKIT_EXCLUDE=", "-e", "CBOMKIT_GENERATE_MODULE_CBOMS=false", IMAGE],
                       capture_output=True, text=True, check=True)
        bom = LAST_CBOM = json.loads((work / ".cbom" / "cbom.json").read_text())
    findings = []
    for c in bom.get("components", []):
        props = c.get("cryptoProperties", {})
        if props.get("assetType") != "algorithm":
            continue  # keys and other related material are not algorithm findings
        for o in (c.get("evidence") or {}).get("occurrences", []):
            path = o["location"].removeprefix("workspace/")
            findings.append({"file": path, "line": o["line"], "family": c.get("name"),
                             "raw_rule": props.get("algorithmProperties", {}).get("primitive")})
    return findings
