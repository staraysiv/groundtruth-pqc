import hashlib as h


def checksum(data: bytes) -> str:
    return h.md5(data).hexdigest()
