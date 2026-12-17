"""Run scanners over the corpus, score them and write the leaderboard.

    python3 -m harness.run                       # every registered scanner
    python3 -m harness.run --scanners regex-baseline
"""
import argparse
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

from harness.adapters import baseline, semgrep
from scoring.score import CORPUS, corpus_hash, load_cases, score

# ponytail: adapters run in-process; move each into its own pinned, network-off container
# once third-party scanners are added (see docs/architecture.md).
ADAPTERS = {a.NAME: a for a in (baseline, semgrep)}
RESULTS = Path(__file__).resolve().parent.parent / "results"
CATEGORIES = ["direct", "alias", "wrapper", "runtime-config", "negative"]


def pct(x):
    return "—" if x is None else f"{x:.0%}"


def leaderboard(runs, manifest):
    header = ["Scanner", "Version", "Precision", "Recall", "F1", *(f"{c} recall" for c in CATEGORIES[:-1]), "Negative FPs"]
    rows = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for name, version, s in sorted(runs, key=lambda r: -(r[2]["overall"]["f1"] or 0)):
        o, cats = s["overall"], s["categories"]
        per_cat = [pct(cats.get(c, {}).get("recall")) for c in CATEGORIES[:-1]]
        rows.append(f"| {name} | {version} | {pct(o['precision'])} | {pct(o['recall'])} | {pct(o['f1'])} | "
                    + " | ".join(per_cat) + f" | {cats.get('negative', {}).get('fp', 0)} |")
    return ("# Leaderboard\n\n"
            f"Corpus `{manifest['corpus_sha256'][:12]}` · {manifest['cases']} cases, {manifest['assets']} labelled assets"
            f" · run {manifest['timestamp']}\n\n" + "\n".join(rows) + "\n\n"
            "Precision, recall and F1 count every labelled asset. Per-category columns are recall; "
            "negative cases have no assets, so they report false positives instead.\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--scanners", nargs="+", default=list(ADAPTERS), choices=list(ADAPTERS))
    ap.add_argument("--lang", default="python")
    a = ap.parse_args(argv)

    cases = load_cases(a.lang)
    manifest = {"timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "corpus_sha256": corpus_hash(), "language": a.lang, "cases": len(cases),
                "assets": sum(len(c["assets"]) for c in cases), "python": platform.python_version(),
                "scanners": {}}
    RESULTS.mkdir(exist_ok=True)
    runs = []
    for name in a.scanners:
        ad = ADAPTERS[name]
        if ad.VERSION == "not installed":
            print(f"{name}: skipped, not installed (see harness/adapters/{ad.__name__.rsplit('.', 1)[-1]}.py)")
            continue
        findings = ad.scan(CORPUS / a.lang)
        findings = [{**f, "file": f"{a.lang}/{f['file']}"} for f in findings]
        s = score(findings, cases)
        manifest["scanners"][name] = ad.VERSION
        (RESULTS / f"{name}.json").write_text(json.dumps({"scanner": name, "version": ad.VERSION,
                                                           "score": s, "findings": findings}, indent=2) + "\n")
        runs.append((name, ad.VERSION, s))
        o = s["overall"]
        print(f"{name}: precision {pct(o['precision'])}, recall {pct(o['recall'])}, F1 {pct(o['f1'])}")

    (RESULTS / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (RESULTS / "leaderboard.md").write_text(leaderboard(runs, manifest))
    print(f"wrote {RESULTS / 'leaderboard.md'}")


if __name__ == "__main__":
    main()
