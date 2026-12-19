"""Checks the local app: its API never fails without a clear answer, uploads of any shape are handled, and every screen
renders in headless Chrome (skipped when Chrome isn't installed).

    python3 tests/test_app.py
"""
import copy
import functools
import json
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.__main__ import Handler, score_upload  # noqa: E402

SAMPLE = (ROOT / "app" / "sample-cbom.json").read_bytes()


def serve(handler):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def call(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read(), r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read(), e.headers


def test_api():
    srv, base = serve(Handler)
    try:
        st, body, h = call(base + "/")
        assert st == 200 and b'<div id="root">' in body and "script-src 'self'" in h["Content-Security-Policy"]
        assets = sorted(p.name for p in (ROOT / "app" / "static" / "assets").iterdir())
        assert any(a.endswith(".js") for a in assets) and any(a.endswith(".css") for a in assets), "run npm run build in app/web"
        for a in assets:
            st, _, h = call(f"{base}/assets/{a}")
            assert st == 200 and "immutable" in h["Cache-Control"], a
        for bad in ("/assets/../__main__.py", "/assets/..%2F__main__.py", "/assets/x.py", "/assets/", "/assets/.hidden.js",
                    "/static/index.html", "/web/package.json"):
            assert call(base + bad)[0] == 404, bad
        for path, want in [("/api/overview", 200), ("/api/cases?lang=go", 200), ("/api/case?lang=python&id=d05_md5", 200),
                           ("/api/sample", 200), ("/api/history?lang=c", 200), ("/api/history?lang=xx", 404), ("/api/cases?lang=xx", 404), ("/api/cases", 404),
                           ("/api/case?lang=python&id=../../README.md", 404), ("/api/case?lang=python", 404),
                           ("/../README.md", 404), ("/app/__main__.py", 404), ("/api/case?lang=python&id=%00", 404)]:
            st, body, _ = call(base + path)
            assert st == want and isinstance(json.loads(body), (dict, list)), (path, st)
        st, body, _ = call(base + "/api/overview", headers={"Host": "evil.example:80"})
        assert st == 403, "a page on another host name must not reach the app"
        for data, want in [(SAMPLE, 200), (b"", 400), (b"x", 400), (b"[]", 400), (b"null", 400), (b"{}", 400),
                           (b"\xff\xfe\x00", 400), (b"[" * 100000, 400), (b'{"runs": 5}', 400),
                           ('{"bomFormat": "CycloneDX"}'.encode("utf-16"), 400),
                           (b'{"bomFormat": "CycloneDX", "components": [{"name": "MD5", "evidence": {"occurrences": '
                            b'[{"location": "C:\\\\work\\\\corpus\\\\python\\\\d05_md5\\\\main.py", "line": 4}]}}]}', 200)]:
            st, body, _ = call(base + "/api/score?lang=auto", data=data)
            j = json.loads(body)
            assert st == want and (("error" in j) == (want != 200)), (data[:40], st, j)
        st, body, _ = call(base + "/api/score", data=b"{}", headers={"Content-Length": "not-a-number"})
        assert st == 400
    finally:
        srv.shutdown()


def _mutations(doc, rng):
    """Every node of the document, replaced in turn by a value of the wrong type."""
    paths = []

    def walk(x, path):
        paths.append(path)
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, path + [k])
        elif isinstance(x, list):
            for i, v in enumerate(x[:3]):
                walk(v, path + [i])
    walk(doc, [])
    for path in paths:
        for bad in (None, [], {}, "", "x", 0, -1, True, 1e308, [None], {"a": None}):
            d = copy.deepcopy(doc)
            if not path:
                yield bad
                continue
            node = d
            for k in path[:-1]:
                node = node[k]
            node[path[-1]] = bad
            yield d
    for _ in range(50):  # and some random deletions
        d = copy.deepcopy(doc)
        comps = d["components"]
        for _ in range(rng.randint(1, 5)):
            c = rng.choice(comps)
            if isinstance(c, dict) and c:
                c.pop(rng.choice(list(c)))
        yield d


def test_uploads_of_any_shape():
    """Whatever the JSON, scoring either works or raises ValueError with a message."""
    doc = json.loads(SAMPLE)
    doc["components"] = doc["components"][:4]
    n = 0
    for d in _mutations(doc, random.Random(7)):
        try:
            score_upload(json.dumps(d).encode())
        except ValueError as e:
            assert str(e)
        n += 1
    assert n > 300, n


CHROME = next((c for c in [shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser")] +
               ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"] if c and Path(c).exists()), None)


def dom(url, budget=5000):
    with tempfile.TemporaryDirectory() as prof:
        r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={prof}",
                            f"--virtual-time-budget={budget}", "--dump-dom", url], capture_output=True, text=True, timeout=90)
    return r.stdout


SCREENS = [  # (address, text the screen must show)
    ("#/", "How well do crypto scanners"), ("", "How well do crypto scanners"), ("#/board/java", "Java leaderboard"),
    ("#/cases/c?q=mlkem&c=direct", "d61_boring_mlkem768"), ("#/cases/go?s=nope&c=nope", "of 64"),
    ("#/case/java/d21_bc_ed25519?s=cbomkit", "Ed25519KeyPairGenerator"), ("#/case/c/w10_boring_kem_helper_file", "kem.h"),
    ("#/score", "Drop a CBOM or SARIF file"), ("#/score/sample", "rank 4 of 13"), ("#/board/c", "C leaderboard"),
    ("#/board/klingon", "No such page"), ("#/cases/zz", "No such page"), ("#/case/python/..%2F..%2FREADME.md", "No such page"),
    ("#/case/python", "No such page"), ("#/nowhere", "No such page"), ("#/case/python/%E0%A4%A", "No such page"),
    ("#/score/other", "No such page"), ("#/", "F1 by scanner, per language"), ("#/case/go/d01_rsa_keygen", "Breadcrumb"),
    ("#/history/java", "Java score history"), ("#/history/klingon", "No such page"),
]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def test_screens():
    if not CHROME:
        print("skip screens: no Chrome or Chromium")
        return
    srv, base = serve(Handler)
    static, sbase = serve(functools.partial(Quiet, directory=str(ROOT / "app" / "static")))  # the page without its API
    try:
        jobs = [(base + "/" + frag, want) for frag, want in SCREENS] + [(sbase + "/#/", "can't read")]
        with ThreadPoolExecutor(6) as ex:
            for (url, want), html in zip(jobs, ex.map(lambda j: dom(j[0]), jobs)):
                for budget in (15000, 30000):  # a busy machine: slower, longer tries
                    if want in html.replace("&#39;", "'").replace("&amp;", "&"):
                        break
                    html = dom(url, budget=budget)
                assert 'data-crash=""' not in html, f"{url}: the page broke"  # the attribute as rendered, not the script text
                assert want in html.replace("&#39;", "'").replace("&amp;", "&"), f"{url}: expected {want!r}"
    finally:
        srv.shutdown()
        static.shutdown()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("ok app")
