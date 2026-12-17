import random
import uuid
import zlib


def request_id() -> str:
    return str(uuid.uuid4())


def crc(data: bytes) -> int:
    return zlib.crc32(data)


def jitter() -> float:
    return random.random()
