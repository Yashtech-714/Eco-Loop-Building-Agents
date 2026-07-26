"""
Gateway test configuration and shared fixtures.
"""

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture(scope="module")
def client() -> TestClient:
    """FastAPI test client for the gateway."""
    return TestClient(app)
