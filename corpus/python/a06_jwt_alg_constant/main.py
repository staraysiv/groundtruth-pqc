import jwt

TOKEN_ALG = "HS512"


def issue(user: str, secret: str) -> str:
    return jwt.encode({"sub": user}, secret, algorithm=TOKEN_ALG)
