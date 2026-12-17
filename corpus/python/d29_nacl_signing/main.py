from nacl.signing import SigningKey

signing_key = SigningKey.generate()
signed = signing_key.sign(b"release manifest")
