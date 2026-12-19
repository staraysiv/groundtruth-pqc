"""Adapter for PQBlocks cbom-scanner (pqblocks-scan 0.1.0), unpacked from its release wheel into vendor/pqblocks/whl.

Setup (one-off): the wheel from release v0.1.0 of PQBlocks/cbom-scanner. Its hash does not match the release's
SHA256SUMS.txt (uploaded before the release workflow rebuilt the files) but matches GitHub's asset digest and
the hash signed in pqblocks_scan-0.1.0-py3-none-any.whl.sigstore.json by release.yml at tag v0.1.0, which cosign confirms (Verified OK):
    cosign verify-blob <whl> --bundle <whl>.sigstore.json --certificate-oidc-issuer https://token.actions.githubusercontent.com \
      --certificate-identity https://github.com/PQBlocks/cbom-scanner/.github/workflows/release.yml@refs/tags/v0.1.0
To fetch it:
    gh release download v0.1.0 -R PQBlocks/cbom-scanner -p 'pqblocks_scan-0.1.0-py3-none-any.whl' -D vendor/pqblocks
    unzip -q vendor/pqblocks/pqblocks_scan-0.1.0-py3-none-any.whl -d vendor/pqblocks/whl
Standard library only, so it runs from the unpacked files with no install. Python is read by syntax tree,
everything else by regex; findings come from the CBOM's evidence.occurrences.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "vendor" / "pqblocks" / "whl"

NAME = "pqblocks-scan"
LANGS = ("python", "java", "go", "c")
LAST_CBOM = None
VERSION = "0.1.0" if SRC.exists() else "not installed"
_CLI = "import sys; sys.path.insert(0, sys.argv.pop(1)); from pqblocks_scan.cli import main; sys.exit(main())"


def scan(corpus_root, lang):
    global LAST_CBOM
    with tempfile.TemporaryDirectory() as out:
        cbom = Path(out) / "cbom.json"
        r = subprocess.run([sys.executable, "-I", "-c", _CLI, str(SRC), ".", "--cbom", str(cbom)],
                           cwd=corpus_root, capture_output=True, text=True)
        if not cbom.exists():
            raise RuntimeError(f"pqblocks-scan failed ({r.returncode}): {r.stdout[-500:]}{r.stderr[-500:]}")
        LAST_CBOM = json.loads(cbom.read_text())
    return [{"file": os.path.normpath(o["location"]), "line": o["line"], "family": c["name"], "raw_rule": c["name"]}
            for c in LAST_CBOM["components"] for o in c["evidence"]["occurrences"]]
