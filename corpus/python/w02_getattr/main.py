import hashlib


def fingerprint(data: bytes) -> str:
    return getattr(hashlib, "sha1")(data).hexdigest()
