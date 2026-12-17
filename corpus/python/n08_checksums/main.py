import zlib


def checksum(data: bytes) -> int:
    return zlib.crc32(data) ^ zlib.adler32(data)
