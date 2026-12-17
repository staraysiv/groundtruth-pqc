import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

cipher = AESGCM(os.urandom(32))
