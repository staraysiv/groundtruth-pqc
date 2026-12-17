import os

from cryptography.hazmat.decrepit.ciphers import algorithms

legacy_cipher = algorithms.TripleDES(os.urandom(24))
