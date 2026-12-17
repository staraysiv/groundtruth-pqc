import hashlib


class Hasher:
    def __init__(self, algorithm: str):
        self.algorithm = algorithm

    def digest(self, data: bytes) -> str:
        return hashlib.new(self.algorithm, data).hexdigest()


etag = Hasher("md5").digest(b"body")
