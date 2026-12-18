import os

from cryptography.hazmat.primitives.asymmetric import ec

CURVE = getattr(ec, os.environ.get("EC_CURVE", "SECP384R1"))

private_key = ec.generate_private_key(CURVE())
print(private_key.curve.name)
