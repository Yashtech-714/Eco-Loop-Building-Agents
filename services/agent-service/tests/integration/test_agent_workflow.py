"""Integration tests for Agent Service REST APIs."""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_agent_status_endpoint():
    """Verify GET /agent/status returns 200 OK."""
    resp = client.get("/agent/status")
    assert resp.status_code == 200
    assert resp.json()["data"]["is_running"] is True


def test_list_models_endpoint():
    """Verify GET /agent/models lists available LLM models."""
    resp = client.get("/agent/models")
    assert resp.status_code == 200
    models = resp.json()["data"]
    assert len(models) >= 1
    assert "qwen2.5:7b" in models


def test_reset_memory_endpoint():
    """Verify POST /agent/reset-memory clears short-term memory."""
    resp = client.post("/agent/reset-memory")
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "cleared"
