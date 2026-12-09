---
name: professional-rag-architecture
description: define the two-page FastAPI + vanilla frontend architecture for the professional RAG application, including project structure, module boundaries, static file serving, and integration contracts between frontend, backend, and RAG pipeline.
---
# Professional RAG Architecture

## When to Use
- Scaffolding or restructuring the professional RAG application.
- Adding new modules, routers, or frontend pages.
- Resolving questions about where code belongs or how components connect.
- Verifying that the project structure matches the architectural contract.

## Project Structure

```
backend/
  app/
    __init__.py
    main.py              # FastAPI app, CORS, static file mounting, router registration
    config.py            # pydantic-settings: all env vars in one Settings class
    dependencies.py      # Shared dependencies: auth guard, ChromaDB client, LLM clients
    routers/
      __init__.py
      health.py          # GET /health
      auth.py            # POST /auth/login, POST /auth/logout
      documents.py       # POST /documents (admin upload), GET /documents (list), DELETE /documents/{id}
      chat.py            # POST /chat (public and admin)
    schemas/
      __init__.py
      auth.py            # LoginRequest, LoginResponse
      documents.py       # DocumentResponse, UploadResponse
      chat.py            # ChatRequest, ChatResponse, SourceCitation
    services/
      __init__.py
      auth.py            # JWT creation, validation, password verification
      rag.py             # Orchestrates extraction, chunking, embedding, retrieval, QA
      vector_store.py    # ChromaDB collection lifecycle
  tests/
    __init__.py
    conftest.py          # Shared fixtures: TestClient, temp dirs, mock env
    test_health.py
    test_auth.py
    test_documents.py
    test_chat.py
frontend/
  index.html             # User page: public chat with shared library
  admin.html             # Admin page: login, upload, chat
  styles.css             # Bosch design tokens, supergraphic, fonts, responsive layout
  app.js                 # User page logic: chat API calls, citation rendering
  admin.js               # Admin page logic: auth, upload, chat
assets/
  bosch_supergraphic.svg
  BoschSans-*.woff2      # Bosch font files
  bosch-logo-*.svg       # Bosch logo variants
```

## Module Boundaries

### Frontend to Backend
- The frontend communicates with the backend exclusively through JSON REST API calls.
- Admin pages send the JWT token in the `Authorization: Bearer <token>` header.
- The user page makes unauthenticated API calls to `/chat` and `/documents` (list only).
- No server-side rendering or templating; HTML files are served as static assets.

### Backend to RAG Pipeline
- `routers/` handle HTTP concerns only: parse requests, call services, return responses.
- `services/rag.py` orchestrates the full RAG pipeline: validation, extraction, chunking, embedding, retrieval, QA, and citation verification.
- `services/vector_store.py` owns ChromaDB collection lifecycle and is the only module that imports `chromadb`.
- `services/auth.py` owns JWT and password logic and is the only module that imports `jwt`.

### Static File Serving
- Mount `frontend/` at the root path using `StaticFiles` with `html=True` for the user page.
- Mount `assets/` at `/assets` for fonts, logos, and supergraphic.
- API routes are registered before static mounts to take precedence.

## Configuration Contract
All configuration flows through `backend/app/config.py` using a single `Settings` class from `pydantic-settings`. Required variables:

| Variable | Purpose |
|---|---|
| `ADMIN_PASSWORD` | Password for admin login |
| `JWT_SECRET_KEY` | Secret for JWT signing |
| `JWT_EXPIRATION_HOURS` | Token lifetime (default: 24) |
| `FARM_BASE_URL` | Bosch LLM Farm endpoint |
| `FARM_API_KEY` | Bosch LLM Farm key |
| `FARM_DEPLOYMENT_NAME` | Chat model deployment |
| `FARM_API_VERSION` | Chat API version |
| `EMBEDDING_DEPLOYMENT_NAME` | Embedding model deployment |
| `EMBEDDING_API_VERSION` | Embedding API version |
| `CHROMA_PERSIST_DIR` | ChromaDB storage path (default: `data/chromadb`) |
| `UPLOAD_DIR` | PDF storage path (default: `data/uploads`) |

## Procedure
1. Scaffold the directory structure above before writing module code.
2. Create `config.py` with all variables and validate on startup.
3. Create `main.py` that registers routers, mounts static files, and configures CORS.
4. Implement each router as a thin HTTP layer delegating to services.
5. Implement services with clear single-responsibility boundaries.
6. Create `.env.example` with placeholder values for all variables.
7. Add `data/` and `.env` to `.gitignore`.

## Rules
- Never import router logic into services or services into schemas.
- Never hard-code configuration values; always read from `Settings`.
- Keep the frontend free of build tools; serve raw HTML/CSS/JS files.
- API routes must be mounted before static file mounts.
- Every router must have a corresponding test file.
- Do not add middleware, background tasks, or WebSocket endpoints unless explicitly requested.

## Acceptance Checks
- `uvicorn backend.app.main:app --reload` starts without errors.
- `/health` returns `{"status": "ok"}`.
- Static files at `/index.html`, `/admin.html`, `/styles.css`, `/app.js`, `/admin.js` resolve correctly.
- Font and logo assets load from `/assets/`.
- Missing `.env` variables cause a clear startup error, not a runtime crash.
- No circular imports exist between routers, services, and schemas.
