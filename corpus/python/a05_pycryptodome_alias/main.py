from Crypto.Cipher import DES3 as LegacyCipher


def legacy_cipher(key: bytes):
    return LegacyCipher.new(key, LegacyCipher.MODE_CBC)
