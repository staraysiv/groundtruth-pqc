import ssl

context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.set_ecdh_curve("prime256v1")
