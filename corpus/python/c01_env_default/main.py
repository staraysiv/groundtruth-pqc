import hashlib
import os

HASH_ALGORITHM = os.environ.get("APP_HASH", "sha1")


def digest(data: bytes) -> str:
    return hashlib.new(HASH_ALGORITHM, data).hexdigest()
