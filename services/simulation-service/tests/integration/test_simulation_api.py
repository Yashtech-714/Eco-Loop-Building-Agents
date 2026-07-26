"""Integration tests for Simulation Service REST APIs."""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_health_check_endpoint():
    """Verify GET /health returns 200 OK and healthy status."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_simulation_lifecycle_flow():
    """Verify simulation lifecycle: start -> status -> pause -> resume -> stop."""
    # 1. Start simulation
    start_payload = {
        "idf_path": "/app/idf/building.idf",
        "epw_path": "/app/idf/weather/climate.epw",
        "mode": "AI_OPTIMIZED",
        "episode_duration_hours": 24,
    }
    resp = client.post("/simulation/start", json=start_payload)
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "RUNNING"

    # 2. Get status
    resp = client.get("/simulation/status")
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "RUNNING"

    # 3. Get live metrics
    resp = client.get("/metrics/live")
    assert resp.status_code == 200
    assert resp.json()["data"]["timestep"] == 0

    # 4. Pause simulation
    resp = client.post("/simulation/pause")
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "PAUSED"

    # 5. Resume simulation
    resp = client.post("/simulation/resume")
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "RUNNING"

    # 6. Stop simulation
    resp = client.post("/simulation/stop")
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "COMPLETED"
