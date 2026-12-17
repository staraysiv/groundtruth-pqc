import hashlib


def checksum(data: bytes) -> str:
    return hashlib.new("md5", data).hexdigest()
