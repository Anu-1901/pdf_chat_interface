from __future__ import annotations

import os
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
    monkeypatch.setenv("ADMIN_PASSWORD", "correct-password")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("JWT_EXPIRATION_HOURS", "1")


@pytest.fixture
def client():
    from backend.app.config import Settings
    test_settings = Settings()
    with patch("backend.app.config.settings", test_settings):
        with patch("backend.app.services.auth.settings", test_settings):
            from backend.app.main import app
            yield TestClient(app)


def test_login_success(client):
    response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "correct-password"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["username"] == "admin"


def test_login_wrong_password(client):
    response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_login_empty_username(client):
    response = client.post(
        "/auth/login",
        json={"username": "", "password": "correct-password"},
    )
    assert response.status_code == 422


def test_login_missing_password(client):
    response = client.post(
        "/auth/login",
        json={"username": "admin"},
    )
    assert response.status_code == 422


def test_logout(client):
    response = client.post("/auth/logout")
    assert response.status_code == 200
    assert "message" in response.json()


def test_protected_endpoint_without_token(client):
    response = client.post("/documents/", files=[])
    assert response.status_code == 401 or response.status_code == 422


def test_protected_endpoint_with_invalid_token(client):
    response = client.post(
        "/documents/",
        headers={"Authorization": "Bearer invalid-token"},
        files=[("files", ("test.pdf", b"fake", "application/pdf"))],
    )
    assert response.status_code == 401


def test_jwt_roundtrip():
    from backend.app.services.auth import create_access_token, decode_access_token
    token = create_access_token("testuser")
    payload = decode_access_token(token)
    assert payload["sub"] == "testuser"
    assert "exp" in payload
    assert "iat" in payload
