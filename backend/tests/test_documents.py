from __future__ import annotations

import os
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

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


@pytest.fixture
def admin_token():
    from backend.app.services.auth import create_access_token
    return create_access_token("test-admin")


@pytest.fixture
def auth_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


def test_list_documents_public(client):
    with patch("backend.app.routers.documents.list_documents", return_value=()):
        response = client.get("/documents/")
        assert response.status_code == 200
        assert response.json() == []


def test_upload_requires_auth(client):
    response = client.post(
        "/documents/",
        files=[("files", ("test.pdf", b"%PDF-1.4 test content", "application/pdf"))],
    )
    assert response.status_code == 401


def test_upload_too_many_files(client, auth_headers):
    files = [("files", (f"test{i}.pdf", b"%PDF-1.4 content", "application/pdf")) for i in range(11)]
    response = client.post("/documents/", files=files, headers=auth_headers)
    assert response.status_code == 422


def test_delete_requires_auth(client):
    response = client.delete("/documents/abc123")
    assert response.status_code == 401


def test_delete_with_auth(client, auth_headers):
    with patch("backend.app.routers.documents.vector_store") as mock_vs:
        with patch("backend.app.routers.documents.connect_library") as mock_cl:
            mock_conn = MagicMock()
            mock_cl.return_value = mock_conn
            with patch("backend.app.routers.documents.settings") as mock_settings:
                mock_settings.library_db_path.return_value = Path("/tmp/test.db")
                mock_settings.upload_dir_path.return_value = Path("/tmp/nonexistent")
                response = client.delete("/documents/abc123", headers=auth_headers)
    assert response.status_code == 200
    assert "deleted" in response.json()["message"].lower()
