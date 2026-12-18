import tink
from tink import signature

signature.register()
handle = tink.new_keyset_handle(signature.signature_key_templates.ED25519)
signer = handle.primitive(signature.PublicKeySign)
print(len(signer.sign(b"audit record")))
