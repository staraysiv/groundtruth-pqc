import signing

key = signing.new_key()
print(signing.sign(key, b"invoice 42").hex())
