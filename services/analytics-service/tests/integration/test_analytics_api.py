"""Integration tests for Analytics Service REST APIs."""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_health_endpoint():
    """Verify GET /health returns 200 OK."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"


def test_dashboard_snapshot_endpoint():
    """Verify GET /analytics/dashboard returns a valid DashboardRecord."""
    resp = client.get("/analytics/dashboard")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "simulation_id" in data
    assert "kpis" in data


def test_alerts_endpoint():
    """Verify GET /analytics/alerts returns active alerts list."""
    resp = client.get("/analytics/alerts")
    assert resp.status_code == 200
    assert isinstance(resp.json()["data"], list)
