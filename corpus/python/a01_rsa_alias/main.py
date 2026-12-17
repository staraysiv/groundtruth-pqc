from cryptography.hazmat.primitives.asymmetric import rsa as keyalg

private_key = keyalg.generate_private_key(public_exponent=65537, key_size=3072)
