from Crypto.PublicKey import RSA

key = RSA.generate(2048)
public_pem = key.publickey().export_key()
