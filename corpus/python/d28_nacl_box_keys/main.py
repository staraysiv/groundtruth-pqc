from nacl.public import Box, PrivateKey

alice = PrivateKey.generate()
bob = PrivateKey.generate().public_key
box = Box(alice, bob)
