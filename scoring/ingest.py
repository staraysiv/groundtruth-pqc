"""Reading a scanner's output: CycloneDX CBOM, SARIF, or groundtruth's own result JSON, from any OS's paths.
Shared by the app (uploads) and the CI gate (python3 -m scoring.gate). Input is untrusted: nothing here raises
anything but ValueError, with a message written for the person who supplied the file."""
import json

from scoring.score import normalize_family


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


def _findings_from_results(doc):
    """groundtruth's own result files (results/<lang>/<scanner>.json): findings already as file, line, family."""
    out = []
    for f in map(_d, _l(doc.get("findings"))):
        loc, line = _s(f.get("file")), _line(f.get("line"))
        if loc and line:
            out.append((loc, line, _s(f.get("family"))))
    return out


def _to_corpus_path(path, lang_hint, ids):
    """Map whatever path a scanner reported (absolute, relative, file:// URI) to '<lang>/<case>/<file>'.
    ids: {lang: set of case ids}."""
    parts = [p for p in path.removeprefix("file://").replace("\\", "/").split("/") if p not in ("", ".")]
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



def read(data):
    """Bytes of one file -> (document, format name, [(path, line, family)])."""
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
    elif "findings" in doc and "scanner" in doc:
        kind, raw = "groundtruth result", _findings_from_results(doc)
    else:
        raise ValueError("this JSON isn't a CycloneDX CBOM (no \"bomFormat\": \"CycloneDX\") or a SARIF log (no \"runs\")")
    if not raw:
        raise ValueError(f"this {kind} has no findings with a file and line to score")
    return doc, kind, raw


def place(raw, lang_hint, cases):
    """Assign findings to languages and corpus paths. cases: {lang: [case]}. -> ({lang: [finding]}, findings left out)."""
    ids = {lang: {c["id"] for c in cs} for lang, cs in cases.items()}
    if lang_hint == "auto":  # a bare case id like n01_comment exists in every language: let the majority decide
        votes = {}
        for p, _, _ in raw:
            lang, _ = _to_corpus_path(p, "auto", ids)
            if lang:
                votes[lang] = votes.get(lang, 0) + 1
        lang_hint = max(votes, key=votes.get) if votes else "auto"
    by_lang, unplaced = {}, 0
    for p, line, fam in raw:
        lang, rel = _to_corpus_path(p, lang_hint, ids)
        if lang is None:
            unplaced += 1
            continue
        by_lang.setdefault(lang, []).append({"file": rel, "line": line, "family": fam})
    if not by_lang:
        raise ValueError(f"none of the {len(raw)} findings point into a test case; run the scanner on the corpus/ folder "
                         "(or corpus/<language>/) so its paths name the case folders")
    return by_lang, unplaced
