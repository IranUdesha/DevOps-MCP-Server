"""Starlette middleware for API key authentication."""
from typing import Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.types import ASGIApp

from src.utils.logger import get_logger

logger = get_logger(__name__)


class APIKeyMiddleware(BaseHTTPMiddleware):
    """Reject requests that don't carry a valid X-API-Key header."""

    EXEMPT_PATHS = {"/health", "/healthz"}

    def __init__(self, app: ASGIApp, api_key: str) -> None:
        super().__init__(app)
        self.api_key = api_key

    async def dispatch(
        self, request: Request, call_next: Callable
    ) -> Response:
        if request.url.path in self.EXEMPT_PATHS:
            return await call_next(request)

        provided_key = request.headers.get("X-API-Key", "")
        if not provided_key or provided_key != self.api_key:
            client = request.client.host if request.client else "unknown"
            logger.warning("Rejected request from %s — invalid API key", client)
            return JSONResponse(
                {
                    "error": "Unauthorized",
                    "detail": "Invalid or missing X-API-Key header",
                },
                status_code=401,
            )
        return await call_next(request)
