"""Unit checks for the tools around the scorer: the run harness, the README generator, the CryptoAPI-Bench
cross-check, the regex scanner's TLS mode and report, the app's command line and the demo recorder.
No scanner, network or browser is needed. Run: python3 tests/test_tools.py"""
import io
import json
import ssl
import sys
import tempfile
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import cryptoscan  # noqa: E402
from app import __main__ as app_main  # noqa: E402
from crosscheck import cryptoapi_bench as cab  # noqa: E402
from harness import readme, run  # noqa: E402


def quiet(fn, *a, **kw):
    buf = io.StringIO()
    with redirect_stdout(buf), redirect_stderr(io.StringIO()):
        out = fn(*a, **kw)
    return out, buf.getvalue()


def exits(fn, *a):
    try:
        quiet(fn, *a)
    except SystemExit as e:
        return e.code
    raise AssertionError(f"{fn.__name__} did not exit")


def score(f1, cats=None, cbom=None, cases=()):
    return {"overall": {"precision": f1, "recall": f1, "f1": f1}, "categories": cats or {}, "cases": list(cases),
            **({"cbom": cbom} if cbom else {})}


def test_cells():
    for pct in (run.pct, readme.pct):
        assert pct(None) == "—" and pct(0) == "0%" and pct(0.456) == "46%" and pct(1) == "100%"
    assert run.cbom_cell(None) == "—" and run.cbom_cell({"valid": True}) == "✅"
    assert run.cbom_cell({"valid": False, "errors": 3}) == "❌ 3 errors"


def test_leaderboard():
    manifest = {"language": "python", "corpus_sha256": "ab" * 32, "cases": 2, "assets": 3, "timestamp": "T",
                "scanners": {"low": "1", "high": "2", "nope": "no python support"}}
    md = run.leaderboard([("low", "1", score(0.25, {"direct": {"recall": 0.5}, "negative": {"fp": 2}})),
                          ("high", "2", score(None, cbom={"valid": True}))], manifest)
    rows = [r for r in md.splitlines() if r.startswith("| ")]
    assert md.startswith("# Leaderboard: Python\n") and "Corpus `abababababab` · 2 cases, 3 labelled assets · run T" in md
    assert rows[1].startswith("| low | 1 | 25% | 25% | 25% | 50% | — | — | — | 2 | — |")  # sorted by F1, a missing F1 last
    assert rows[2] == "| high | 2 | — | — | — | — | — | — | — | 0 | ✅ |"
    assert rows[3].startswith("| nope | no python support |")
    assert len({r.count("|") for r in rows}) == 1, "every row has as many cells as the header"


def test_run_scanner():
    assert run.run_scanner("cbomkit", "go", []) == ("cbomkit", "no go support", None)
    fake = mock.Mock(NAME="fake", VERSION="not installed", LANGS=("python",))
    with mock.patch.dict(run.ADAPTERS, {"fake": fake}), mock.patch.dict(run.LOCKS, {"fake": mock.MagicMock()}):
        assert run.run_scanner("fake", "python", []) == ("fake", "not installed", None)
        fake.VERSION, fake.LAST_CBOM = "9", {"bomFormat": "CycloneDX"}
        fake.scan.return_value = [{"file": "b.py", "line": 2, "family": "MD5"}, {"file": "a.py", "line": 9, "family": "AES"}]
        with mock.patch.object(run, "score", return_value={"overall": {}}) as sc, \
             mock.patch.object(run, "validate_cbom", return_value={"valid": True}):
            name, version, res = quiet(run.run_scanner, "fake", "python", ["the cases"])[0]
        found = sc.call_args.args[0]
        assert (name, version) == ("fake", "9") and [f["file"] for f in found] == ["python/a.py", "python/b.py"]
        assert sc.call_args.args[1] == ["the cases"] and res["score"]["cbom"] == {"valid": True} and res["findings"] == found


def test_run_lang():
    """A real run of the regex baseline into a scratch results/ reproduces the committed result."""
    with tempfile.TemporaryDirectory() as t, mock.patch.object(run, "RESULTS", Path(t)):
        out = quiet(run.run_lang, "python", ["regex-baseline"])[1]
        d = Path(t) / "python"
        fresh = json.loads((d / "regex-baseline.json").read_text())
        manifest = json.loads((d / "manifest.json").read_text())
        board = (d / "leaderboard.md").read_text()
    stored = json.loads((ROOT / "results" / "python" / "regex-baseline.json").read_text())
    assert fresh["score"] == stored["score"] and fresh["findings"] == stored["findings"]
    assert manifest["scanners"]["regex-baseline"] == "repo" and manifest["scanners"]["torvon"] == "no python support"
    assert "semgrep: no stored result for this corpus; rerun it" in out  # nothing stored in the scratch folder
    assert "| regex baseline" not in board and "| regex-baseline | repo |" in board


def test_run_main():
    seen = []
    with mock.patch.object(run, "run_lang", side_effect=lambda lang, sc: seen.append((lang, sc))):
        run.main(["--lang", "go", "--scanners", "cipherscope"])
        assert seen == [("go", ["cipherscope"])]
        seen.clear()
        run.main(["--lang", "all"])
        assert sorted(lang for lang, _ in seen) == ["c", "go", "java", "python"] and seen[0][1] == list(run.ADAPTERS)
    assert exits(run.main, ["--scanners", "nope"]) == 2


def test_readme_helpers():
    assert [readme.java_lib(c) for c in ("d43_tink_ml_dsa", "a05_bc_fully_qualified", "d30_spring_bcrypt",
                                         "d31_jjwt_hs256", "d01_aes_gcm")] == ["Tink", "Bouncy Castle", "Spring + JWT",
                                                                               "Spring + JWT", "JCA"]
    cases = [{"case": "d01", "tp": 2, "fn": 1}, {"case": "d02", "tp": 0, "fn": 4}, {"case": "n01", "tp": 0, "fn": 0}]
    assert readme.frac(cases, lambda c: c.startswith("d")) == "2/7" and readme.frac(cases, lambda c: False) == "0/0"
    assert readme.name("codeql", "java") == ("CodeQL + Java crypto inventory slices", "2.27.7")
    assert readme.name("cipherscope", "c") == ("cipherscope", "0.3.0")
    s = "intro\n\nmarker\n\n| old |\n|---|\n| row |\n\nafter\n"
    assert readme.replace_table(s, "marker", "| new |") == "intro\n\nmarker\n\n| new |\n\nafter\n"


def test_readme_tables():
    rs = readme.runs("java")
    f1 = [s["overall"]["f1"] or 0 for _, s in rs]
    assert rs and f1 == sorted(f1, reverse=True) and "manifest" not in {n for n, _ in rs}
    t = readme.table("java").splitlines()
    assert t[0].endswith("| JCA | Bouncy Castle | Spring + JWT | Tink |") and len(t) == 2 + len(rs) + 0
    assert len({r.count("|") for r in t}) == 1
    c = readme.table("c").splitlines()
    assert c[-1].startswith("| Torvon | 0.1.2 | no C support |") and len({r.count("|") for r in c}) == 1
    lib = readme.lib_table("python", readme.PY_LIBS).splitlines()
    assert lib[2].startswith("| pyca/cryptography | ") and len(lib) == 2 + len(readme.PY_LIBS)
    n_cases = len(json.loads((ROOT / "labels" / "go.json").read_text())["cases"])
    assert readme.counts("go").startswith(f"{n_cases} cases, ")
    summary = readme.summary().splitlines()
    assert summary[0].startswith("| Scanner | Python | Java | Go | C | CryptoAPI-Bench (") and summary[1].startswith("|---|")
    assert all(r.count("**") >= 2 for r in summary[2:3]) and len(summary) == 2 + len(readme.NAMES)


def test_readme_in_sync():
    """README.md is what harness.readme generates from results/: regenerating it changes nothing."""
    s = (ROOT / "README.md").read_text()
    assert readme.update(s) == s, "README.md is out of date with results/: run python3 -m harness.readme"


def xlsx(path, rows):
    strings = sorted({v for r in rows for v in r.values()})
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    cells = lambda i, r: "".join(f'<c r="{k}{i}" t="s"><v>{strings.index(v)}</v></c>' for k, v in r.items())
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/sharedStrings.xml", f"<sst {ns}>" + "".join(f"<si><t>{s}</t></si>" for s in strings) + "</sst>")
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>"
                   + "".join(f'<row r="{i}">{cells(i, r)}</row>' for i, r in enumerate(rows, 1))
                   + '<row r="99"><c r="A99"/></row></sheetData></worksheet>')


def test_crosscheck():
    with tempfile.TemporaryDirectory() as t:
        cabdir = Path(t)
        bench = cabdir / "src" / "main" / "java" / "org" / "cryptoapi" / "bench"
        for f in ("BrokenHashABICase1.java", "Helper.java", "EcbCase.java", "Safe.java", "PathCase.java"):
            (bench / "g").mkdir(parents=True, exist_ok=True)
            (bench / "g" / f).write_text("")
        xlsx(cabdir / "CryptoAPI-Bench_details.xlsx", [
            {"B": "Files", "C": "Code", "D": "Vulnerable", "E": "Kind"},
            {"B": "BrokenHashABICase1 Helper.java", "C": "16.2.1", "D": "1", "E": "MD5"},
            {"B": "EcbCase", "C": "11.1.1", "D": "1", "E": "AES/ECB"},
            {"B": "Safe", "C": "16.1.2", "D": "0", "E": "SHA-256"},       # secure case: skipped
            {"B": "PathCase", "C": "16.5.1", "D": "1", "E": "MD5"},       # path-sensitive section: skipped
            {"B": "Other", "C": "21.1.1", "D": "1", "E": "x"}])            # not an algorithm-choice group
        rows = list(cab.sheet_rows(cabdir / "CryptoAPI-Bench_details.xlsx"))
        assert rows[1] == {"B": "BrokenHashABICase1 Helper.java", "C": "16.2.1", "D": "1", "E": "MD5"} and rows[-1] == {}
        with mock.patch.object(cab, "CAB", cabdir), mock.patch.object(cab, "BENCH", bench):
            cases = cab.load_cases()
    assert [(c["id"], c["group"], c["section"], c["ours"], c["family"], [f.name for f in c["files"]]) for c in cases] == [
        ("BrokenHashABICase1", "broken hash", "interprocedural (2 methods)", "wrapper", "MD5",
         ["BrokenHashABICase1.java", "Helper.java"]),
        ("EcbCase", "ECB mode", "basic", "direct", "AES", ["EcbCase.java"])]
    md = cab.report(cases, {"a": {"version": "1", "hits": ["EcbCase"]}, "b": {"version": "2", "hits": ["EcbCase", "BrokenHashABICase1"]}})
    assert "2 algorithm-choice cases" in md and "Versions: b 2, a 1." in md
    assert "| section | cases | b | a |" in md and "| basic | 1 | 1/1 | 1/1 |" in md and "| **all** | 2 | **2/2** | **1/2** |" in md
    assert "| broken hash | 1 | 1/1 | 0/1 |" in md and "| broken MAC |" not in md  # groups with no cases are left out


def test_crosscheck_main():
    cases = [{"id": "EcbCase", "group": "ECB mode", "section": "basic", "ours": "direct", "family": "AES", "files": []},
             {"id": "HashCase", "group": "broken hash", "section": "basic", "ours": "direct", "family": "MD5", "files": []}]
    with tempfile.TemporaryDirectory() as t:
        src = Path(t) / "Helper.java"
        src.write_text("class Helper {}")
        cases[1]["files"] = [src]
        def scan(corpus, lang):
            assert lang == "java" and (corpus / "HashCase" / "Helper.java").exists()  # one folder per case
            return [{"file": "EcbCase/E.java", "family": "AES/ECB/PKCS5Padding"}, {"file": "HashCase/H.java", "family": "SHA-256"}]
        fake = mock.Mock(VERSION="7", scan=scan)
        absent = mock.Mock(VERSION="not installed")
        out = Path(t) / "out"
        with mock.patch.object(cab, "load_cases", return_value=cases), mock.patch.object(cab, "OUT", out), \
             mock.patch.object(cab, "ADAPTERS", {"fake": fake, "absent": absent}):
            log = quiet(cab.main)[1]
        res = json.loads((out / "cryptoapi-bench.json").read_text())
        assert res["scanners"] == {"fake": {"version": "7", "hits": ["EcbCase"]}} and "fake: 1/2" in log
        assert all("files" not in c for c in res["cases"]) and not absent.scan.called
        assert (out / "cryptoapi-bench.md").read_text().startswith("# Cross-check: CryptoAPI-Bench")


class FakeTLS:
    """Stands in for the socket, the SSL context and the wrapped socket at once."""
    def __init__(self, proto="TLSv1.3", cipher="TLS_AES_128_GCM_SHA256", days=200, error=None):
        self.proto, self.suite, self.error = proto, cipher, error
        self.expires = (datetime.now(timezone.utc) + timedelta(days=days, hours=1)).strftime("%b %d %H:%M:%S %Y GMT")
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def wrap_socket(self, sock, server_hostname):
        if self.error:
            raise self.error
        return self
    def getpeercert(self): return {"notAfter": self.expires}
    def cipher(self): return self.suite, self.proto, 128


def tls(target, **kw):
    fake = FakeTLS(**kw)
    with mock.patch.object(cryptoscan.socket, "create_connection", return_value=fake) as conn, \
         mock.patch.object(cryptoscan.ssl, "create_default_context", return_value=fake):
        out = cryptoscan.scan_tls(target)
    return out, conn.call_args.args[0]


def test_scan_tls():
    f, addr = tls("example.test")
    assert addr == ("example.test", 443) and [x["rule"] for x in f] == ["inventory", "pqc-kex"]
    assert f[0]["location"] == "example.test:443" and f[0]["evidence"].startswith("TLSv1.3 TLS_AES_128_GCM_SHA256 128b")
    f, addr = tls("old.test:8443", proto="TLSv1", days=3)
    assert addr == ("old.test", 8443) and {x["rule"]: x["severity"] for x in f} == \
        {"inventory": "INFO", "old-tls": "HIGH", "cert-expiry": "HIGH", "pqc-kex": "pqc"}
    f, _ = tls("soon.test", days=20, cipher="X25519MLKEM768_AES")
    assert [(x["rule"], x["severity"]) for x in f] == [("inventory", "INFO"), ("cert-expiry", "MEDIUM")]
    bad = ssl.SSLCertVerificationError("bad")
    bad.verify_message = "self-signed certificate"
    f, _ = tls("self.test", error=bad)
    assert f == [{"location": "self.test:443", "rule": "cert-invalid", "severity": "HIGH",
                  "message": "self-signed certificate", "evidence": ""}]
    with mock.patch.object(cryptoscan.socket, "create_connection", side_effect=OSError("refused")):
        assert cryptoscan.scan_tls("down.test")[0]["rule"] == "unreachable"


def test_cryptoscan_report_and_main():
    fs = [{"severity": "INFO", "rule": "inventory", "location": "h:443", "message": "TLS endpoint", "evidence": "TLSv1.3"},
          {"severity": "HIGH", "rule": "md5", "location": "a.py:2", "message": "MD5", "evidence": ""}]
    text = quiet(cryptoscan.report, fs, False)[1].splitlines()
    assert text[0].startswith("[HIGH  ] md5") and text[1].startswith("[INFO  ] inventory") and text[2].strip() == "TLSv1.3"
    assert text[-1] == "HIGH=1  MEDIUM=0  pqc=0  INFO=1"
    assert json.loads(quiet(cryptoscan.report, fs, True)[1]) == fs
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "a.py").write_text("import hashlib\nhashlib.md5(b'')\n")
        assert quiet(cryptoscan.main, ["code", d, "--json"])[0] == 1  # a HIGH finding fails the run
        (Path(d) / "a.py").write_text("x = 1\n")
        assert quiet(cryptoscan.main, ["code", d])[0] == 0
    with mock.patch.object(cryptoscan, "scan_tls", return_value=[fs[0]]) as st:
        assert quiet(cryptoscan.main, ["tls", "a.test", "b.test:8443"])[0] == 0
        assert [c.args[0] for c in st.call_args_list] == ["a.test", "b.test:8443"]
    assert exits(cryptoscan.main, []) == 2


def test_app_main():
    with mock.patch.object(app_main.ThreadingHTTPServer, "serve_forever", side_effect=KeyboardInterrupt), \
         mock.patch.object(app_main.threading, "Timer") as timer:
        with tempfile.NamedTemporaryFile(suffix=".jsonl") as h:
            out = quiet(app_main.main, ["--port", "0", "--no-browser", "--gate-history", h.name])[1]
            assert app_main.GATE_HISTORY == [str(Path(h.name).resolve())] and "groundtruth-pqc app: http://127.0.0.1:" in out
        assert not timer.called
        import socket
        with socket.socket() as taken:
            taken.bind(("127.0.0.1", 0))
            taken.listen()
            port = taken.getsockname()[1]
            out = quiet(app_main.main, ["--port", str(port)])[1]
        assert f"port {port} is in use, so using " in out and timer.call_args.args[1] is app_main.webbrowser.open
    assert exits(app_main.main, ["--gate-history", "/no/such/file"]) == 2
    app_main.GATE_HISTORY.clear()


def test_record_demo():
    try:
        from app import record_demo as rd
    except ImportError:
        print("  skipped the demo recorder: Pillow is not installed")
        return
    from PIL import Image
    assert rd.font(12) is not None
    img = rd.caption(Image.new("RGB", rd.SIZE, "white"), "1  hello")
    assert img.size == (rd.OUT_W, round(rd.SIZE[1] * rd.OUT_W / rd.SIZE[0]))
    assert img.getpixel((5, img.height - 5))[2] < 60 and img.getpixel((5, 5)) == (255, 255, 255)  # dark caption band at the foot
    tiles = [Image.new("RGB", img.size, c) for c in ("red", "green", "blue", "white")]
    g = rd.grid(tiles)
    assert g.size == img.size and g.getpixel((5, 5)) == (255, 0, 0)                 # first scene top left
    assert g.getpixel((img.width - 5, img.height - 5)) == (1, 30, 65)                # unused cell stays navy
    assert g.getpixel((5, img.height // 2 + 10)) == (255, 255, 255)                  # fourth scene starts row two
    calls = []
    def shot(chrome, tmp, name, frag, height):
        calls.append((name, frag, height))
        return Image.new("RGB", (rd.SIZE[0], height), "red" if "tall" in name else "blue")
    with mock.patch.object(rd, "shot", side_effect=shot):
        shots = rd.capture("chrome", Path("/tmp"))
    assert len(shots) == len(rd.SCENES) and len(calls) == len(rd.SCENES) + sum(len(s) == 3 for s in rd.SCENES)
    scrolled = next(i for i, s in enumerate(rd.SCENES) if len(s) == 3)
    assert shots[scrolled].getpixel((rd.SIDEBAR + 5, rd.TOPBAR + 5)) == (255, 0, 0)  # the lower part pasted under the chrome
    assert shots[scrolled].getpixel((5, 5)) == (0, 0, 255)                          # sidebar and top bar kept
    with tempfile.TemporaryDirectory() as t, mock.patch.object(rd.subprocess, "run") as sp:
        Image.new("RGBA", (4, 4)).save(Path(t) / "x.png")
        assert rd.shot("chrome", Path(t), "x", "#/board/c", 900).mode == "RGB"
        argv = sp.call_args.args[0]
        assert argv[0] == "chrome" and "--headless=new" in argv and f"--window-size={rd.SIZE[0]},900" in argv
        assert argv[-1] == rd.URL + "#/board/c" and f"--screenshot={Path(t) / 'x.png'}" in argv
        assert "--blink-settings=preferredColorScheme=1" in argv  # the light theme, whatever the machine uses
    with mock.patch.object(rd, "CHROME", [None, "/no/chrome"]):
        assert exits(rd.main) == "needs Google Chrome or Chromium"


def main():
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for t in tests:
        t()
    print(f"ok, {len(tests)} checks")


if __name__ == "__main__":
    main()
