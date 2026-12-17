from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

cipher = AES.new(get_random_bytes(32), AES.MODE_GCM)
ciphertext, tag = cipher.encrypt_and_digest(b"ledger entry")
