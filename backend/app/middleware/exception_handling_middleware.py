"""Global exception handling middleware.

Catches every exception raised while handling a request and turns it into
``{"error": ..., "timestamp": ...}`` JSON with a matching status code.
Unexpected errors become a generic 500 so internals are never leaked.
"""

import logging
from datetime import datetime, timezone

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.exceptions import (
    BusinessException,
    ConflictException,
    NotFoundException,
    UnauthorizedException,
    ValidationException,
)

logger = logging.getLogger(__name__)


def _utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


class ExceptionHandlingMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        response_started = False

        async def send_wrapper(message: Message) -> None:
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception as exc:  # noqa: BLE001 - this is the global handler
            if response_started:
                raise
            response = self._handle_exception(exc)
            await response(scope, receive, send)

    @staticmethod
    def _handle_exception(exc: Exception) -> JSONResponse:
        message = str(exc)

        if isinstance(exc, NotFoundException):
            status_code = 404
            logger.warning("Resource not found: %s", message)
        elif isinstance(exc, ConflictException):
            status_code = 409
            logger.warning("Conflict: %s", message)
        elif isinstance(exc, UnauthorizedException):
            status_code = 401
            logger.warning("Unauthorized: %s", message)
        elif isinstance(exc, ValidationException):
            status_code = 400
            logger.warning("Validation error: %s", message)
        elif isinstance(exc, BusinessException):
            status_code = exc.status_code
            logger.warning("Business exception: %s", message)
        else:
            status_code = 500
            logger.error("Internal server error: %s", message, exc_info=exc)
            message = "An unexpected error occurred. Please try again later."

        return JSONResponse(
            status_code=status_code,
            content={"error": message, "timestamp": _utc_timestamp()},
        )
