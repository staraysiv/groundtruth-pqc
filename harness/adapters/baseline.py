"""Adapter for the naive regex baseline (cryptoscan.py in the repo root)."""
import os

import cryptoscan

NAME = "regex-baseline"
VERSION = "repo"


def scan(corpus_root, lang=None):
    """Return findings as {'file', 'line', 'family'} with paths relative to corpus_root."""
    findings = []
    for f in cryptoscan.scan_code(str(corpus_root)):
        path, _, line = f["location"].rpartition(":")
        rule = next(rx for rid, _, rx, _ in cryptoscan.COMPILED if rid == f["rule"])
        with open(path, encoding="utf-8") as fh:
            text = fh.read().splitlines()[int(line) - 1]
        m = rule.search(text)
        findings.append({"file": os.path.relpath(path, corpus_root), "line": int(line),
                         "family": m.group(0) if m else f["rule"], "raw_rule": f["rule"]})
    return findings
