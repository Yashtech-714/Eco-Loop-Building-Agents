"""Integration tests for Gateway REST API endpoints."""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_gateway_health_endpoint():
    """Verify GET /health returns 200 OK."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"


def test_login_flow():
    """Verify POST /api/v1/auth/login succeeds for valid credentials."""
    login_payload = {"username": "admin", "password": "admin123"}
    resp = client.post("/api/v1/auth/login", json=login_payload)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "access_token" in data
    assert data["user_role"] == "Admin"


def test_dashboard_aggregation_endpoint():
    """Verify GET /api/v1/dashboard returns unified payload."""
    resp = client.get("/api/v1/dashboard")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "simulation" in data
    assert "agent" in data
    assert "analytics" in data
