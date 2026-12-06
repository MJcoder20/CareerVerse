
import logging

from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address


logger = logging.getLogger(__name__)


def get_client_ip(request: Request) -> str:
    client_ip = request.headers.get("cf-connecting-ip")

    if client_ip:
        logger.info("CF-Connecting-IP header is present")
        return client_ip.strip()

    logger.info(
        "CF-Connecting-IP header is missing; using remote address fallback"
    )
    return get_remote_address(request)


limiter = Limiter(
    key_func=get_client_ip,
    default_limits=[],
)
