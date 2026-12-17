from Crypto.Hash import MD5


def etag(body: bytes) -> str:
    return MD5.new(body).hexdigest()
