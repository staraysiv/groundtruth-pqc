import tink
from tink import aead

aead.register()
handle = tink.new_keyset_handle(aead.aead_key_templates.AES256_GCM)
primitive = handle.primitive(aead.Aead)
print(len(primitive.encrypt(b"customer record", b"tenant-7")))
