"""Tests for the FastAPI endpoints."""

import os
import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def unset_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


@pytest.fixture
def client() -> TestClient:
    from main import app
    return TestClient(app)


class TestHealthEndpoints:
    def test_root(self, client: TestClient) -> None:
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "running"

    def test_health(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.status_code == 200
        assert "status" in response.json()


class TestAnalyzeEndpoint:
    def test_valid_ticket(self, client: TestClient) -> None:
        response = client.post("/analyze", json={
            "ticket": "Payment deducted twice. Please help."
        })
        assert response.status_code == 200
        data = response.json()
        assert "traditional" in data
        assert "recursive" in data
        assert data["traditional"]["result"]["category"] is not None
        assert data["recursive"]["result"]["category"] is not None

    def test_empty_ticket(self, client: TestClient) -> None:
        response = client.post("/analyze", json={"ticket": "   "})
        assert response.status_code == 400

    def test_missing_ticket(self, client: TestClient) -> None:
        response = client.post("/analyze", json={})
        assert response.status_code == 422

    def test_response_has_metrics(self, client: TestClient) -> None:
        response = client.post("/analyze", json={
            "ticket": "My order is delayed."
        })
        data = response.json()
        for workflow in ["traditional", "recursive"]:
            metrics = data[workflow]["metrics"]
            assert "tokens" in metrics
            assert "calls" in metrics
            assert "time" in metrics
            assert "communication_flow" in metrics
            assert "max_context_size" in metrics
