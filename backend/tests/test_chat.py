from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

_project_root = str(Path(__file__).resolve().parent.parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("FARM_BASE_URL", "https://test.example.com/api")
    monkeypatch.setenv("FARM_API_KEY", "test-key")
    monkeypatch.setenv("FARM_DEPLOYMENT_NAME", "test-deployment")
    monkeypatch.setenv("FARM_API_VERSION", "2023-12-01-preview")
    monkeypatch.setenv("EMBEDDING_DEPLOYMENT_NAME", "test-embedding")
    monkeypatch.setenv("EMBEDDING_API_VERSION", "2024-10-21")
    monkeypatch.setenv("ADMIN_PASSWORD", "test-password")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")


@pytest.fixture
def client():
    from backend.app.config import Settings
    test_settings = Settings()
    with patch("backend.app.config.settings", test_settings):
        with patch("backend.app.services.auth.settings", test_settings):
            from backend.app.main import app
            yield TestClient(app)


def test_chat_no_documents(client):
    with patch("backend.app.routers.chat.get_document_count", return_value=0):
        response = client.post(
            "/chat/",
            json={"question": "What is in the docs?"},
        )
        assert response.status_code == 404


def test_chat_requires_question(client):
    response = client.post(
        "/chat/",
        json={"question": ""},
    )
    assert response.status_code == 422


def test_chat_success(client):
    mock_result = {
        "answer": "The document says hello.",
        "sources": [
            {
                "document_name": "test.pdf",
                "document_id": "abc123",
                "page_number": 1,
                "quote": "Hello world",
                "score": 0.95,
            }
        ],
        "grounded": True,
    }
    with patch("backend.app.routers.chat.get_document_count", return_value=5):
        with patch("backend.app.routers.chat.answer_question", return_value=mock_result):
            response = client.post(
                "/chat/",
                json={"question": "What does it say?"},
            )
            assert response.status_code == 200
            data = response.json()
            assert data["answer"] == "The document says hello."
            assert len(data["sources"]) == 1
            assert data["grounded"] is True


def test_chat_public_no_auth_needed(client):
    with patch("backend.app.routers.chat.get_document_count", return_value=5):
        with patch("backend.app.routers.chat.answer_question", return_value={
            "answer": "Answer here.",
            "sources": [],
            "grounded": False,
        }):
            response = client.post(
                "/chat/",
                json={"question": "Test question"},
            )
            assert response.status_code == 200
