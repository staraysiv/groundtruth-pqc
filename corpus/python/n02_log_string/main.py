import logging

logger = logging.getLogger(__name__)


def announce() -> None:
    logger.info("Support for ECDSA, SHA1 and 3DES was removed in v3.")
