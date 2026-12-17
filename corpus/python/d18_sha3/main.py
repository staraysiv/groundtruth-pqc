import hashlib


def fingerprint(data: bytes) -> str:
    return hashlib.sha3_256(data).hexdigest()
