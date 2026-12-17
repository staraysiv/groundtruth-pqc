import os

from vault import Vault

vault = Vault(os.urandom(32))
token = vault.seal(b"api key")
