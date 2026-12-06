"""Tests for REST API endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["service"] == "Teach-R Backend"
    assert data["active_model"] == "gemini-3.8-live"


def test_voices_endpoint():
    response = client.get("/api/voices")
    assert response.status_code == 200
    data = response.json()
    assert "voices" in data
    assert "Puck" in data["voices"]
    assert data["default"] == "Puck"


def test_models_endpoint():
    response = client.get("/api/models")
    assert response.status_code == 200
    data = response.json()
    assert "gemini-3.8-live" in data["models"]


def test_config_endpoint():
    response = client.get("/api/config")
    assert response.status_code == 200
    data = response.json()
    assert data["input_sample_rate"] == 16000
    assert data["output_sample_rate"] == 24000


def test_dynamic_diagram_endpoint():
    # Test arbitrary topic generation
    response = client.get("/api/diagram?topic=hydraulic%20lift")
    assert response.status_code == 200
    data = response.json()
    assert data["topic"] == "hydraulic lift"
    assert "<svg" in data["svg"]
    assert "</svg>" in data["svg"]
    assert "hydraulic" in data["title"].lower()

