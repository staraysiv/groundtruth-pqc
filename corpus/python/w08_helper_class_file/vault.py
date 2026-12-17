import os

from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305


class Vault:
    def __init__(self, key: bytes):
        self._aead = ChaCha20Poly1305(key)

    def seal(self, data: bytes) -> bytes:
        nonce = os.urandom(12)
        return nonce + self._aead.encrypt(nonce, data, None)
