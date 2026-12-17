import functools
import hashlib

fingerprint = functools.partial(hashlib.new, "sha1")


def record_id(data: bytes) -> str:
    return fingerprint(data).hexdigest()
