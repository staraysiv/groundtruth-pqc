"""Run scanners over the corpus, score them and write the leaderboard.

    python3 -m harness.run                       # every registered scanner on Python
    python3 -m harness.run --lang java           # or go, c, or all
    python3 -m harness.run --lang all --scanners torvon   # rerun one scanner; keeps the others' stored results

Scanners run in parallel. Stored results are reused only if they were scored on the same corpus and labels.
"""
import argparse
import contextlib
import json
import platform
import time
import threading
from concurrent.futures import ThreadPoolExecutor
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


# Adapters that keep LAST_CBOM in a module global run one language at a time; the rest run fully in parallel.
LOCKS = {name: threading.Lock() if hasattr(ad, "LAST_CBOM") else contextlib.nullcontext() for name, ad in ADAPTERS.items()}


def run_scanner(name, lang, cases):
    ad = ADAPTERS[name]
    if lang not in getattr(ad, "LANGS", (lang,)):
        return name, f"no {lang} support", None
    if ad.VERSION == "not installed":
        return name, "not installed", None
    with LOCKS[name]:
        t = time.monotonic()
        raw = ad.scan(CORPUS / lang, lang)
        cbom = getattr(ad, "LAST_CBOM", None)
    findings = sorted(({**f, "file": f"{lang}/{f['file']}"} for f in raw),
                      key=lambda f: (f["file"], f["line"], str(f["family"]), str(f.get("raw_rule"))))
    s = score(findings, cases)
    if cbom is not None:
        s["cbom"] = validate_cbom(cbom)
    print(f"{lang} {name}: {time.monotonic() - t:.0f}s")
    return name, ad.VERSION, {"scanner": name, "version": ad.VERSION, "score": s, "findings": findings}


def run_lang(lang, scanners):
    out_dir = RESULTS / lang
    out_dir.mkdir(parents=True, exist_ok=True)
    cases = load_cases(lang)
    digest = corpus_hash(lang)
    manifest = {"timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "corpus_sha256": digest, "language": lang, "cases": len(cases),
                "assets": sum(1 for c in cases for x in c["assets"] if not x.get("optional")), "python": platform.python_version(),
                "scanners": {}}
    with ThreadPoolExecutor(max_workers=len(scanners)) as pool:  # scanners are subprocesses or containers
        fresh = {n: (v, r) for n, v, r in pool.map(lambda n: run_scanner(n, lang, cases), scanners)}
    runs = []
    for name in ADAPTERS:
        if name in fresh:
            version, res = fresh[name]
            if res is None:
                print(f"{lang} {name}: skipped, {version}")
                if version.startswith("no "):
                    manifest["scanners"][name] = version
                continue
            (out_dir / f"{name}.json").write_text(json.dumps({"corpus_sha256": digest, **res}, indent=2) + "\n")
            o = res["score"]["overall"]
            print(f"{lang} {name}: precision {pct(o['precision'])}, recall {pct(o['recall'])}, F1 {pct(o['f1'])}")
        else:  # not rerun: keep its stored result if it was scored on this corpus
            f = out_dir / f"{name}.json"
            res = json.loads(f.read_text()) if f.exists() else None
            if not res or res.get("corpus_sha256") != digest:
                if lang in getattr(ADAPTERS[name], "LANGS", (lang,)):
                    print(f"{lang} {name}: no stored result for this corpus; rerun it")
                else:
                    manifest["scanners"][name] = f"no {lang} support"
                continue
        manifest["scanners"][name] = res["version"]
        runs.append((name, res["version"], res["score"]))
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (out_dir / "leaderboard.md").write_text(leaderboard(runs, manifest))
    print(f"wrote {out_dir / 'leaderboard.md'}")


def main(argv=None):
    langs = [p.stem for p in LABELS.glob("*.json")]
    ap = argparse.ArgumentParser()
    ap.add_argument("--scanners", nargs="+", default=list(ADAPTERS), choices=list(ADAPTERS))
    ap.add_argument("--lang", default="python", choices=[*langs, "all"])
    a = ap.parse_args(argv)
    todo = sorted(langs) if a.lang == "all" else [a.lang]
    with ThreadPoolExecutor() as pool:
        list(pool.map(lambda lang: run_lang(lang, a.scanners), todo))


if __name__ == "__main__":
    main()
