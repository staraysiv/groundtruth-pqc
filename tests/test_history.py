"""Checks for the score history (app/history.py), on a throwaway git repository. Run: python3 tests/test_history.py"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.history import gate_history, history  # noqa: E402
from scoring import gate  # noqa: E402


def result(version, key, cases):
    """cases: {case: (misses, false positives)}"""
    tp = 10 - sum(len(m) for m, _ in cases.values())
    fp = sum(len(f) for _, f in cases.values())
    fn = 10 - tp
    p, r = tp / (tp + fp), tp / (tp + fn)
    return {"scanner": "acme", "version": version, "corpus_sha256": key, "findings": [],
            "score": {"overall": {"tp": tp, "fp": fp, "fn": fn, "precision": p, "recall": r, "f1": 2 * p * r / (p + r)},
                      "cases": [{"case": c, "misses": m, "false_positives": f} for c, (m, f) in cases.items()]}}


def main():
    with tempfile.TemporaryDirectory() as t:
        repo = Path(t)
        git = lambda *a: subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a],
                                        check=True, capture_output=True)
        git("init", "-q")
        f = repo / "results" / "python" / "acme.json"
        f.parent.mkdir(parents=True)
        steps = [
            ("first", result("1.0", "k1", {"d01_x": ([], []), "d02_y": (["MD5@python/d02_y/main.py:4"], [])})),
            ("scanner update", result("2.0", "k1", {"d01_x": (["RSA@python/d01_x/main.py:3"], []),
                                                    "d02_y": ([], ["AES@python/d02_y/main.py:9"])})),
            ("more cases", result("2.0", "k2", {"d01_x": (["RSA@python/d01_x/main.py:5"], []),  # the line moved: not "lost"
                                                "d02_y": ([], ["AES@python/d02_y/main.py:9"]),
                                                "d03_z": (["SHA1@python/d03_z/main.py:2"], [])})),
        ]
        for msg, doc in steps:
            f.write_text(json.dumps(doc))
            (repo / "results" / "python" / "manifest.json").write_text(json.dumps({"n": msg}))  # not a scanner: skipped
            git("add", "-A")
            git("commit", "-q", "-m", msg)
        (repo / "results" / "python" / "broken.json").write_text("{not json")
        git("add", "-A")
        git("commit", "-q", "-m", "a broken file")
        h = history(repo)
        assert list(h) == ["python"] and list(h["python"]) == ["acme"], h
        a, b, c = h["python"]["acme"]
        assert a["causes"] == ["first run"] and a["change"] is None
        assert b["causes"] == ["scanner"] and b["previous_version"] == "1.0" and b["change"] < 0
        assert b["lost"] == ["RSA@python/d01_x/main.py"] and b["gained"] == ["MD5@python/d02_y/main.py"]
        assert b["new_false_alarms"] == ["AES@python/d02_y/main.py"]
        assert c["causes"] == ["answer key"] and c["added_cases"] == 1 and c["lost"] == [] and c["new_false_alarms"] == []
        assert c["subject"] == "more cases" and len(c["commit"]) == 7
        assert not any(k.startswith("_") for k in c)
        assert history(repo / "nope") == {}  # not a git repository: empty, not an error

        # your own scanner's gate runs: a version bump, a code change, a re-run of the same commit
        runs = repo / "gate-history.jsonl"
        sample = ROOT / "app" / "sample-cbom.json"
        semgrep = ROOT / "results" / "python" / "semgrep.json"
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GITHUB_", "CI_"))}
        for f, sha, version in ((sample, "a" * 40, "1.0"), (sample, "b" * 40, "2.0"), (semgrep, "c" * 40, "2.0"), (semgrep, "c" * 40, "2.0")):
            os.environ.clear()
            os.environ.update(env, GITHUB_SHA=sha, GITHUB_REF_NAME="main", GITHUB_RUN_ID="7", GITHUB_REPOSITORY="o/r")
            assert gate.main([str(f), "--history", str(runs), "--name", "acme", "--scanner-version", version, "--quiet"]) == 0
        os.environ.clear()
        os.environ.update(env)
        with runs.open("a") as fh:
            fh.write("not json\n" + json.dumps({"tool": "something else"}) + "\n\n")
        e = json.loads(runs.read_text().splitlines()[0])
        assert e["commit"] == "a" * 40 and e["ref"] == "main" and e["run_url"] == "https://github.com/o/r/actions/runs/7"
        assert set(e["languages"]["python"]) == {"answer_key", "overall", "categories", "found", "missed", "false_alarms"}
        h, bad = gate_history([runs, repo / "missing.jsonl"])
        assert bad == 3 and list(h) == ["python"] and list(h["python"]) == ["gate:acme"], (bad, h.keys())
        a, b, c, d = h["python"]["gate:acme"]
        assert [x["causes"] for x in (a, b, c, d)] == [["first run"], ["scanner"], ["your change"], ["re-run"]]
        assert b["change"] == 0 and c["change"] < 0 and c["lost"] and c["commit"] == "c" * 7 and d["change"] == 0
        assert len({x["key"] for x in (a, b, c, d)}) == 4 and c["run_url"].startswith("https://")
        assert not any(k.startswith("_") for k in c)
    print("ok history")


if __name__ == "__main__":
    main()
