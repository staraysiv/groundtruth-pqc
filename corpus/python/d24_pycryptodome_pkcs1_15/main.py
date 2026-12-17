from Crypto.Hash import SHA256
from Crypto.Signature import pkcs1_15


def sign(key, message: bytes) -> bytes:
    digest = SHA256.new(message)
    return pkcs1_15.new(key).sign(digest)
