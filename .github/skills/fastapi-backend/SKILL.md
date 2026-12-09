---
name: fastapi-backend
description: scaffold and implement a clean FastAPI backend for MVPs and POCs. Use when building REST APIs, adding persistence with SQLite/SQLModel, wiring Pydantic v2 schemas, or setting up pytest tests for the backend.
---
# FastAPI POC & MVP Builder

## When to Use
- Scaffolding a new FastAPI backend for a prototype, hackathon, or MVP.
- Converting quick Python scripts or notebooks into a modular, testable REST API.
- Creating clean, readable API endpoints and data schemas without heavy enterprise boilerplate.
- Adding lightweight persistence (e.g., SQLite via SQLModel or async SQLAlchemy) and basic pytest tests quickly.

## Architecture & Project Structure

Keep the layout flat, shallow, and intuitive. Avoid multi-layered domain-driven design (DDD) unless explicitly requested.

### Recommended MVP Directory Layout
```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # Application entrypoint & CORS config
│   ├── config.py            # Simple Settings via pydantic-settings
│   ├── dependencies.py      # Common dependencies (db session, auth stubs)
│   ├── routers/             # Domain endpoints grouped by resource
│   │   ├── __init__.py
│   │   ├── health.py        # Healthcheck endpoint
│   │   └── items.py         # Example resource router
│   ├── schemas/             # Request & response Pydantic models
│   │   ├── __init__.py
│   │   └── items.py
│   ├── models/              # Optional: DB models (SQLModel or SQLAlchemy)
│   │   ├── __init__.py
│   │   └── items.py
│   └── services/            # Business logic / external API integrations
│       ├── __init__.py
│       └── items.py
├── tests/
│   ├── conftest.py          # Pytest fixtures and TestClient setup
│   └── test_items.py
├── .env.example
├── requirements.txt         # Or pyproject.toml
└── README.md
```

## Implementation Guidelines

### 1. Minimal Config (`app/config.py`)
Use `pydantic-settings` for strongly typed environment variable management with sensible defaults:
```python
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI MVP"
    DEBUG: bool = True
    DATABASE_URL: str = "sqlite:///./app.db"
    API_V1_PREFIX: str = "/api/v1"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
```

### 2. Main Entrypoint (`app/main.py`)
Keep initialization clean, wire up CORS, and mount modular routers:
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import health, items

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Narrow down in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["Health"])
app.include_router(items.router, prefix=f"{settings.API_V1_PREFIX}/items", tags=["Items"])
```

### 3. Clear Schemas (`app/schemas/`)
Separate input and output models explicitly using Pydantic v2 conventions:
```python
from pydantic import BaseModel, Field
from datetime import datetime

class ItemBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: str | None = None

class ItemCreate(ItemBase):
    pass

class ItemResponse(ItemBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
```

### 4. Router & Endpoint Pattern (`app/routers/`)
Use standard HTTP verbs, path variables, query parameters, and proper HTTP status codes:
```python
from fastapi import APIRouter, HTTPException, status
from app.schemas.items import ItemCreate, ItemResponse

router = APIRouter()

@router.get("/", response_model=list[ItemResponse])
async def list_items():
    return []

@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(payload: ItemCreate):
    return {"id": 1, "title": payload.title, "description": payload.description, "created_at": "2025-01-01T00:00:00"}
```

### 5. Pragmatic Testing Setup (`tests/`)
Provide instant testability with `pytest` and `httpx` (or `starlette.testclient.TestClient`):
```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

## Procedure
1. **Clarify the Core Use Case**: Understand the 2-3 primary resources or workflows the MVP must demonstrate.
2. **Generate Layout & Core Files**: Provide the concise directory tree and immediate code snippets (`main.py`, `config.py`, and resource schemas/endpoints).
3. **Include Minimum Viable Persistence**: Use SQLite with SQLModel/SQLAlchemy or in-memory state if a DB is needed. Avoid multi-tiered repository layers.
4. **Provide Run Instructions**: Give simple CLI commands for running with hot reload (`uvicorn app.main:app --reload`) and running tests (`pytest`).
5. **Keep It Lean**: Refuse unnecessary complexity (like microservices, event queues, complex auth) unless specifically requested by the user.

## Rules
- Use `pydantic-settings` for all configuration; never hard-code connection strings or secrets.
- Keep `.env` and API keys out of source control, logs, prompts, and generated output.
- Use modular `APIRouter` instances grouped by resource; do not dump all endpoints into `main.py`.
- Separate Pydantic request/response schemas from DB models.
- Use proper HTTP status codes (`201` for creation, `404` for not found, `422` for validation errors).
- Include a `/health` endpoint that returns `{"status": "ok"}` for infrastructure readiness checks.
- Write at least one pytest test per router using `TestClient`.
- Do not add microservice plumbing, message queues, or heavy auth frameworks unless explicitly requested.

## Acceptance Checks
- Application starts with `uvicorn app.main:app --reload` without errors.
- `/health` returns 200 with `{"status": "ok"}`.
- All Pydantic schemas validate input and reject malformed requests with 422.
- CORS middleware is configured and responds to preflight requests.
- `pytest` runs and all tests pass.
- No secrets or credentials appear in source-controlled files.
