from Crypto.Cipher import ChaCha20_Poly1305
from Crypto.Random import get_random_bytes

cipher = ChaCha20_Poly1305.new(key=get_random_bytes(32))
ciphertext, tag = cipher.encrypt_and_digest(b"ledger entry")
