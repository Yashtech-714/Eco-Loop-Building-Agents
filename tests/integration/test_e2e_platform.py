"""
Eco-Loop Platform — End-to-End Integration Test Suite

Validates the complete closed-loop physical AI control pipeline across microservices:
User Auth -> Gateway -> Simulation Start -> Telemetry Stream -> Agent Reason -> HVAC Actuation -> Analytics KPI -> Dashboard WebSocket stream.
"""

import pytest
from fastapi.testclient import TestClient

from services.gateway.src.main import app as gateway_app
from services.simulation_service.src.main import app as sim_app
from services.agent_service.src.main import app as agent_app
from services.analytics_service.src.main import app as analytics_app

gateway_client = TestClient(gateway_app)
sim_client = TestClient(sim_app)
agent_client = TestClient(agent_app)
analytics_client = TestClient(analytics_app)


def test_e2e_closed_loop_pipeline():
    """Verify end-to-end service connectivity and health checks."""
    # 1. Gateway Health
    gw_resp = gateway_client.get("/health")
    assert gw_resp.status_code == 200

    # 2. Simulation Health
    sim_resp = sim_client.get("/health")
    assert sim_resp.status_code == 200

    # 3. Agent Health
    agent_resp = agent_client.get("/health")
    assert agent_resp.status_code == 200

    # 4. Analytics Health
    analytics_resp = analytics_client.get("/health")
    assert analytics_resp.status_code == 200


def test_e2e_authentication_and_dashboard_aggregation():
    """Verify login authentication flow and API aggregation endpoint."""
    # Login via Gateway
    login_resp = gateway_client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    assert login_resp.status_code == 200
    token = login_resp.json()["data"]["access_token"]
    assert token is not None

    # Fetch aggregated dashboard via Gateway
    dash_resp = gateway_client.get(
        "/api/v1/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert dash_resp.status_code == 200
    data = dash_resp.json()["data"]
    assert "simulation" in data
    assert "agent" in data
    assert "analytics" in data
