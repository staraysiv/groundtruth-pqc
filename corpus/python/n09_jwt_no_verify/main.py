import jwt


def peek(token: str) -> dict:
    return jwt.decode(token, options={"verify_signature": False})
