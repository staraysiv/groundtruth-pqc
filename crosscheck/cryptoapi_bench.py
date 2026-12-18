"""Cross-check: run the scanners on CryptoAPI-Bench (Afrose, Rahaman and Yao, SecDev 2019; MIT).

    git clone https://github.com/CryptoAPI-Bench/CryptoAPI-Bench vendor/cryptoapi-bench   # pinned: e6b6b50
    .venv/bin/python -m crosscheck.cryptoapi_bench

CryptoAPI-Bench is a misuse benchmark, not an inventory. Its own answer key
(CryptoAPI-Bench_details.xlsx) names the weak algorithm in each case, which is exactly an
inventory question: did the scanner report that algorithm? Only the five algorithm-choice groups
are used (ECB, broken cipher, weak RSA, broken hash, broken MAC). The sheet's line numbers are
partly mangled into Excel dates and mark every misuse line, so scoring is per case: a hit is any
finding in the case's files that normalizes to the labelled family. That measures recall only;
precision needs a full inventory, which CryptoAPI-Bench doesn't label. Path-sensitive cases are
marked "not vulnerable" (the weak algorithm sits on a dead branch) and are skipped.
"""
import json
import re
import shutil
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET
from pathlib import Path

from harness.run import ADAPTERS
from scoring.score import normalize_family

ROOT = Path(__file__).resolve().parent.parent
CAB = ROOT / "vendor" / "cryptoapi-bench"
BENCH = CAB / "src" / "main" / "java" / "org" / "cryptoapi" / "bench"
OUT = ROOT / "results" / "crosscheck"
GROUPS = {"11": "ECB mode", "14": "broken cipher", "15": "weak RSA", "16": "broken hash", "17": "broken MAC"}
SECTIONS = {"1": "basic", "2": "interprocedural (2 methods)", "3": "interprocedural (3+ methods)",
            "4": "field sensitive", "6": "interprocedural + field sensitive", "8": "multiple classes"}
OURS = {"1": "direct", "2": "wrapper", "3": "wrapper", "4": "wrapper", "6": "wrapper", "8": "wrapper"}
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def sheet_rows(xlsx):
    z = zipfile.ZipFile(xlsx)
    strings = ["".join(t.text or "" for t in si.iter(M + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(M + "row"):
        row = {}
        for c in r:
            v = c.find(M + "v")
            if v is not None:
                row[re.sub(r"\d", "", c.get("r"))] = strings[int(v.text)] if c.get("t") == "s" else v.text
        yield row


def load_cases():
    files = {p.name: p for p in BENCH.rglob("*.java")}
    cases = []
    for row in sheet_rows(CAB / "CryptoAPI-Bench_details.xlsx"):
        code = (row.get("C") or "").split(".")
        if len(code) != 3 or code[0] not in GROUPS or row.get("D") != "1":  # skips the header and secure cases
            continue
        group, section = code[:2]
        if section not in SECTIONS:
            continue
        names = [n if n.endswith(".java") else n + ".java" for n in row["B"].split()]
        kind = row["E"].strip()
        family = "AES" if "ECB" in kind else normalize_family(kind)  # ECB cases use AES; the mode isn't scored
        assert family and all(n in files for n in names), row
        cases.append({"id": names[0][:-5], "group": GROUPS[group], "section": SECTIONS[section],
                      "ours": OURS[section], "family": family, "files": [files[n] for n in names]})
    return cases


def main():
    cases = load_cases()
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        corpus = Path(tmp) / "cab"
        for c in cases:  # one dir per case: several files in a folder define the same helper class
            (corpus / c["id"]).mkdir(parents=True)
            for f in c["files"]:
                shutil.copy(f, corpus / c["id"] / f.name)
        def run(name):
            found = {}
            for f in ADAPTERS[name].scan(corpus, "java"):
                found.setdefault(f["file"].split("/")[0], set()).add(normalize_family(f["family"]))
            return name, sorted(c["id"] for c in cases if c["family"] in found.get(c["id"], ()))
        names = [n for n, ad in ADAPTERS.items() if ad.VERSION != "not installed"]
        with ThreadPoolExecutor(max_workers=len(names)) as pool:  # each scanner runs once, so no LAST_CBOM clash
            for name, hits in pool.map(run, names):
                results[name] = {"version": ADAPTERS[name].VERSION, "hits": hits}
                print(f"{name}: {len(hits)}/{len(cases)}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "cryptoapi-bench.json").write_text(json.dumps(
        {"source": "CryptoAPI-Bench e6b6b50", "cases": [{k: v for k, v in c.items() if k != "files"} for c in cases],
         "scanners": results}, indent=2) + "\n")
    (OUT / "cryptoapi-bench.md").write_text(report(cases, results))
    print(f"wrote {OUT / 'cryptoapi-bench.md'}")


def report(cases, results):
    names = sorted(results, key=lambda n: -len(results[n]["hits"]))
    def table(key, keys):
        rows = [f"| {key} | cases | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
        for k in keys:
            ids = [c["id"] for c in cases if c[key] == k]
            if ids:
                rows.append(f"| {k} | {len(ids)} | " + " | ".join(
                    f"{sum(i in results[n]['hits'] for i in ids)}/{len(ids)}" for n in names) + " |")
        rows.append(f"| **all** | {len(cases)} | " + " | ".join(f"**{len(results[n]['hits'])}/{len(cases)}**" for n in names) + " |")
        return "\n".join(rows)
    return ("# Cross-check: CryptoAPI-Bench\n\n"
            f"CryptoAPI-Bench `e6b6b50`, {len(cases)} algorithm-choice cases, labels from its own answer key. "
            "A case counts as found when the scanner reports the labelled algorithm family anywhere in the case's files "
            "(recall only). Versions: " + ", ".join(f"{n} {results[n]['version']}" for n in names) + ".\n\n"
            "## By CryptoAPI-Bench section\n\n" + table("section", list(SECTIONS.values())) + "\n\n"
            "## By weakness\n\n" + table("group", list(GROUPS.values())) + "\n")


if __name__ == "__main__":
    main()
