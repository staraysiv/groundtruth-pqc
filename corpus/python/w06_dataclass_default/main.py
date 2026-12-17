from dataclasses import dataclass

import jwt


@dataclass
class TokenConfig:
    algorithm: str = "RS256"
    lifetime: int = 3600


def issue(user: str, private_key, config: TokenConfig = TokenConfig()) -> str:
    return jwt.encode({"sub": user}, private_key, algorithm=config.algorithm)
