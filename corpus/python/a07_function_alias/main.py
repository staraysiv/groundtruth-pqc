import hashlib

checksum = hashlib.sha1


def record_id(data: bytes) -> str:
    return checksum(data).hexdigest()
