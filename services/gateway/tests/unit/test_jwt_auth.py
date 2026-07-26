"""Unit tests for JWT Authentication."""

import pytest
from src.auth.jwt import JWTAuthManager


def test_jwt_token_generation_and_decoding():
    """Verify JWT access and refresh token generation and decoding."""
    auth_mgr = JWTAuthManager(secret_key="test-secret-key")

    token = auth_mgr.create_access_token(subject="admin", role="Admin")
    assert isinstance(token, str)

    payload = auth_mgr.decode_token(token)
    assert payload["sub"] == "admin"
    assert payload["role"] == "Admin"
    assert payload["type"] == "access"


def test_password_hashing():
    """Verify bcrypt password hashing and verification."""
    auth_mgr = JWTAuthManager()
    hashed = auth_mgr.hash_password("admin123")
    assert hashed != "admin123"

    assert auth_mgr.verify_password("admin123", hashed) is True
    assert auth_mgr.verify_password("wrongpass", hashed) is False
