import base64
import binascii

aes_payload = base64.b64encode(b"not encrypted")
rsa_fingerprint = binascii.hexlify(b"not a key")
