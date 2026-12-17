import os

import jwt

TOKEN_ALG = os.getenv("TOKEN_ALG", "ES256")


def issue(user: str, private_key) -> str:
    return jwt.encode({"sub": user}, private_key, algorithm=TOKEN_ALG)
