from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.api import routes
from app.api.schemas import ChatResponse, UsageInfo


@pytest.fixture(autouse=True)
def _reset_service():
    """Reset the module-level _llm_service after each test."""
    yield
    routes._llm_service = None


@pytest.fixture
def client_with_service(mock_llm_service):
    from app.main import app

    with TestClient(app, raise_server_exceptions=False) as client:
        routes.init_router(mock_llm_service)
        yield client


def test_chat_success(client_with_service, mock_provider):
    resp = client_with_service.post(
        "/api/v1/chat",
        json={"chat_id": "c1", "message": "Hello"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["chat_id"] == "c1"
    assert "response" in data


def test_chat_llm_failure(client_with_service, mock_provider):
    mock_provider.chat_completion.side_effect = RuntimeError("boom")

    resp = client_with_service.post(
        "/api/v1/chat",
        json={"chat_id": "c1", "message": "Hello"},
    )
    assert resp.status_code == 502


def test_clear_success(client_with_service):
    resp = client_with_service.post(
        "/api/v1/clear",
        json={"chat_id": "c1"},
    )
    assert resp.status_code == 200
    assert resp.json()["cleared"] is True


def test_health_ok(client_with_service):
    resp = client_with_service.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    assert resp.json()["llm_reachable"] is True


def test_health_degraded(client_with_service, mock_provider):
    mock_provider.health_check.return_value = False

    resp = client_with_service.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "degraded"


def test_models(client_with_service, mock_provider):
    resp = client_with_service.get("/api/v1/models")
    assert resp.status_code == 200
    assert resp.json()["models"] == ["test-model"]


def test_service_not_initialized():
    from app.main import app

    with TestClient(app, raise_server_exceptions=False) as client:
        routes._llm_service = None
        resp = client.post(
            "/api/v1/chat",
            json={"chat_id": "c1", "message": "Hello"},
        )
    assert resp.status_code == 503
