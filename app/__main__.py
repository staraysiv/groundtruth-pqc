"""groundtruth-pqc local app: browse the results and score your own scanner's CBOM or SARIF.

    python3 -m app                 # opens http://127.0.0.1:8765 in your browser
    python3 -m app --port 9000 --no-browser
    python3 -m app --gate-history ci/gate-history.jsonl   # your own scanner's gate runs, in Score history

Standard library only, so it runs anywhere Python 3.10+ does. It listens on 127.0.0.1 only and reads
nothing outside this repository except the --gate-history files you name.
"""
import argparse
import functools
import json
import threading
import traceback
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from app.history import gate_history, history
from harness.readme import LANGS, NAMES, name
from scoring import ingest
from scoring.score import CORPUS, load_cases, normalize_family, score, validate_cbom

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
STATIC = HERE / "static"  # the built front end (app/web, npm run build); committed, so running the app needs no Node
TYPES = {".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png", ".woff2": "font/woff2", ".txt": "text/plain; charset=utf-8"}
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

@functools.lru_cache(maxsize=1)  # the results don't change while the app runs; load_state reads them once too
def _history():
    return history(ROOT)


GATE_HISTORY = []  # --gate-history files; read again on every request, so a newer download shows without a restart


def score_history(lang):
    """Each scanner's runs in one language, oldest first, with why each score moved: your gate runs, then the benchmark's."""
    own, bad = gate_history(GATE_HISTORY) if GATE_HISTORY else ({}, 0)
    mine = [{"scanner": sc, "name": sc.removeprefix("gate:"), "source": "gate", "points": pts} for sc, pts in own.get(lang, {}).items()]
    bench = [{"scanner": sc, "name": display(sc, lang), "source": "benchmark", "points": pts} for sc, pts in _history().get(lang, {}).items()]
    return {"lang": lang, "scanners": mine + bench, "gate_files": len(GATE_HISTORY), "unreadable_lines": bad}


def score_upload(data, lang_hint="auto"):
    """Raises ValueError (with a message for the person) for anything it can't score; nothing else."""
    doc, kind, raw = ingest.read(data)
    by_lang, unplaced = ingest.place(raw, lang_hint, CASES)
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
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; font-src 'self'; "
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
        if u.path in ("/api/cases", "/api/case", "/api/history") and lang not in CASES:
            return self._error(HTTPStatus.NOT_FOUND, f"no language {str(lang)[:40]!r}; the languages are {', '.join(CASES)}")
        if u.path == "/api/cases":
            return self._send(case_list(lang))
        if u.path == "/api/case":
            d = case_detail(lang, q.get("id", ""))
            return self._send(d) if d else self._error(HTTPStatus.NOT_FOUND, f"no case {q.get('id', '')[:80]!r} in {lang}")
        if u.path == "/api/history":
            return self._send(score_history(lang))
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
    ap.add_argument("--gate-history", action="append", default=[], metavar="FILE",
                    help="a run history written by python3 -m scoring.gate --history (repeatable)")
    a = ap.parse_args(argv)
    for f in a.gate_history:
        if not Path(f).is_file():
            ap.error(f"--gate-history {f}: no such file")
    GATE_HISTORY[:] = [str(Path(f).resolve()) for f in a.gate_history]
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
