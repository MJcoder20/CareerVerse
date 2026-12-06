
import logging
from types import MethodType

from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address


logger = logging.getLogger(__name__)


def get_client_ip(request: Request) -> str:
    client_ip = request.headers.get("cf-connecting-ip")

    if client_ip:
        logger.info(
            "RATE LIMIT DIAGNOSTIC: get_client_ip called; "
            "CF-Connecting-IP present"
        )
        return client_ip.strip()

    logger.info(
        "RATE LIMIT DIAGNOSTIC: get_client_ip called; "
        "CF-Connecting-IP missing; using remote address"
    )
    return get_remote_address(request)


limiter = Limiter(
    key_func=get_client_ip,
    default_limits=[],
)


_original_check_request_limit = limiter._check_request_limit


def _diagnostic_check_request_limit(
    self,
    request,
    endpoint_func,
    in_middleware,
):
    logger.info(
        "RATE LIMIT DIAGNOSTIC: _check_request_limit entered; "
        "endpoint=%s; in_middleware=%s",
        getattr(endpoint_func, "__name__", str(endpoint_func)),
        in_middleware,
    )

    return _original_check_request_limit(
        request,
        endpoint_func,
        in_middleware,
    )


limiter._check_request_limit = MethodType(
    _diagnostic_check_request_limit,
    limiter,
)
