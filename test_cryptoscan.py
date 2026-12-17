import os, tempfile
from cryptoscan import scan_code

SAMPLE = '''
import hashlib, ssl, requests
from Crypto.Cipher import AES
h = hashlib.md5(b"x")
c = AES.new(k, AES.MODE_ECB)
requests.get(url, verify=False)
key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
ctx = ssl.SSLContext(ssl.PROTOCOL_TLSv1)
sig = ECDSA(SHA256())
ok = hashlib.sha256(b"fine")
'''

with tempfile.TemporaryDirectory() as d:
    with open(os.path.join(d, "app.py"), "w") as f:
        f.write(SAMPLE)
    os.makedirs(os.path.join(d, "node_modules"))
    with open(os.path.join(d, "node_modules", "x.js"), "w") as f:
        f.write("md5()")  # must be skipped
    rules = {f["rule"] for f in scan_code(d)}
    locs = {f["location"] for f in scan_code(d)}

expected = {"md5", "ecb", "no-verify", "weak-rsa", "old-tls", "ecc"}
assert expected <= rules, expected - rules
assert not any("node_modules" in l for l in locs)
assert not any(l.endswith(":11") for l in locs), "sha256 line flagged"
print("ok", sorted(rules))
