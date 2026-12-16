"""Issues and validates the HS256 JSON Web Tokens used for authentication."""

from datetime import datetime, timedelta, timezone
from typing import Any

import jwt

from app.core.config import Settings
from app.models.user import User

# Claim names inside the token payload.
CLAIM_USER_ID = "nameid"
CLAIM_EMAIL = "email"
CLAIM_NAME = "unique_name"
CLAIM_ROLE = "role"

_ALGORITHM = "HS256"


class JwtHelper:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def generate_token(self, user: User) -> str:
        expires = datetime.now(timezone.utc) + timedelta(minutes=self._settings.jwt_expire_minutes)
        payload = {
            CLAIM_USER_ID: str(user.id),
            CLAIM_EMAIL: user.email,
            CLAIM_NAME: user.name,
            CLAIM_ROLE: user.role,
            "exp": expires,
            "iss": self._settings.jwt_issuer,
            "aud": self._settings.jwt_audience,
        }
        return jwt.encode(payload, self._settings.jwt_key, algorithm=_ALGORITHM)

    def validate_token(self, token: str) -> dict[str, Any] | None:
        """Return the token's claims, or ``None`` if it is invalid or expired."""
        try:
            return jwt.decode(
                token,
                self._settings.jwt_key,
                algorithms=[_ALGORITHM],
                audience=self._settings.jwt_audience,
                issuer=self._settings.jwt_issuer,
                leeway=0,
                options={"require": ["exp", "iss", "aud"]},
            )
        except jwt.PyJWTError:
            return None
