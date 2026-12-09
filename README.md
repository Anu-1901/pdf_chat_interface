# PDF RAG Chat

A Bosch-branded web application for chatting with PDF documents using Retrieval-Augmented Generation (RAG). Two interfaces are available:

1. **Professional RAG Application** (FastAPI + vanilla HTML/CSS/JS) - recommended
2. **Streamlit Application** (legacy)

## Professional RAG Application

A two-page application with an admin dashboard and a public user chat interface, powered by FastAPI and persistent ChromaDB vector storage.

### Quick Start (Windows)

```
1. Double-click install-app.bat
2. Edit .env — set FARM_API_KEY and ADMIN_PASSWORD
3. Double-click start-app.bat
4. Browser opens automatically
```

### Manual Start

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
cp .env_example .env          # Edit .env with your settings
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

- **User page**: http://127.0.0.1:8000 (public, no login required)
- **Admin page**: http://127.0.0.1:8000/admin.html (password-protected)

### Features

- Password-protected admin page for PDF upload and management
- Public user page for chatting with shared documents
- Persistent ChromaDB vector storage across restarts
- Grounded answers with document name, page number, and source quotes
- Bosch-branded responsive design with supergraphic and corporate fonts
- RESTful API with JWT authentication for admin operations

See [APPLICATION_GUIDE.md](APPLICATION_GUIDE.md) for full documentation.

### Tests

```bash
pip install pytest
pytest backend/tests/ -v
```

---

## Streamlit Application (Legacy)

The original Streamlit-based interface with OIDC authentication.

### Authentication and Roles

The Streamlit app requires a trusted OpenID Connect (OIDC) provider through Streamlit's `st.login` / `st.user` / `st.logout` authentication.

1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
2. Register the app with your OIDC provider
3. Configure role policy in `.env`:
   - `PDF_CHAT_ADMIN_EMAILS`: admin email addresses
   - `PDF_CHAT_ALLOWED_EMAILS`: additional user emails
   - `PDF_CHAT_ALLOWED_EMAIL_DOMAINS`: permitted domains

### Run

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

---

## Environment Configuration

The `.env` file configures both applications. See `.env_example` for all variables.

Required for both:
- `FARM_BASE_URL`, `FARM_API_KEY`, `FARM_DEPLOYMENT_NAME`, `FARM_API_VERSION`
- `EMBEDDING_DEPLOYMENT_NAME`, `EMBEDDING_API_VERSION`

Additional for FastAPI app:
- `ADMIN_PASSWORD` - admin login password
- `JWT_SECRET_KEY` - JWT signing secret
- `CHROMA_PERSIST_DIR` - ChromaDB storage path

## Privacy

Extracted PDF text and questions are sent to the configured Bosch LLM Farm for embeddings and answer generation. Do not upload documents you are not permitted to share with that service. Scanned/image-only PDFs are detected and rejected.

## Checks

```bash
# Backend tests
pytest backend/tests/ -v

# Legacy tests
python -m unittest discover -s tests -v
```
