"""Run scanners over the corpus, score them and write the leaderboard.

    python3 -m harness.run                       # every registered scanner
    python3 -m harness.run --scanners regex-baseline
    python3 -m harness.run --lang java
"""
import argparse
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

from harness.adapters import (baseline, cbomkit, cipherscope, codeql, cryptoscan, cryptosweep, oqs, pqblocks, pqccbomscan, pqswitch,
                              qcbom, semgrep, torvon)
from scoring.score import CORPUS, LABELS, corpus_hash, load_cases, score, validate_cbom

# Third-party scanners run pinned: CBOMkit and cryptosweep in Docker with --network none,
# Semgrep from a project venv with --metrics=off and locally pinned rules.
# ponytail: Semgrep and the regex baseline run on the host, not in a container.
ADAPTERS = {a.NAME: a for a in (baseline, semgrep, cryptosweep, cbomkit, codeql, oqs, cipherscope, cryptoscan, pqswitch,
                                     qcbom, pqccbomscan, torvon, pqblocks)}
RESULTS = Path(__file__).resolve().parent.parent / "results"
CATEGORIES = ["direct", "alias", "wrapper", "runtime-config", "negative"]


def pct(x):
    return "—" if x is None else f"{x:.0%}"


def cbom_cell(v):
    return "—" if v is None else ("✅" if v["valid"] else f"❌ {v['errors']} errors")


def leaderboard(runs, manifest):
    header = ["Scanner", "Version", "Precision", "Recall", "F1", *(f"{c} recall" for c in CATEGORIES[:-1]),
              "Negative FPs", "Valid CBOM"]
    rows = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for name, version, s in sorted(runs, key=lambda r: -(r[2]["overall"]["f1"] or 0)):
        o, cats = s["overall"], s["categories"]
        per_cat = [pct(cats.get(c, {}).get("recall")) for c in CATEGORIES[:-1]]
        rows.append(f"| {name} | {version} | {pct(o['precision'])} | {pct(o['recall'])} | {pct(o['f1'])} | "
                    + " | ".join(per_cat) + f" | {cats.get('negative', {}).get('fp', 0)} | {cbom_cell(s.get('cbom'))} |")
    rows += [f"| {n} | {v} |" + " |" * (len(header) - 2) for n, v in manifest["scanners"].items() if v.startswith("no ")]
    return (f"# Leaderboard: {manifest['language'].capitalize()}\n\n"
            f"Corpus `{manifest['corpus_sha256'][:12]}` · {manifest['cases']} cases, {manifest['assets']} labelled assets"
            f" · run {manifest['timestamp']}\n\n" + "\n".join(rows) + "\n\n"
            "Precision, recall and F1 count every labelled asset. Per-category columns are recall; "
            "negative cases have no assets, so they report false positives instead. "
            "Valid CBOM checks the scanner's CBOM against the CycloneDX 1.6 schema (— means it emits none).\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--scanners", nargs="+", default=list(ADAPTERS), choices=list(ADAPTERS))
    ap.add_argument("--lang", default="python", choices=[p.stem for p in LABELS.glob("*.json")])
    a = ap.parse_args(argv)
    out_dir = RESULTS / a.lang

    cases = load_cases(a.lang)
    manifest = {"timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "corpus_sha256": corpus_hash(), "language": a.lang, "cases": len(cases),
                "assets": sum(1 for c in cases for x in c["assets"] if not x.get("optional")), "python": platform.python_version(),
                "scanners": {}}
    out_dir.mkdir(parents=True, exist_ok=True)
    runs = []
    for name in a.scanners:
        ad = ADAPTERS[name]
        if a.lang not in getattr(ad, "LANGS", (a.lang,)):
            print(f"{name}: skipped, no {a.lang} support")
            manifest["scanners"][name] = f"no {a.lang} support"
            continue
        if ad.VERSION == "not installed":
            print(f"{name}: skipped, not installed (see harness/adapters/{ad.__name__.rsplit('.', 1)[-1]}.py)")
            continue
        findings = ad.scan(CORPUS / a.lang, a.lang)
        findings = [{**f, "file": f"{a.lang}/{f['file']}"} for f in findings]
        s = score(findings, cases)
        if getattr(ad, "LAST_CBOM", None) is not None:
            s["cbom"] = validate_cbom(ad.LAST_CBOM)
        manifest["scanners"][name] = ad.VERSION
        (out_dir / f"{name}.json").write_text(json.dumps({"scanner": name, "version": ad.VERSION,
                                                           "score": s, "findings": findings}, indent=2) + "\n")
        runs.append((name, ad.VERSION, s))
        o = s["overall"]
        print(f"{name}: precision {pct(o['precision'])}, recall {pct(o['recall'])}, F1 {pct(o['f1'])}")

    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (out_dir / "leaderboard.md").write_text(leaderboard(runs, manifest))
    print(f"wrote {out_dir / 'leaderboard.md'}")


if __name__ == "__main__":
    main()
