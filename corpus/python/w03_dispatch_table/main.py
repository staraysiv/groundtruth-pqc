import hashlib

HASHERS = {
    "legacy": hashlib.md5,
    "modern": hashlib.sha256,
}


def digest(data: bytes, profile: str) -> str:
    return HASHERS[profile](data).hexdigest()
