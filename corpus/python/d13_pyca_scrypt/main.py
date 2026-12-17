import os

from cryptography.hazmat.primitives.kdf.scrypt import Scrypt


def derive(password: bytes) -> bytes:
    kdf = Scrypt(salt=os.urandom(16), length=32, n=2**14, r=8, p=1)
    return kdf.derive(password)
