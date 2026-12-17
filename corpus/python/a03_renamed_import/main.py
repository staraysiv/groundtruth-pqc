from hashlib import sha1 as fingerprint


def file_id(data: bytes) -> str:
    return fingerprint(data).hexdigest()
