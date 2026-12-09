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

_test_env = {
    "FARM_BASE_URL": "https://test.example.com/api",
    "FARM_API_KEY": "test-key",
    "FARM_DEPLOYMENT_NAME": "test-deployment",
    "FARM_API_VERSION": "2023-12-01-preview",
    "EMBEDDING_DEPLOYMENT_NAME": "test-embedding",
    "EMBEDDING_API_VERSION": "2024-10-21",
    "ADMIN_PASSWORD": "test-password-123",
    "JWT_SECRET_KEY": "test-jwt-secret-for-tests",
    "JWT_EXPIRATION_HOURS": "1",
    "CHROMA_PERSIST_DIR": "data/test_chromadb",
    "PDF_CHAT_LIBRARY_DB": "data/test_library.sqlite3",
    "UPLOAD_DIR": "data/test_uploads",
}


@pytest.fixture(autouse=True)
def _set_test_env(monkeypatch):
    for key, value in _test_env.items():
        monkeypatch.setenv(key, value)


@pytest.fixture
def client():
    from backend.app.config import Settings
    test_settings = Settings()

    with patch("backend.app.config.settings", test_settings):
        with patch("backend.app.services.auth.settings", test_settings):
            with patch("backend.app.dependencies.decode_access_token") as mock_decode:
                from backend.app.main import app
                yield TestClient(app)


@pytest.fixture
def admin_token():
    from backend.app.services.auth import create_access_token
    return create_access_token("test-admin")


@pytest.fixture
def auth_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}
