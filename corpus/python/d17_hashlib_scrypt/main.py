import hashlib
import os


def derive(password: bytes) -> bytes:
    return hashlib.scrypt(password, salt=os.urandom(16), n=2**14, r=8, p=1)
