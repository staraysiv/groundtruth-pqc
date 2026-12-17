import os

from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

aead = ChaCha20Poly1305(os.urandom(32))
sealed = aead.encrypt(os.urandom(12), b"ledger entry", None)
