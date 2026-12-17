from Crypto.Cipher import Blowfish
from Crypto.Random import get_random_bytes

cipher = Blowfish.new(get_random_bytes(16), Blowfish.MODE_CBC)
