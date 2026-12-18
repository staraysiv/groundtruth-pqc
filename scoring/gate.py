"""CI quality gate: score a crypto scanner's output against the answer key and fail the build if it isn't good enough.

    # run your scanner on corpus/ (or corpus/<lang>/), then:
    python3 -m scoring.gate scan.cdx.json --min-recall 40% --max-false-alarms 5
    python3 -m scoring.gate scan.sarif --baseline gate-baseline.json --junit gate.xml
    python3 -m scoring.gate scan.cdx.json --write-baseline gate-baseline.json   # accept the current result
    python3 -m scoring.gate scan.cdx.json --history gate-history.jsonl          # keep every run, for python3 -m app --gate-history

Input: CycloneDX CBOM, SARIF or groundtruth's own result JSON; several files are merged (one per language, say).
Thresholds apply to every language found in the input. With --baseline, the build also fails when the scanner stops
finding an asset it found before, reports a new false alarm, or loses more than --max-drop of precision, recall or F1.

Exit status: 0 passed, 1 a check failed, 2 the input or the options are unusable.
Standard library only; with jsonschema installed it also checks CBOMs against the CycloneDX 1.6 schema.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

if __package__ in (None, ""):  # run as a file (python3 path/to/scoring/gate.py), e.g. from a CI action's checkout
    sys.path[0] = str(Path(__file__).resolve().parent.parent)
from scoring import ingest  # noqa: E402
from scoring.score import corpus_hash, load_cases, score, validate_cbom  # noqa: E402

LANGS = ["python", "java", "go", "c"]
CATEGORIES = ["direct", "alias", "wrapper", "runtime-config"]
BASELINE_VERSION = 1
PASS, FAIL, WARN = "pass", "fail", "warn"
LABEL = {"precision": "precision", "recall": "recall", "f1": "F1"}


class UsageError(Exception):
    pass


def fraction(text):
    """'40%', '40' or '0.4' -> 0.4."""
    t = str(text).strip().rstrip("%")
    try:
        v = float(t)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a number or percentage: {text!r}") from None
    v = v / 100 if str(text).strip().endswith("%") or v > 1 else v
    if not 0 <= v <= 1:
        raise argparse.ArgumentTypeError(f"must be between 0% and 100%: {text!r}")
    return v


def category_limit(text):
    cat, sep, val = str(text).partition("=")
    if not sep or cat not in CATEGORIES:
        raise argparse.ArgumentTypeError(f"use CATEGORY=PERCENT with a category from {', '.join(CATEGORIES)}: {text!r}")
    return cat, fraction(val)


def asset_ids(cases):
    """Every required asset, named the way the scorer names misses."""
    return {f"{a['family']}@{a['file']}:{a['lines'][0]}" for c in cases for a in c["assets"] if not a.get("optional")}


def evaluate(files, lang_hint="auto", overlay=None):
    """Score the files. -> {lang: result}, [notes about the inputs]."""
    merged, notes, cbom = {}, [], []
    if overlay is not None and not (Path(overlay) / "labels").is_dir():
        raise UsageError(f"{overlay}: not an overlay (it needs labels/<language>.json and corpus/<language>/)")
    if overlay is not None:
        extra = sorted(p.stem for p in (Path(overlay) / "labels").glob("*.json") if p.stem not in LANGS)
        if not any((Path(overlay) / "labels" / f"{lang}.json").is_file() for lang in LANGS):
            raise UsageError(f"{overlay}: no labels/<language>.json for any of {', '.join(LANGS)}")
        if extra:
            raise UsageError(f"{overlay}: labels for languages the benchmark doesn't cover: {extra} (use {', '.join(LANGS)})")
    try:
        cases = {lang: load_cases(lang, overlay) for lang in LANGS}
    except (ValueError, KeyError, TypeError, OSError) as e:
        raise UsageError(f"{overlay}: the overlay's answer key is unusable: {e}" if overlay else f"answer key: {e}") from None
    if overlay is not None:
        notes.append(f"overlay {overlay}: " + ", ".join(f"{sum(1 for c in cs if c.get('overlay'))} {lang} cases" for lang, cs in cases.items()
                                                       if any(c.get("overlay") for c in cs)))
    for f in files:
        try:
            data = Path(f).read_bytes()
        except OSError as e:
            raise UsageError(f"{f}: can't read it ({e.strerror})") from None
        try:
            doc, kind, raw = ingest.read(data)
            by_lang, unplaced = ingest.place(raw, lang_hint, cases)
        except ValueError as e:
            hint = "" if overlay or "point into a test case" not in str(e) else "; if they're your own cases, pass --overlay"
            raise UsageError(f"{f}: {e}{hint}") from None
        notes.append(f"{f}: {kind}, {len(raw)} findings" + (f", {unplaced} outside the corpus (not scored)" if unplaced else ""))
        for lang, fs in by_lang.items():
            merged.setdefault(lang, []).extend(fs)
        if kind == "CycloneDX CBOM":
            try:
                cbom.append((f, validate_cbom(doc)))
            except ImportError:
                cbom.append((f, None))
    out = {}
    for lang, fs in merged.items():
        s = score(fs, cases[lang])
        ids = asset_ids(cases[lang])
        missed = {m for c in s["cases"] for m in c["misses"]}
        out[lang] = {
            "answer_key": corpus_hash(lang, overlay),
            "overlay_cases": sum(1 for c in cases[lang] if c.get("overlay")),
            "overall": {k: s["overall"][k] for k in ("tp", "fp", "fn", "precision", "recall", "f1")},
            "categories": {k: v["recall"] for k, v in s["categories"].items() if k != "negative"},
            "negative_false_alarms": s["categories"].get("negative", {}).get("fp", 0),
            "found": sorted(ids - missed),
            "missed": sorted(missed),
            "false_alarms": sorted(fp for c in s["cases"] for fp in c["false_positives"]),
            "unclassified": s["unclassified_findings"],
        }
    return out, notes, cbom


def check(results, args, baseline=None, cbom=()):
    """The gate's checks, each {lang, name, status, value, limit, detail}."""
    checks = []

    def add(lang, name, ok, value, limit, detail="", warn=False):
        checks.append({"lang": lang, "name": name, "status": PASS if ok else WARN if warn else FAIL,
                       "value": value, "limit": limit, "detail": detail})

    for lang in sorted(results, key=LANGS.index):
        r, o = results[lang], results[lang]["overall"]
        for key, limit in (("precision", args.min_precision), ("recall", args.min_recall), ("f1", args.min_f1)):
            if limit is not None:
                add(lang, f"{LABEL[key]} at least {limit:.0%}", (o[key] or 0) >= limit - 1e-9, o[key], limit)
        for cat, limit in args.min_recall_for:
            v = r["categories"].get(cat)
            add(lang, f"{cat} recall at least {limit:.0%}", (v or 0) >= limit - 1e-9, v, limit)
        if args.max_false_alarms is not None:
            add(lang, f"at most {args.max_false_alarms} false alarms", o["fp"] <= args.max_false_alarms, o["fp"], args.max_false_alarms)

        b = (baseline or {}).get("languages", {}).get(lang)
        if baseline is None:
            continue
        if b is None:
            add(lang, "in the baseline", False, None, None, "this language isn't in the baseline: write a new one with --write-baseline", warn=True)
            continue
        same_key = b.get("answer_key") == r["answer_key"]
        if not same_key:
            add(lang, "same answer key as the baseline", False, None, None,
                "the corpus or labels changed since the baseline; only assets in both are compared", warn=True)
        known = set(r["found"]) | set(r["missed"])
        lost = sorted(set(b.get("found", [])) & known - set(r["found"]))
        gained = sorted(set(r["found"]) - set(b.get("found", [])))
        new_fp = sorted(set(r["false_alarms"]) - set(b.get("false_alarms", [])))
        r.update(new_misses=lost, newly_found=gained, new_false_alarms=new_fp)
        if not args.allow_new_misses:
            add(lang, "no asset lost since the baseline", not lost, len(lost), 0, ", ".join(lost[:20]))
        if not args.allow_new_false_alarms:
            add(lang, "no new false alarm since the baseline", not new_fp, len(new_fp), 0, ", ".join(new_fp[:20]))
        for key in ("precision", "recall", "f1"):
            was, now = b.get("overall", {}).get(key), r["overall"][key]
            if was is not None:
                floor = max(0.0, was - args.max_drop)
                add(lang, f"{LABEL[key]} within {args.max_drop:.0%} of the baseline", (now or 0) >= floor - 1e-9, now, floor,
                    f"baseline {was:.1%}")
    if args.require_valid_cbom:
        for f, v in cbom:
            if v is None:
                add("all", f"{Path(f).name} is a valid CycloneDX 1.6 CBOM", False, None, None, "pip install jsonschema to check CBOMs", warn=True)
            else:
                add("all", f"{Path(f).name} is a valid CycloneDX 1.6 CBOM", v["valid"], v["errors"], 0, v["first_error"] or "")
    return checks


def baseline_of(results):
    return {"tool": "groundtruth-pqc gate", "version": BASELINE_VERSION,
            "created": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "languages": {lang: {k: r[k] for k in ("answer_key", "overall", "categories", "found", "false_alarms")}
                          for lang, r in results.items()}}


HISTORY_VERSION = 1


def _commit():
    """The commit being built: the CI's own variable, or git's HEAD when run by hand."""
    for k in ("GITHUB_SHA", "CI_COMMIT_SHA", "BUILD_SOURCEVERSION", "GIT_COMMIT", "BUILDKITE_COMMIT", "CIRCLE_SHA1"):
        if os.environ.get(k):
            return os.environ[k]
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _run_url():
    e = os.environ
    if e.get("GITHUB_RUN_ID") and e.get("GITHUB_REPOSITORY"):
        return f"{e.get('GITHUB_SERVER_URL', 'https://github.com')}/{e['GITHUB_REPOSITORY']}/actions/runs/{e['GITHUB_RUN_ID']}"
    return e.get("CI_JOB_URL") or e.get("BUILD_URL") or e.get("BUILDKITE_BUILD_URL") or ""


def history_entry(results, result, args):
    """One line of the run history: who ran, on what commit, and the full outcome per language."""
    e = os.environ
    return {"tool": "groundtruth-pqc gate", "version": HISTORY_VERSION,
            "time": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "scanner": args.name, "scanner_version": args.scanner_version or "", "commit": _commit(),
            "ref": e.get("GITHUB_REF_NAME") or e.get("CI_COMMIT_REF_NAME") or e.get("BUILD_SOURCEBRANCHNAME") or e.get("GIT_BRANCH") or "",
            "run_url": _run_url(), "result": result,
            "languages": {lang: {k: r[k] for k in ("answer_key", "overall", "categories", "found", "missed", "false_alarms")}
                          for lang, r in results.items()}}


def append_history(path, entry):
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, separators=(",", ":")) + "\n")
    except OSError as e:
        raise UsageError(f"{path}: can't add to the history ({e.strerror})") from None


def load_baseline(path):
    try:
        b = json.loads(Path(path).read_text())
    except OSError as e:
        raise UsageError(f"{path}: can't read the baseline ({e.strerror}); create one with --write-baseline") from None
    except ValueError as e:
        raise UsageError(f"{path}: the baseline isn't valid JSON ({e})") from None
    if not isinstance(b, dict) or b.get("version") != BASELINE_VERSION or not isinstance(b.get("languages"), dict):
        raise UsageError(f"{path}: not a groundtruth-pqc gate baseline (version {BASELINE_VERSION}); write one with --write-baseline")
    return b


# ---- reports -----------------------------------------------------------------------------------

def _pct(v):
    return "—" if v is None else f"{v:.1%}" if isinstance(v, float) else str(v)


def _limit(c):
    v = c["limit"]
    return "" if v is None else _pct(v) if isinstance(v, float) else str(v)


def summary_md(results, checks, notes):
    failed = [c for c in checks if c["status"] == FAIL]
    lines = [f"## groundtruth-pqc gate: {'❌ failed' if failed else '✅ passed'}", ""]
    lines += [f"- {n}" for n in notes] + [""]
    for lang in sorted(results, key=LANGS.index):
        r, o = results[lang], results[lang]["overall"]
        lines += [f"### {lang}", "",
                  f"Precision **{_pct(o['precision'])}**, recall **{_pct(o['recall'])}** ({o['tp']} of {o['tp'] + o['fn']} assets), "
                  f"F1 **{_pct(o['f1'])}**, {o['fp']} false alarms.", ""]
        mine = [c for c in checks if c["lang"] == lang]
        if mine:
            lines += ["| Check | Value | Limit | Result |", "|---|---:|---:|---|"]
            lines += [f"| {c['name']} | {_pct(c['value'])} | {_limit(c)} | {'✅ pass' if c['status'] == PASS else '⚠️ warning' if c['status'] == WARN else '❌ fail'} |"
                      for c in mine]
            lines.append("")
        for key, title in (("new_misses", "Assets no longer found"), ("new_false_alarms", "New false alarms"), ("newly_found", "Newly found")):
            items = r.get(key) or []
            if items:
                lines += [f"<details><summary>{title} ({len(items)})</summary>", ""] + [f"- `{x}`" for x in items[:50]]
                lines += ([f"- …and {len(items) - 50} more"] if len(items) > 50 else []) + ["", "</details>", ""]
    rest = [c for c in checks if c["lang"] == "all"]
    if rest:
        lines += ["### CBOM", ""] + [f"- {'✅' if c['status'] == PASS else '⚠️' if c['status'] == WARN else '❌'} {c['name']} {c['detail']}" for c in rest] + [""]
    return "\n".join(lines)


def junit_xml(results, checks):
    """One test case per check, so a CI's test tab lists them; a failure is exactly a failed check."""
    root = ET.Element("testsuites", name="groundtruth-pqc gate")
    groups = sorted({c["lang"] for c in checks} | set(results), key=lambda x: LANGS.index(x) if x in LANGS else 99)
    for lang in groups:
        mine = [c for c in checks if c["lang"] == lang]
        suite = ET.SubElement(root, "testsuite", name=f"groundtruth-pqc.{lang}", tests=str(len(mine)),
                              failures=str(sum(c["status"] == FAIL for c in mine)), skipped=str(sum(c["status"] == WARN for c in mine)))
        for c in mine:
            case = ET.SubElement(suite, "testcase", classname=f"groundtruth-pqc.{lang}", name=c["name"])
            msg = f"value {_pct(c['value'])}, limit {_limit(c)}" + (f": {c['detail']}" if c["detail"] else "")
            if c["status"] == FAIL:
                ET.SubElement(case, "failure", message=msg[:500]).text = msg
            elif c["status"] == WARN:
                ET.SubElement(case, "skipped", message=msg[:500])
        if lang in results:
            r = results[lang]
            ET.SubElement(suite, "system-out").text = "missed:\n" + "\n".join(r["missed"]) + "\nfalse alarms:\n" + "\n".join(r["false_alarms"])
    root.set("tests", str(len(checks)))
    root.set("failures", str(sum(c["status"] == FAIL for c in checks)))
    ET.indent(root)
    return ET.tostring(root, encoding="unicode", xml_declaration=True) + "\n"


def write(path, text):
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a" if path == os.environ.get("GITHUB_STEP_SUMMARY") else "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError as e:
        raise UsageError(f"{path}: can't write it ({e.strerror})") from None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m scoring.gate", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n", 1)[1])
    ap.add_argument("files", nargs="+", help="scanner output: CycloneDX CBOM, SARIF or groundtruth result JSON")
    ap.add_argument("--lang", default="auto", choices=["auto", *LANGS], help="language of the findings (default: from their paths)")
    ap.add_argument("--overlay", metavar="DIR", help="your own cases on top of the public ones: DIR/corpus/<lang>/ and DIR/labels/<lang>.json")
    g = ap.add_argument_group("thresholds (each language must meet them)")
    g.add_argument("--min-precision", type=fraction, metavar="PCT")
    g.add_argument("--min-recall", type=fraction, metavar="PCT")
    g.add_argument("--min-f1", type=fraction, metavar="PCT")
    g.add_argument("--min-recall-for", type=category_limit, action="append", default=[], metavar="CATEGORY=PCT",
                   help=f"recall for one category: {', '.join(CATEGORIES)} (repeatable)")
    g.add_argument("--max-false-alarms", type=int, metavar="N")
    g.add_argument("--require-valid-cbom", action="store_true", help="fail if a CBOM breaks the CycloneDX 1.6 schema")
    b = ap.add_argument_group("baseline (regressions)")
    b.add_argument("--baseline", metavar="FILE", help="compare with this earlier result")
    b.add_argument("--max-drop", type=fraction, default=0.0, metavar="PCT", help="allowed fall in precision, recall or F1 (default 0)")
    b.add_argument("--allow-new-misses", action="store_true", help="don't fail when an asset found before is now missed")
    b.add_argument("--allow-new-false-alarms", action="store_true", help="don't fail on false alarms not in the baseline")
    b.add_argument("--write-baseline", metavar="FILE", help="save this result as the baseline for later runs")
    h = ap.add_argument_group("history (python3 -m app --gate-history FILE shows it)")
    h.add_argument("--history", metavar="FILE", help="add this run to a history file, one JSON line per run")
    h.add_argument("--name", default="my scanner", help="the scanner's name in the history (default: my scanner)")
    h.add_argument("--scanner-version", metavar="TEXT", help="the scanner's version, so the history can tell a scanner change from an answer-key change")
    o = ap.add_argument_group("reports")
    o.add_argument("--junit", metavar="FILE", help="JUnit XML: one test per check")
    o.add_argument("--json", metavar="FILE", help="everything, as JSON")
    o.add_argument("--summary", metavar="FILE", default=os.environ.get("GITHUB_STEP_SUMMARY"),
                   help="Markdown summary (default: $GITHUB_STEP_SUMMARY when set)")
    o.add_argument("--quiet", action="store_true", help="print only failures")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    if args.max_false_alarms is not None and args.max_false_alarms < 0:
        print("error: --max-false-alarms can't be negative", file=sys.stderr)
        return 2
    try:
        baseline = load_baseline(args.baseline) if args.baseline else None
        results, notes, cbom = evaluate(args.files, args.lang, args.overlay)
        checks = check(results, args, baseline, cbom)
        failed = [c for c in checks if c["status"] == FAIL]
        report = {"result": FAIL if failed else PASS, "inputs": notes, "checks": checks, "languages": results}
        if args.json:
            write(args.json, json.dumps(report, indent=1) + "\n")
        if args.junit:
            write(args.junit, junit_xml(results, checks))
        if args.summary:
            write(args.summary, summary_md(results, checks, notes) + "\n")
        if args.write_baseline:
            write(args.write_baseline, json.dumps(baseline_of(results), indent=1) + "\n")
        if args.history:
            append_history(args.history, history_entry(results, report["result"], args))
    except UsageError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if not args.quiet:
        for n in notes:
            print(n)
        for lang in sorted(results, key=LANGS.index):
            o = results[lang]["overall"]
            print(f"{lang}: precision {_pct(o['precision'])}, recall {_pct(o['recall'])}, F1 {_pct(o['f1'])}, "
                  f"{o['tp']} found, {o['fn']} missed, {o['fp']} false alarms")
    for c in checks:
        if c["status"] != PASS or not args.quiet:
            mark = {PASS: "PASS", FAIL: "FAIL", WARN: "WARN"}[c["status"]]
            print(f"{mark}  {c['lang']}: {c['name']} (value {_pct(c['value'])}{', limit ' + _limit(c) if _limit(c) else ''})"
                  + (f"\n      {c['detail']}" if c["detail"] and c["status"] != PASS else ""))
    if args.write_baseline and not args.quiet:
        print(f"baseline written to {args.write_baseline}")
    print(f"gate {'FAILED' if failed else 'passed'}: {len(checks) - len(failed)} of {len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
