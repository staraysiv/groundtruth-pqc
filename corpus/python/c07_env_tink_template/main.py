import os

import tink
from tink import aead

TEMPLATE = os.environ.get("TINK_AEAD_TEMPLATE", "AES128_GCM")

aead.register()
handle = tink.new_keyset_handle(getattr(aead.aead_key_templates, TEMPLATE))
print(len(handle.primitive(aead.Aead).encrypt(b"payload", b"")))
