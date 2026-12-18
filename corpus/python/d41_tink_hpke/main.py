import tink
from tink import hybrid

hybrid.register()
private_handle = tink.new_keyset_handle(
    hybrid.hybrid_key_templates.DHKEM_X25519_HKDF_SHA256_HKDF_SHA256_AES_256_GCM
)
encrypt = private_handle.public_keyset_handle().primitive(hybrid.HybridEncrypt)
print(len(encrypt.encrypt(b"backup key", b"")))
