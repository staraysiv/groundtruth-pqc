import jwt


def issue(user: str, secret: str) -> str:
    return jwt.encode({"sub": user}, secret, algorithm="HS256")
