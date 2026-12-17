#!/usr/bin/env python3
"""cryptoscan: inventory crypto usage in code and on TLS endpoints.

  cryptoscan.py code <dir> [--json]          scan source tree
  cryptoscan.py tls host[:port] ... [--json] probe TLS endpoints

Exit code 1 if any HIGH finding (CI gate). Stdlib only.
"""
import argparse, json, os, re, socket, ssl, sys
from datetime import datetime, timezone

# (id, severity, regex, message). "pqc" = quantum-vulnerable: inventory for migration, not a bug today.
# ponytail: regex heuristics, swap for semgrep/AST rules if false positives hurt
RULES = [
    ("private-key", "HIGH", r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----", "Private key committed to source"),
    ("md5", "HIGH", r"\bmd5\b|MD5\(|MessageDigest\.getInstance\(\"MD5\"", "MD5 is broken"),
    ("sha1", "MEDIUM", r"\bsha-?1\b|SHA1\(|\"SHA-1\"", "SHA-1 is deprecated for signatures/integrity"),
    ("des", "HIGH", r"\b(?:3?DES|DESede|TripleDES|des-ede3?)\b", "DES/3DES is obsolete"),
    ("rc4", "HIGH", r"\b(?:RC4|ARC4|ARCFOUR)\b", "RC4 is broken"),
    ("ecb", "HIGH", r"\bECB\b|MODE_ECB", "ECB mode leaks plaintext patterns"),
    ("old-tls", "HIGH", r"\b(?:SSLv2|SSLv3|TLSv1_0|TLSv1_1|PROTOCOL_TLSv1(?:_1)?\b|TLSv1\.0|TLSv1\.1)", "Legacy SSL/TLS version"),
    ("no-verify", "HIGH", r"verify\s*=\s*False|CERT_NONE|InsecureSkipVerify:\s*true|rejectUnauthorized:\s*false", "TLS certificate verification disabled"),
    ("weak-rsa", "HIGH", r"(?:key_size|keysize|bits|modulus)\s*[=:(]\s*(?:512|768|1024)\b", "RSA key < 2048 bits"),
    ("rsa", "pqc", r"\bRSA\b|rsa\.generate|RSA_generate_key|KeyPairGenerator\.getInstance\(\"RSA\"", "RSA: quantum-vulnerable, plan ML-KEM/ML-DSA"),
    ("ecc", "pqc", r"\b(?:ECDSA|ECDH|Ed25519|X25519|secp256r1|prime256v1|P-256|P-384)\b", "ECC: quantum-vulnerable, plan ML-KEM/ML-DSA"),
    ("dh", "pqc", r"\b(?:DiffieHellman|DHE?_|dh\.generate_parameters)\b", "Finite-field DH: quantum-vulnerable"),
]
COMPILED = [(i, s, re.compile(p, re.I if i not in ("rsa", "ecb") else 0), m) for i, s, p, m in RULES]
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "__pycache__", "dist", "build", "vendor"}
MAX_BYTES = 2_000_000


def scan_code(root):
    findings = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            path = os.path.join(dirpath, name)
            try:
                if os.path.getsize(path) > MAX_BYTES:
                    continue
                with open(path, encoding="utf-8", errors="strict") as f:
                    lines = f.readlines()
            except (OSError, UnicodeDecodeError):
                continue  # binary or unreadable
            for n, line in enumerate(lines, 1):
                for rid, sev, rx, msg in COMPILED:
                    if rx.search(line):
                        findings.append({"rule": rid, "severity": sev, "location": f"{path}:{n}",
                                         "message": msg, "evidence": line.strip()[:120]})
    return findings


def scan_tls(target, timeout=5):
    host, _, port = target.partition(":")
    port = int(port or 443)
    out = {"location": f"{host}:{port}"}
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock, \
             ctx.wrap_socket(sock, server_hostname=host) as s:
            cert = s.getpeercert()
            cipher, proto, bits = s.cipher()
    except ssl.SSLCertVerificationError as e:
        return [{**out, "rule": "cert-invalid", "severity": "HIGH", "message": e.verify_message, "evidence": ""}]
    except (OSError, ssl.SSLError) as e:
        return [{**out, "rule": "unreachable", "severity": "INFO", "message": str(e), "evidence": ""}]

    expires = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notAfter"]), timezone.utc)
    days = (expires - datetime.now(timezone.utc)).days
    ev = f"{proto} {cipher} {bits}b, cert expires {expires:%Y-%m-%d} ({days}d)"
    f = [{**out, "rule": "inventory", "severity": "INFO", "message": "TLS endpoint", "evidence": ev}]
    if proto in ("SSLv3", "TLSv1", "TLSv1.1"):
        f.append({**out, "rule": "old-tls", "severity": "HIGH", "message": f"Negotiated {proto}", "evidence": ev})
    if days < 30:
        f.append({**out, "rule": "cert-expiry", "severity": "HIGH" if days < 7 else "MEDIUM",
                  "message": f"Certificate expires in {days} days", "evidence": ev})
    if not any(k in cipher for k in ("MLKEM", "KYBER")):
        # ponytail: stdlib can't see the key-exchange group; use `openssl s_client -groups` to confirm hybrid PQ
        f.append({**out, "rule": "pqc-kex", "severity": "pqc", "message": "Key exchange likely classical (ECDHE/X25519)", "evidence": ev})
    return f


def report(findings, as_json):
    if as_json:
        print(json.dumps(findings, indent=2))
        return
    order = {"HIGH": 0, "MEDIUM": 1, "pqc": 2, "INFO": 3}
    for f in sorted(findings, key=lambda f: order.get(f["severity"], 9)):
        print(f"[{f['severity']:6}] {f['rule']:12} {f['location']}  {f['message']}")
        if f["evidence"]:
            print(f"         {f['evidence']}")
    counts = {s: sum(f["severity"] == s for f in findings) for s in order}
    print("\n" + "  ".join(f"{k}={v}" for k, v in counts.items()))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="mode", required=True)
    c = sub.add_parser("code"); c.add_argument("path"); c.add_argument("--json", action="store_true")
    t = sub.add_parser("tls"); t.add_argument("targets", nargs="+"); t.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    findings = scan_code(a.path) if a.mode == "code" else [x for tg in a.targets for x in scan_tls(tg)]
    report(findings, a.json)
    return 1 if any(f["severity"] == "HIGH" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
