"""Checks for the CI gate (python3 -m scoring.gate) and the action's wrapper. Run: python3 tests/test_gate.py"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scoring import gate  # noqa: E402

SAMPLE = ROOT / "app" / "sample-cbom.json"  # PQBlocks on the Python cases: tp 26, fp 3, fn 37


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = gate.main([str(a) for a in args])
    return code, out.getvalue()


def main():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        # thresholds and exit codes: 0 pass, 1 fail, 2 unusable
        assert run(SAMPLE, "--min-f1", "50%", "--max-false-alarms", "3", "--min-recall-for", "direct=0.3")[0] == 0
        code, out = run(SAMPLE, "--min-recall", "50")
        assert code == 1 and "FAIL  python: recall at least 50%" in out, out
        assert run(SAMPLE, "--max-false-alarms", "2")[0] == 1
        assert run(t / "missing.json")[0] == 2
        assert run(SAMPLE, "--min-f1", "140%")[0] == 2
        assert run(SAMPLE, "--min-recall-for", "bogus=10%")[0] == 2
        (t / "junk.json").write_text("[1, 2]")
        assert run(t / "junk.json")[0] == 2
        assert run(SAMPLE, "--baseline", t / "junk.json")[0] == 2

        # baseline: the same scan passes; a worse one names what it lost and what it falsely added
        base = t / "base.json"
        assert run(SAMPLE, "--write-baseline", base)[0] == 0
        assert run(SAMPLE, "--baseline", base)[0] == 0
        bom = json.loads(SAMPLE.read_text())
        bom["components"] = bom["components"][3:]
        extra = json.loads(json.dumps(bom["components"][0]))
        extra["name"], extra["bom-ref"] = "AES", extra["bom-ref"] + "-x"
        extra["evidence"]["occurrences"] = [{"location": "./n01_comment/main.py", "line": 1}]
        bom["components"].append(extra)
        worse = t / "worse.json"
        worse.write_text(json.dumps(bom))
        junit, report = t / "out" / "gate.xml", t / "out" / "gate.json"
        code, out = run(worse, "--baseline", base, "--max-drop", "50%", "--junit", junit, "--json", report, "--summary", t / "s.md")
        assert code == 1, out
        r = json.loads(report.read_text())
        py = r["languages"]["python"]
        assert py["new_misses"] == ["MD5@python/a02_hashlib_alias/main.py:5", "SHA1@python/a03_renamed_import/main.py:5",
                                    "SHA1@python/a07_function_alias/main.py:3"], py["new_misses"]
        assert py["new_false_alarms"] == ["AES@python/n01_comment/main.py:1"], py["new_false_alarms"]
        assert [c["name"] for c in r["checks"] if c["status"] == "fail"] == ["no asset lost since the baseline", "no new false alarm since the baseline"]
        x = ET.parse(junit).getroot()
        assert x.get("tests") == str(len(r["checks"])) and x.get("failures") == "2" and len(x.findall(".//failure")) == 2
        assert "❌ failed" in (t / "s.md").read_text() and "Assets no longer found (3)" in (t / "s.md").read_text()
        assert run(worse, "--baseline", base, "--max-drop", "50%", "--allow-new-misses", "--allow-new-false-alarms")[0] == 0

        # a changed answer key warns, but only assets in both keys are compared
        b = json.loads(base.read_text())
        b["languages"]["python"]["answer_key"] = "0" * 64
        b["languages"]["python"]["found"].append("RSA@python/zz_gone/main.py:1")
        base.write_text(json.dumps(b))
        code, out = run(SAMPLE, "--baseline", base)
        assert code == 0 and "WARN  python: same answer key as the baseline" in out, out

        # the gate scores exactly as the leaderboard does, in every language
        for lang in gate.LANGS:
            for f in sorted((ROOT / "results" / lang).glob("*.json")):
                if f.name == "manifest.json":
                    continue
                want = json.loads(f.read_text())["score"]["overall"]
                got = gate.evaluate([f])[0][lang]["overall"]
                assert (got["tp"], got["fp"], got["fn"]) == (want["tp"], want["fp"], want["fn"]), f

        # the action's wrapper passes inputs as arguments, never as code
        env = {**os.environ, "GITHUB_OUTPUT": str(t / "gh-out"), "IN_SCAN": f"{SAMPLE}\n", "IN_MIN_F1": f"50%; touch {t / 'pwned'}",
               "IN_JUNIT": str(t / "a.xml"), "IN_REPORT": str(t / "a.json")}
        p = subprocess.run(["bash", str(ROOT / "ci" / "run-gate.sh")], env=env, capture_output=True, text=True)
        assert p.returncode == 2 and not (t / "pwned").exists(), p.stderr
        env.update(IN_MIN_F1="50%", IN_MIN_RECALL_FOR="direct=30%\n alias = 20% \n")
        p = subprocess.run(["bash", str(ROOT / "ci" / "run-gate.sh")], env=env, capture_output=True, text=True)
        assert p.returncode == 0 and "alias recall at least 20%" in p.stdout, p.stdout + p.stderr
        assert "result=pass" in (t / "gh-out").read_text()
    print("ok gate")


if __name__ == "__main__":
    main()
