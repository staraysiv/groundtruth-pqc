from jose import jwt


def issue(user: str, private_key) -> str:
    return jwt.encode({"sub": user}, private_key, algorithm="ES256")
