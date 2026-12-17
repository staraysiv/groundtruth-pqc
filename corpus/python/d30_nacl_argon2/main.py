import os

from nacl import pwhash


def derive(password: bytes) -> bytes:
    return pwhash.argon2id.kdf(32, password, os.urandom(pwhash.argon2id.SALTBYTES))
