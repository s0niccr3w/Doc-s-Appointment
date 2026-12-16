"""Bearer-token authentication and role-based authorization.

* ``get_current_principal`` - validates the ``Authorization: Bearer`` header
  (401 with an empty body when missing or invalid).
* ``authorize(*roles)``     - additionally requires one of the given roles
  (403 with an empty body otherwise). Attach it to a router to protect every
  endpoint in it.
* ``get_current_user_id``   - the authenticated user's id from the token.
"""

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from starlette.responses import Response

from app.core.config import get_settings
from app.helpers.jwt_helper import CLAIM_ROLE, CLAIM_USER_ID, JwtHelper

bearer_scheme = HTTPBearer(auto_error=False)


class AuthenticationChallenge(Exception):
    """No valid bearer token was supplied (HTTP 401)."""

    def __init__(self, error: str | None = None) -> None:
        super().__init__(error or "unauthorized")
        self.error = error


class AuthorizationForbidden(Exception):
    """The user is authenticated but lacks the required role (HTTP 403)."""


@dataclass(frozen=True)
class ClaimsPrincipal:
    claims: dict[str, Any] = field(default_factory=dict)

    @property
    def role(self) -> str | None:
        return self.claims.get(CLAIM_ROLE)

    def is_in_role(self, role: str) -> bool:
        return self.role == role


@lru_cache
def get_jwt_helper() -> JwtHelper:
    """Singleton ``JwtHelper``."""
    return JwtHelper(get_settings())


def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    jwt_helper: JwtHelper = Depends(get_jwt_helper),
) -> ClaimsPrincipal:
    if credentials is None:
        raise AuthenticationChallenge()
    claims = jwt_helper.validate_token(credentials.credentials)
    if claims is None:
        raise AuthenticationChallenge("invalid_token")
    return ClaimsPrincipal(claims)


def authorize(*roles: str):
    """Dependency factory: require authentication and, optionally, one of ``roles``."""

    def _authorize(principal: ClaimsPrincipal = Depends(get_current_principal)) -> ClaimsPrincipal:
        if roles and not any(principal.is_in_role(role) for role in roles):
            raise AuthorizationForbidden()
        return principal

    return _authorize


def get_current_user_id(principal: ClaimsPrincipal = Depends(get_current_principal)) -> int:
    try:
        return int(principal.claims.get(CLAIM_USER_ID, "0"))
    except (TypeError, ValueError):
        return 0


async def authentication_challenge_handler(_request: Request, exc: AuthenticationChallenge) -> Response:
    header = "Bearer" if exc.error is None else f'Bearer error="{exc.error}"'
    return Response(status_code=401, headers={"WWW-Authenticate": header})


async def authorization_forbidden_handler(_request: Request, _exc: AuthorizationForbidden) -> Response:
    return Response(status_code=403)
