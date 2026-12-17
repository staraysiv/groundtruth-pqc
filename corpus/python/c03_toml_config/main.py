import hashlib
import tomllib
from pathlib import Path

config = tomllib.loads((Path(__file__).parent / "config.toml").read_text())


def fingerprint(data: bytes) -> str:
    return hashlib.new(config["integrity"]["digest"], data).hexdigest()
