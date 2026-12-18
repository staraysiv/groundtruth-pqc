"""groundtruth-pqc local app: browse the results and score your own scanner's CBOM or SARIF.

    python3 -m app                 # opens http://127.0.0.1:8765 in your browser
    python3 -m app --port 9000 --no-browser

Standard library only, so it runs anywhere Python 3.10+ does. It listens on 127.0.0.1 only and reads
nothing outside this repository.
"""
import argparse
import json
import threading
import traceback
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from harness.readme import LANGS, NAMES, name
from scoring.score import CORPUS, load_cases, normalize_family, score, validate_cbom

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
STATIC = HERE / "static"  # the built front end (app/web, npm run build); committed, so running the app needs no Node
TYPES = {".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png"}
RESULTS = ROOT / "results"
MAX_UPLOAD = 64 * 1024 * 1024


def load_state():
    """Everything the page shows, read once at start."""
    cases = {lang: load_cases(lang) for lang, _ in LANGS}
    results = {lang: {} for lang, _ in LANGS}
    for lang, _ in LANGS:
        for f in sorted((RESULTS / lang).glob("*.json")):
            if f.name != "manifest.json":
                try:
                    r = json.loads(f.read_text())
                    results[lang][r["scanner"]] = r
                except (OSError, ValueError, KeyError, TypeError) as e:  # one bad file must not stop the app
                    print(f"skipping {f.relative_to(ROOT)}: {e}")
    try:
        cc = json.loads((RESULTS / "crosscheck" / "cryptoapi-bench.json").read_text())
    except (OSError, ValueError):
        cc = {"cases": [], "scanners": {}}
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
        detail = next((x for x in r["score"]["cases"] if x["case"] == cid), None)
        if detail is None:  # results from an older corpus that lacks this case
            continue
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

# Uploads are untrusted: every field may be missing, null or the wrong type. These keep the walk from failing.
def _d(x):
    return x if isinstance(x, dict) else {}


def _l(x):
    return x if isinstance(x, list) else []


def _s(x):
    return x if isinstance(x, str) and x.strip() else None


def _line(x):
    try:
        n = int(x)
    except (TypeError, ValueError, OverflowError):
        return None
    return n if 0 < n < 10_000_000 and not isinstance(x, bool) else None


def _fam(x):
    try:
        return normalize_family(x) if _s(x) else None
    except TypeError:
        return None


def _findings_from_cbom(bom):
    out = []
    for comp in map(_d, _l(bom.get("components"))):
        algo = _d(_d(comp.get("cryptoProperties")).get("algorithmProperties"))
        raw = _s(comp.get("name")) or _s(algo.get("algorithmFamily")) or _s(algo.get("parameterSetIdentifier"))
        if _fam(raw) is None and _fam(algo.get("algorithmFamily")):
            raw = algo["algorithmFamily"]
        for o in map(_d, _l(_d(comp.get("evidence")).get("occurrences"))):
            loc, line = _s(o.get("location")), _line(o.get("line"))
            if loc and line:
                out.append((loc, line, raw))
    return out


def _findings_from_sarif(sarif):
    out = []
    for run in map(_d, _l(sarif.get("runs"))):
        for res in map(_d, _l(run.get("results"))):
            fam = next((x for x in (res.get("ruleId"), _d(res.get("properties")).get("algorithm"),
                                    _d(res.get("message")).get("text")) if _fam(x)), None)
            for loc in map(_d, _l(res.get("locations"))):
                phys = _d(loc.get("physicalLocation"))
                uri = _s(_d(phys.get("artifactLocation")).get("uri"))
                line = _line(_d(phys.get("region")).get("startLine"))
                if uri and line:
                    out.append((uri, line, fam))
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
    """Raises ValueError (with a message for the person) for anything it can't score; nothing else."""
    try:
        doc = json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as e:
        raise ValueError(f"this file isn't valid JSON ({str(e)[:120]})") from None
    if not isinstance(doc, dict):
        raise ValueError("this JSON isn't a CycloneDX CBOM or a SARIF log (its top level is not an object)")
    if doc.get("bomFormat") == "CycloneDX":
        kind, raw = "CycloneDX CBOM", _findings_from_cbom(doc)
    elif "runs" in doc:
        kind, raw = "SARIF", _findings_from_sarif(doc)
    else:
        raise ValueError("this JSON isn't a CycloneDX CBOM (no \"bomFormat\": \"CycloneDX\") or a SARIF log (no \"runs\")")
    if not raw:
        raise ValueError(f"this {kind} has no findings with a file and line to score")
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
        raise ValueError(f"none of the {len(raw)} findings point into a test case; run the scanner on the corpus/ folder "
                         "(or corpus/<language>/) so its paths name the case folders")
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
        except Exception:  # a schema library failure must not lose the score
            out["cbom"] = {"skipped": True}
    return out


# --- HTTP ------------------------------------------------------------------------------

# The page runs only its own built scripts and styles and talks only to this server; nothing else may load or frame it.
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; "
       "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")


class Handler(BaseHTTPRequestHandler):
    server_version = "groundtruth-pqc"
    sys_version = ""

    def log_message(self, *args):
        pass

    def _send(self, body, ctype="application/json", status=HTTPStatus.OK, cache=False):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        try:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            # built assets have a content hash in their name, so they can be kept; everything else is always fresh
            self.send_header("Cache-Control", "public, max-age=31536000, immutable" if cache else "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", CSP)
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):  # the browser went away mid-answer
            pass

    def _error(self, status, msg):
        self._send({"error": msg}, status=status)

    def _local(self):
        """Refuse requests whose Host isn't this machine: a web page that rebinds its DNS name to 127.0.0.1 can't use the app."""
        port = self.server.server_address[1]
        if self.headers.get("Host", "") in {f"127.0.0.1:{port}", f"localhost:{port}", f"[::1]:{port}"}:
            return True
        self._error(HTTPStatus.FORBIDDEN, "open the app at http://127.0.0.1:%d/" % port)
        return False

    def _guard(self, fn):
        try:
            if self._local():
                fn()
        except Exception as e:  # never drop the connection without an answer
            traceback.print_exc()
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, f"the app hit an error: {type(e).__name__}: {str(e)[:200]}")

    def do_GET(self):
        self._guard(self._get)

    def do_POST(self):
        self._guard(self._post)

    def _get(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        lang = q.get("lang")
        if u.path in ("/", "/index.html"):
            page = STATIC / "index.html"
            if not page.exists():
                return self._send(b"<!DOCTYPE html><p>The front end isn't built. Run: cd app/web && npm ci && npm run build</p>",
                                  "text/html; charset=utf-8", HTTPStatus.SERVICE_UNAVAILABLE)
            return self._send(page.read_bytes(), "text/html; charset=utf-8")
        if u.path.startswith("/assets/"):  # only plain file names inside static/assets, never a path
            name = u.path.removeprefix("/assets/")
            f = STATIC / "assets" / name
            if "/" in name or "\\" in name or name.startswith(".") or Path(name).suffix not in TYPES or not f.is_file():
                return self._error(HTTPStatus.NOT_FOUND, "not found")
            return self._send(f.read_bytes(), TYPES[f.suffix], cache=True)
        if u.path == "/api/overview":
            return self._send(overview())
        if u.path in ("/api/cases", "/api/case") and lang not in CASES:
            return self._error(HTTPStatus.NOT_FOUND, f"no language {str(lang)[:40]!r}; the languages are {', '.join(CASES)}")
        if u.path == "/api/cases":
            return self._send(case_list(lang))
        if u.path == "/api/case":
            d = case_detail(lang, q.get("id", ""))
            return self._send(d) if d else self._error(HTTPStatus.NOT_FOUND, f"no case {q.get('id', '')[:80]!r} in {lang}")
        if u.path == "/api/sample":
            return self._send((HERE / "sample-cbom.json").read_bytes())
        self._error(HTTPStatus.NOT_FOUND, "not found")

    def _post(self):
        u = urlparse(self.path)
        if u.path != "/api/score":
            return self._error(HTTPStatus.NOT_FOUND, "not found")
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = -1
        if not 0 < n <= MAX_UPLOAD:
            self.close_connection = True  # the body is left unread
            return self._error(HTTPStatus.REQUEST_ENTITY_TOO_LARGE if n > MAX_UPLOAD else HTTPStatus.BAD_REQUEST,
                               f"the file must be between 1 byte and {MAX_UPLOAD // 2**20} MB")
        lang = parse_qs(u.query).get("lang", ["auto"])[0]
        body = self.rfile.read(n)
        try:
            self._send(score_upload(body, lang if lang in CASES else "auto"))
        except ValueError as e:
            self._error(HTTPStatus.BAD_REQUEST, str(e))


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
