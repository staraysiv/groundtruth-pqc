"""groundtruth-pqc local app: browse the results and score your own scanner's CBOM or SARIF.

    python3 -m app                 # opens http://127.0.0.1:8765 in your browser
    python3 -m app --port 9000 --no-browser

Standard library only, so it runs anywhere Python 3.10+ does. It listens on 127.0.0.1 only and reads
nothing outside this repository.
"""
import argparse
import json
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from harness.readme import LANGS, NAMES, name
from scoring.score import CORPUS, load_cases, normalize_family, score, validate_cbom

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
MAX_UPLOAD = 64 * 1024 * 1024


def load_state():
    """Everything the page shows, read once at start."""
    cases = {lang: load_cases(lang) for lang, _ in LANGS}
    results = {lang: {} for lang, _ in LANGS}
    for lang, _ in LANGS:
        for f in sorted((RESULTS / lang).glob("*.json")):
            if f.name != "manifest.json":
                r = json.loads(f.read_text())
                results[lang][r["scanner"]] = r
    cc = json.loads((RESULTS / "crosscheck" / "cryptoapi-bench.json").read_text())
    return cases, results, cc


CASES, RESULTS_BY_LANG, CROSSCHECK = load_state()


def display(sc, lang):
    return name(sc, "c" if sc == "codeql" else lang)[0].split(" + ")[0] if sc in NAMES else sc


def overview():
    langs, boards = [], {}
    for lang, label in LANGS:
        cs = CASES[lang]
        langs.append({"lang": lang, "label": label, "cases": len(cs),
                      "assets": sum(1 for c in cs for a in c["assets"] if not a.get("optional"))})
        rows = []
        for sc, r in RESULTS_BY_LANG[lang].items():
            s = r["score"]
            rows.append({"scanner": sc, "name": display(sc, lang), "version": r["version"], "overall": s["overall"],
                         "categories": {k: v.get("recall") for k, v in s["categories"].items() if k != "negative"},
                         "negative_fp": s["categories"].get("negative", {}).get("fp", 0),
                         "cbom": s.get("cbom")})
        boards[lang] = sorted(rows, key=lambda x: -(x["overall"]["f1"] or 0))
    cc = {"total": len(CROSSCHECK["cases"]), "hits": {sc: len(r["hits"]) for sc, r in CROSSCHECK["scanners"].items()}}
    names = {sc: display(sc, "python") for sc in NAMES}
    return {"languages": langs, "leaderboards": boards, "crosscheck": cc, "names": names}


def case_list(lang):
    found = {}
    for sc, r in RESULTS_BY_LANG[lang].items():
        for c in r["score"]["cases"]:
            if c["tp"]:
                found.setdefault(c["case"], []).append(sc)
    return [{"id": c["id"], "category": c["category"],
             "families": sorted({a["family"] for a in c["assets"] if not a.get("optional")}),
             "found_by": sorted(found.get(c["id"], []))} for c in CASES[lang]]


def case_detail(lang, cid):
    c = next((c for c in CASES[lang] if c["id"] == cid), None)
    if c is None:
        return None
    d = CORPUS / lang / cid
    files = {p.relative_to(d).as_posix(): p.read_text(errors="replace") for p in sorted(d.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts}
    assets = [{"family": a["family"], "file": a["file"].split("/", 2)[2], "lines": a["lines"],
               "at": [[f.split("/", 2)[2], ln] for f, ln in a["at"]], "optional": bool(a.get("optional")),
               "note": a.get("note", ""), "primitive": a.get("primitive", "")} for a in c["assets"]]
    scanners = {}
    for sc, r in RESULTS_BY_LANG[lang].items():
        detail = next(x for x in r["score"]["cases"] if x["case"] == cid)
        fps = set(detail["false_positives"])
        fs = []
        for f in r["findings"]:
            if f["file"].startswith(f"{lang}/{cid}/"):
                fam = normalize_family(f["family"])
                rel = f["file"].split("/", 2)[2]
                status = ("unclassified" if fam is None else
                          "false alarm" if f"{fam}@{f['file']}:{f['line']}" in fps else "matched")
                fs.append({"file": rel, "line": f["line"], "family": fam, "raw": f["family"], "status": status})
        scanners[sc] = {"name": display(sc, lang), "tp": detail["tp"], "fn": detail["fn"], "fp": detail["fp"],
                        "misses": detail["misses"], "findings": fs}
    return {"lang": lang, "id": cid, "category": c["category"], "files": files, "assets": assets, "scanners": scanners}


# --- scoring an upload ----------------------------------------------------------------

def _findings_from_cbom(bom):
    out = []
    for comp in bom.get("components", []):
        props = comp.get("cryptoProperties") or {}
        algo = props.get("algorithmProperties") or {}
        raw = comp.get("name") or algo.get("algorithmFamily") or algo.get("parameterSetIdentifier")
        if normalize_family(raw) is None and normalize_family(algo.get("algorithmFamily")):
            raw = algo["algorithmFamily"]
        for o in (comp.get("evidence") or {}).get("occurrences", []):
            if o.get("location") and o.get("line"):
                out.append((o["location"], int(o["line"]), raw))
    return out


def _findings_from_sarif(sarif):
    out = []
    for run in sarif.get("runs", []):
        for res in run.get("results", []):
            fam = next((x for x in (res.get("ruleId"), (res.get("properties") or {}).get("algorithm"),
                                    (res.get("message") or {}).get("text")) if normalize_family(x)), None)
            for loc in res.get("locations", []):
                phys = loc.get("physicalLocation") or {}
                uri = (phys.get("artifactLocation") or {}).get("uri")
                line = (phys.get("region") or {}).get("startLine")
                if uri and line:
                    out.append((uri, int(line), fam))
    return out


def _to_corpus_path(path, lang_hint):
    """Map whatever path a scanner reported (absolute, relative, file:// URI) to '<lang>/<case>/<file>'."""
    parts = [p for p in path.removeprefix("file://").replace("\\", "/").split("/") if p not in ("", ".")]
    ids = {lang: {c["id"] for c in CASES[lang]} for lang, _ in LANGS}
    for i in range(len(parts) - 2, -1, -1):  # an explicit '<lang>/<case>/' wins
        if parts[i] in ids and parts[i + 1] in ids[parts[i]]:
            return parts[i], "/".join(parts[i:])
    for i, p in enumerate(parts):
        langs = [lang for lang in ids if p in ids[lang]]
        if lang_hint in langs:
            return lang_hint, "/".join([lang_hint, *parts[i:]])
        if len(langs) == 1 and lang_hint == "auto":
            return langs[0], "/".join([langs[0], *parts[i:]])
    return None, None


def score_upload(data, lang_hint="auto"):
    doc = json.loads(data)
    if doc.get("bomFormat") == "CycloneDX":
        kind, raw = "CycloneDX CBOM", _findings_from_cbom(doc)
    elif "runs" in doc:
        kind, raw = "SARIF", _findings_from_sarif(doc)
    else:
        raise ValueError("not a CycloneDX CBOM (bomFormat) or a SARIF log (runs)")
    by_lang, unplaced = {}, 0
    if lang_hint == "auto":  # a bare case id like n01_comment exists in every language: let the majority decide
        votes = {}
        for p, _, _ in raw:
            lang, _ = _to_corpus_path(p, "auto")
            if lang:
                votes[lang] = votes.get(lang, 0) + 1
        lang_hint = max(votes, key=votes.get) if votes else "auto"
    for p, line, fam in raw:
        lang, rel = _to_corpus_path(p, lang_hint)
        if lang is None:
            unplaced += 1
            continue
        by_lang.setdefault(lang, []).append({"file": rel, "line": line, "family": fam})
    if not by_lang:
        raise ValueError(f"none of the {len(raw)} findings point into corpus/<lang>/<case>/; scan the corpus folder itself")
    out = {"format": kind, "findings": len(raw), "outside_corpus": unplaced, "languages": {}}
    for lang, fs in by_lang.items():
        s = score(fs, CASES[lang])
        board = [r["score"]["overall"]["f1"] or 0 for r in RESULTS_BY_LANG[lang].values()]
        out["languages"][lang] = {"overall": s["overall"],
                                  "categories": {k: v for k, v in s["categories"].items()},
                                  "rank": 1 + sum(f > (s["overall"]["f1"] or 0) for f in board), "of": len(board) + 1,
                                  "cases": [c for c in s["cases"] if c["tp"] or c["fn"] or c["fp"]],
                                  "unclassified": s["unclassified_findings"]}
    if kind == "CycloneDX CBOM":
        try:
            out["cbom"] = validate_cbom(doc)
        except ImportError:  # the schema check is the one part that needs a package: pip install jsonschema
            out["cbom"] = {"skipped": True}
    return out


# --- HTTP ------------------------------------------------------------------------------

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, body, ctype="application/json", status=HTTPStatus.OK):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        lang = q.get("lang")
        if u.path == "/":
            return self._send((HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        if u.path == "/api/overview":
            return self._send(overview())
        if u.path == "/api/cases" and lang in CASES:
            return self._send(case_list(lang))
        if u.path == "/api/case" and lang in CASES:
            d = case_detail(lang, q.get("id", ""))
            return self._send(d) if d else self._send({"error": "no such case"}, status=HTTPStatus.NOT_FOUND)
        if u.path == "/api/sample":
            return self._send((HERE / "sample-cbom.json").read_bytes())
        self._send({"error": "not found"}, status=HTTPStatus.NOT_FOUND)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path != "/api/score":
            return self._send({"error": "not found"}, status=HTTPStatus.NOT_FOUND)
        n = int(self.headers.get("Content-Length") or 0)
        if not 0 < n <= MAX_UPLOAD:
            return self._send({"error": f"upload must be 1 byte to {MAX_UPLOAD // 2**20} MB"}, status=HTTPStatus.BAD_REQUEST)
        lang = parse_qs(u.query).get("lang", ["auto"])[0]
        try:
            self._send(score_upload(self.rfile.read(n), lang if lang in CASES else "auto"))
        except (ValueError, json.JSONDecodeError) as e:
            self._send({"error": str(e)}, status=HTTPStatus.BAD_REQUEST)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args(argv)
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    except OSError:  # port taken (often another copy of the app): let the OS pick a free one
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        print(f"port {a.port} is in use, so using {srv.server_address[1]} instead")
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"groundtruth-pqc app: {url}  (Ctrl+C to stop)")
    if not a.no_browser:
        threading.Timer(0.5, webbrowser.open, [url]).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
