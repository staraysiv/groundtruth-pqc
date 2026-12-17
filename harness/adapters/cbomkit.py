"""Adapter for CBOMkit (PQCA, Apache-2.0) via its cbomkit-action image, run with --network none.

Setup (one-off):
    docker pull ghcr.io/cbomkit/cbomkit-action:v2.4.0
    # Java cases use Bouncy Castle: fetch the jar the corpus is compiled against
    mkdir -p vendor/bouncycastle && curl -fLo vendor/bouncycastle/bcprov-jdk18on-1.87.jar \
        https://repo1.maven.org/maven2/org/bouncycastle/bcprov-jdk18on/1.87/bcprov-jdk18on-1.87.jar

CBOMkit only scans code inside a recognised project, so the adapter scans a temporary copy of the
corpus dressed as one: a minimal pyproject.toml for Python; for Java a minimal pom.xml, the
sources under src/main/java and classes compiled with the JDK inside the CBOMkit image (CBOMkit
asks for a build first). The corpus itself is never changed, and every other scanner sees exactly
the same files.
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


POM = """<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>groundtruth</groupId>
  <artifactId>corpus</artifactId>
  <version>0.1.0</version>
</project>
"""
SRC_PREFIX = {"python": "", "java": "src/main/java/"}
JAVA_DEPS = Path(__file__).resolve().parents[2] / "vendor" / "bouncycastle"  # mounted read-only as /deps


def _docker(work, *args, entrypoint=None):
    cmd = ["docker", "run", "--rm", "--network", "none", "-v", f"{work}:/workspace", "-v", f"{JAVA_DEPS}:/deps:ro"]
    cmd += ["--entrypoint", entrypoint] if entrypoint else []
    r = subprocess.run(cmd + list(args), capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"cbomkit container failed ({r.returncode}): {(r.stderr or r.stdout)[-1500:]}")


def scan(corpus_root, lang):
    global LAST_CBOM
    if lang == "java" and not any(JAVA_DEPS.glob("*.jar")):
        raise RuntimeError(f"no Bouncy Castle jar in {JAVA_DEPS}: see the setup note at the top of this file")
    JAVA_DEPS.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "workspace"
        shutil.copytree(corpus_root, work / SRC_PREFIX[lang])
        if lang == "python":
            (work / "pyproject.toml").write_text('[project]\nname = "corpus"\nversion = "0.1.0"\n')
        else:
            (work / "pom.xml").write_text(POM)
        subprocess.run(["chmod", "-R", "a+rwX", tmp], check=True)
        if lang == "java":
            _docker(work, IMAGE, "-c", "cd /workspace/src/main/java && for d in */; do "
                    "javac -nowarn -cp '/deps/*' -d /workspace/target/classes $d*.java || exit 1; done", entrypoint="sh")
        _docker(work, "-e", "GITHUB_WORKSPACE=/workspace", "-e", "GITHUB_OUTPUT=/workspace/.gh_output",
                        "-e", "CBOMKIT_OUTPUT_DIR=/workspace/.cbom", "-e", f"CBOMKIT_LANGUAGES={lang}",
                        "-e", "CBOMKIT_EXCLUDE=", "-e", "CBOMKIT_GENERATE_MODULE_CBOMS=false", "-e", "CBOMKIT_JAVA_JAR_DIR=/deps", IMAGE)
        bom = LAST_CBOM = json.loads((work / ".cbom" / "cbom.json").read_text())
    findings = []
    for c in bom.get("components", []):
        props = c.get("cryptoProperties", {})
        if props.get("assetType") != "algorithm":
            continue  # keys and other related material are not algorithm findings
        for o in (c.get("evidence") or {}).get("occurrences", []):
            path = o["location"].removeprefix("workspace/").removeprefix(SRC_PREFIX[lang])
            findings.append({"file": path, "line": o["line"], "family": c.get("name"),
                             "raw_rule": props.get("algorithmProperties", {}).get("primitive")})
    return findings
