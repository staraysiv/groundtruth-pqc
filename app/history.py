"""Each scanner's score over time, from the git history of results/, and what changed at each step.

A point is one commit that changed a scanner's result file. Next to its score it says why the score moved: the
scanner's version changed, the answer key changed (corpus_sha256), or neither (a scorer change or a re-run), and
which assets it stopped or started finding. Needs git; without it (a zip download) the history is just empty.
"""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_PATH = re.compile(r"^results/(?:(python|java|go|c)/)?([\w.-]+)\.json$")  # v0.1-v0.2 kept Python results in results/
_SKIP = {"manifest", "leaderboard", "cryptoapi-bench"}


def _git(*args, root=ROOT, stdin=None):
    return subprocess.run(["git", "-C", str(root), *args], input=stdin, capture_output=True, check=True).stdout


def _blobs(specs, root):
    """{'<sha>:<path>': bytes} for many blobs, read through one git process."""
    out = _git("cat-file", "--batch", root=root, stdin="".join(s + "\n" for s in specs).encode())
    blobs, i = {}, 0
    for spec in specs:
        end = out.index(b"\n", i)
        head = out[i:end].split()
        if head[-1] == b"missing":
            i = end + 1
            continue
        size = int(head[2])
        blobs[spec] = out[end + 1:end + 1 + size]
        i = end + 1 + size + 1
    return blobs


def _asset(miss):
    # ponytail: an asset is FAMILY@file without its line, so a case edit that moves a line isn't "lost and found";
    # two same-family assets in one file then count as one. Key on the anchor if that ever matters.
    return miss.rsplit(":", 1)[0]


def _point(sha, date, subject, doc):
    s = doc.get("score") or {}
    cases = s.get("cases") or []
    o = s.get("overall") or {}
    return {"commit": sha[:7], "date": date, "subject": subject, "version": doc.get("version") or "",
            "answer_key": (doc.get("corpus_sha256") or "")[:12],
            "overall": {k: o.get(k) for k in ("tp", "fp", "fn", "precision", "recall", "f1")},
            "_cases": {c.get("case") for c in cases},
            "_missed": {_asset(m) for c in cases for m in c.get("misses") or []},
            "_fps": {_asset(m) for c in cases for m in c.get("false_positives") or []}}


def _explain(prev, p):
    """Why p differs from prev, and what it lost and gained in the cases both scored."""
    both = prev["_cases"] & p["_cases"]
    in_both = lambda a: a.split("@", 1)[-1].split("/")[1] in both if a.count("/") >= 2 else True
    causes = []
    if p["version"] != prev["version"]:
        causes.append("scanner")
    if p["answer_key"] != prev["answer_key"] or p["_cases"] != prev["_cases"]:  # early files have no corpus_sha256
        causes.append("answer key")
    f1, was = p["overall"]["f1"], prev["overall"]["f1"]
    p.update(causes=causes or ["scorer or re-run"], change=None if f1 is None or was is None else f1 - was,
             previous_version=prev["version"], added_cases=len(p["_cases"] - prev["_cases"]),
             removed_cases=len(prev["_cases"] - p["_cases"]),
             lost=sorted(a for a in p["_missed"] - prev["_missed"] if in_both(a)),
             gained=sorted(a for a in prev["_missed"] - p["_missed"] if in_both(a)),
             new_false_alarms=sorted(a for a in p["_fps"] - prev["_fps"] if in_both(a)),
             fixed_false_alarms=sorted(a for a in prev["_fps"] - p["_fps"] if in_both(a)))


def history(root=ROOT):
    """{lang: {scanner: [point, oldest first]}}, or {} when git or the history isn't there."""
    try:
        log = _git("log", "--reverse", "--format=\x1e%H\x1f%cs\x1f%s", "--name-only", "--", "results", root=root).decode()
    except (OSError, subprocess.CalledProcessError):
        return {}
    todo = []
    for entry in filter(None, log.split("\x1e")):
        head, *files = entry.strip("\n").split("\n")
        sha, date, subject = head.split("\x1f", 2)
        for f in files:
            m = _PATH.match(f.strip())
            if m and m.group(2) not in _SKIP:
                todo.append((sha, date, subject, m.group(1) or "python", f.strip()))
    blobs = _blobs([f"{sha}:{path}" for sha, _, _, _, path in todo], root) if todo else {}
    out = {}
    for sha, date, subject, lang, path in todo:
        raw = blobs.get(f"{sha}:{path}")  # missing: the commit deleted the file
        try:
            doc = json.loads(raw) if raw else None
        except ValueError:
            doc = None
        if not isinstance(doc, dict) or not doc.get("scanner"):
            continue
        series = out.setdefault(lang, {}).setdefault(doc["scanner"], [])
        p = _point(sha, date, subject, doc)
        if series:
            _explain(series[-1], p)
        else:
            p.update(causes=["first run"], change=None, previous_version="", added_cases=0, removed_cases=0,
                     lost=[], gained=[], new_false_alarms=[], fixed_false_alarms=[])
        series.append(p)
    for series in (s for by in out.values() for s in by.values()):
        for p in series:
            for k in ("_cases", "_missed", "_fps"):
                del p[k]
    return out


if __name__ == "__main__":  # a quick look: python3 -m app.history
    for lang, by in history().items():
        for sc, pts in by.items():
            print(lang, sc, " -> ".join(f"{p['overall']['f1'] or 0:.0%}" for p in pts))
