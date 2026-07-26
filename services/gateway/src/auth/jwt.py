"""
JWT Authentication & Password Hashing Module

Handles JWT access and refresh token generation, token decoding, validation,
password hashing with bcrypt, and role extraction.
"""

from __future__ import annotations

import time
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

import jwt
from passlib.context import CryptContext

from shared.exceptions import UnauthorizedError
from shared.logging import get_logger

logger = get_logger("gateway.auth.jwt")

# Password hashing context using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class JWTAuthManager:
    """Manager for JWT token creation, verification, and password hashing."""

    def __init__(
        self,
        secret_key: str = "secret-key-change-in-production",
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 1440,
        refresh_token_expire_days: int = 7,
    ) -> None:
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = access_token_expire_minutes
        self.refresh_token_expire_days = refresh_token_expire_days

    def hash_password(self, password: str) -> str:
        """Hash plain text password using bcrypt."""
        return pwd_context.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify plain password against hashed password."""
        return pwd_context.verify(plain_password, hashed_password)

    def create_access_token(self, subject: str, role: str, extra_claims: Optional[Dict[str, Any]] = None) -> str:
        """Generate JWT access token."""
        expires = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        claims = {
            "sub": subject,
            "role": role,
            "type": "access",
            "exp": expires,
            "iat": datetime.utcnow(),
        }
        if extra_claims:
            claims.update(extra_claims)

        return jwt.encode(claims, self.secret_key, algorithm=self.algorithm)

    def create_refresh_token(self, subject: str) -> str:
        """Generate JWT refresh token."""
        expires = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        claims = {
            "sub": subject,
            "type": "refresh",
            "exp": expires,
            "iat": datetime.utcnow(),
        }
        return jwt.encode(claims, self.secret_key, algorithm=self.algorithm)

    def decode_token(self, token: str) -> Dict[str, Any]:
        """Decode and validate JWT token claims."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise UnauthorizedError("JWT token has expired.")
        except jwt.InvalidTokenError as exc:
            raise UnauthorizedError(f"Invalid JWT token: {exc}")
