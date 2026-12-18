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

SAMPLE = ROOT / "app" / "sample-cbom.json"  # PQBlocks on the Python cases: tp 30, fp 7, fn 38


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = gate.main([str(a) for a in args])
    return code, out.getvalue()


def main():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        # thresholds and exit codes: 0 pass, 1 fail, 2 unusable
        assert run(SAMPLE, "--min-f1", "50%", "--max-false-alarms", "7", "--min-recall-for", "direct=0.3")[0] == 0
        code, out = run(SAMPLE, "--min-recall", "50")
        assert code == 1 and "FAIL  python: recall at least 50%" in out, out
        assert run(SAMPLE, "--max-false-alarms", "6")[0] == 1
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

        # an overlay adds an organisation's own cases, scored with the public ones
        overlay = ROOT / "examples" / "overlay"
        def sarif(*hits):
            return json.dumps({"version": "2.1.0", "runs": [{"results": [
                {"ruleId": fam, "locations": [{"physicalLocation": {"artifactLocation": {"uri": uri}, "region": {"startLine": ln}}}]}
                for uri, ln, fam in hits]}]})
        own = t / "own.sarif"
        own.write_text(sarif(("/ci/acme/corpus/python/w90_internal_signing/main.py", 3, "RSA"),     # the "also" line
                             ("/ci/acme/corpus/python/n90_signing_docs/main.py", 4, "RSA")))         # a false alarm
        plain = gate.evaluate([SAMPLE])[0]["python"]
        mixed, notes, _ = gate.evaluate([SAMPLE, own], overlay=overlay)
        o, p0 = mixed["python"]["overall"], plain["overall"]
        assert (o["tp"], o["fp"], o["fn"]) == (p0["tp"] + 1, p0["fp"] + 1, p0["fn"] + 1), o  # SHA2 in signing.py missed
        assert mixed["python"]["overlay_cases"] == 2 and "overlay" in notes[0], notes
        assert mixed["python"]["answer_key"] != plain["answer_key"]
        assert "SHA2@python/w90_internal_signing/signing.py:11" in mixed["python"]["missed"]
        code, out = run(SAMPLE, own)  # without the overlay, its cases are outside the corpus
        assert code == 2 and "--overlay" in out, out
        assert run(SAMPLE, own, "--overlay", overlay, "--min-recall-for", "wrapper=0.1")[0] == 0

        # a broken overlay is a usage error that says what's wrong
        def broken(mutate, files=None):
            d = t / f"ov{len(list(t.glob('ov*')))}"
            subprocess.run(["cp", "-R", str(overlay), str(d)], check=True)
            spec = json.loads((d / "labels" / "python.json").read_text())
            mutate(spec, d)
            (d / "labels" / "python.json").write_text(json.dumps(spec))
            return run(SAMPLE, "--overlay", d)
        for mutate, says in (
                (lambda s, d: s["cases"][0]["assets"][0].update(anchor="no such text"), "matches 0 lines"),
                (lambda s, d: (s["cases"][1].update(id="n01_comment"), (d / "corpus/python/n90_signing_docs").rename(d / "corpus/python/n01_comment")), "already in the public"),
                (lambda s, d: (s["cases"][0].update(id="d90_internal_signing"), (d / "corpus/python/w90_internal_signing").rename(d / "corpus/python/d90_internal_signing")), "letter of its category"),
                (lambda s, d: s["cases"][0]["assets"][1].update(family="SHA-256"), "canonical"),
                (lambda s, d: s["cases"].pop(), "disagree"),
                (lambda s, d: (d / "labels" / "rust.json").write_text("{}"), "doesn't cover")):
            code, out = broken(mutate)
            assert code == 2 and says in out, (says, out)
        assert run(SAMPLE, "--overlay", t)[0] == 2  # no labels/ folder

        # the action's wrapper passes inputs as arguments, never as code
        env = {**os.environ, "GITHUB_OUTPUT": str(t / "gh-out"), "IN_SCAN": f"{SAMPLE}\n", "IN_MIN_F1": f"50%; touch {t / 'pwned'}",
               "IN_JUNIT": str(t / "a.xml"), "IN_REPORT": str(t / "a.json")}
        p = subprocess.run(["bash", str(ROOT / "ci" / "run-gate.sh")], env=env, capture_output=True, text=True)
        assert p.returncode == 2 and not (t / "pwned").exists(), p.stderr
        env.update(IN_MIN_F1="50%", IN_MIN_RECALL_FOR="direct=30%\n alias = 20% \n")
        p = subprocess.run(["bash", str(ROOT / "ci" / "run-gate.sh")], env=env, capture_output=True, text=True)
        assert p.returncode == 0 and "alias recall at least 20%" in p.stdout, p.stdout + p.stderr
        assert "result=pass" in (t / "gh-out").read_text()
        env.update(IN_SCAN=f"{SAMPLE} {own}", IN_OVERLAY=str(overlay))
        p = subprocess.run(["bash", str(ROOT / "ci" / "run-gate.sh")], env=env, capture_output=True, text=True)
        assert p.returncode == 0 and "2 python cases" in p.stdout, p.stdout + p.stderr
    print("ok gate")


if __name__ == "__main__":
    main()
