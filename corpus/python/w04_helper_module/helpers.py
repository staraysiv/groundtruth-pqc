import hashlib


def make_digest(data: bytes, algorithm: str) -> str:
    return hashlib.new(algorithm, data).hexdigest()
