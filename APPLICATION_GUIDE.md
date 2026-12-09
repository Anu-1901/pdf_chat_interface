# PDF RAG Chat - Application Guide

A Bosch-branded two-page web application for chatting with PDF documents using Retrieval-Augmented Generation (RAG).

## Features

### User Page (Public)
- Chat with shared PDF documents without authentication
- View the shared document library
- Get answers grounded in document content with page-level citations
- Expandable source references showing document name, page number, and quote

### Admin Page (Password-Protected)
- Login with username and password
- Upload multiple PDFs to the shared library
- Delete documents from the library
- Chat with all uploaded documents
- View upload status and processing results

## Architecture

```
pdf_chat_interface/
  backend/
    app/
      main.py              FastAPI application entry point
      config.py            Environment configuration (pydantic-settings)
      dependencies.py      Auth dependency (require_admin)
      routers/             HTTP endpoints (health, auth, documents, chat)
      schemas/             Pydantic request/response models
      services/            Business logic (auth, RAG pipeline, vector store)
    tests/                 pytest test suite
  frontend/
    index.html             User page - public chat
    admin.html             Admin page - login, upload, chat
    styles.css             Bosch-branded styles
    app.js                 User page JavaScript
    admin.js               Admin page JavaScript
  assets/
    brand/                 Bosch logo and supergraphic
    fonts/                 Bosch Sans font files
  pdf_chat.py              Core RAG engine (extraction, chunking, QA)
  document_library.py      SQLite document metadata storage
```

### Technology Stack
- **Backend**: FastAPI with Pydantic v2, served by Uvicorn
- **Frontend**: Vanilla HTML/CSS/JS with Bosch design tokens
- **LLM**: Bosch LLM Farm (Azure OpenAI) via LangChain
- **Vector Store**: ChromaDB (persistent local storage)
- **Document Processing**: PyMuPDF for text extraction
- **Authentication**: JWT tokens with password verification

### Data Flow
1. Admin uploads PDF through the admin page
2. Backend validates, extracts text, chunks, and embeds the document
3. Embeddings are stored in ChromaDB; metadata in SQLite
4. Users ask questions through either page
5. Backend retrieves relevant chunks, generates a grounded answer
6. Answer is returned with page-level citations

## Requirements

- Python 3.10 or later
- Windows 10/11 (for batch scripts; the application runs on any OS)
- Bosch LLM Farm API access (API key)

## Installation

### Automated (Windows)

1. Double-click `install-app.bat`
2. Edit `.env` and set your `FARM_API_KEY` and `ADMIN_PASSWORD`
3. Double-click `start-app.bat`

### Manual

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Create the `.env` file:
```bash
cp .env_example .env
```

Edit `.env` and configure:
- `FARM_API_KEY` - your Bosch LLM Farm API key (required)
- `ADMIN_PASSWORD` - admin login password (change from default)
- `JWT_SECRET_KEY` - random secret for JWT signing (change from default)

Start the application:
```bash
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `FARM_API_KEY` | Yes | - | Bosch LLM Farm API key |
| `FARM_BASE_URL` | Yes | - | LLM Farm endpoint URL |
| `FARM_DEPLOYMENT_NAME` | Yes | - | Chat model deployment name |
| `FARM_API_VERSION` | Yes | - | Chat API version |
| `EMBEDDING_DEPLOYMENT_NAME` | Yes | - | Embedding model deployment |
| `EMBEDDING_API_VERSION` | Yes | - | Embedding API version |
| `ADMIN_PASSWORD` | No | `changeme` | Admin login password |
| `JWT_SECRET_KEY` | No | (default) | JWT signing secret |
| `JWT_EXPIRATION_HOURS` | No | `24` | Token lifetime in hours |
| `CHROMA_PERSIST_DIR` | No | `data/chromadb` | ChromaDB storage path |
| `UPLOAD_DIR` | No | `data/uploads` | PDF upload storage path |
| `PDF_CHAT_LIBRARY_DB` | No | `data/pdf_chat_library.sqlite3` | SQLite database path |
| `PDF_MAX_UPLOAD_MB` | No | `25` | Max file size per PDF (MB) |
| `PDF_MAX_TOTAL_UPLOAD_MB` | No | `100` | Max total upload size (MB) |

## Usage

### User Page
1. Open `http://127.0.0.1:8000` in your browser
2. The shared library table shows available documents
3. Type a question and press Enter or click Send
4. Click on source citations to expand quotes

### Admin Page
1. Open `http://127.0.0.1:8000/admin.html`
2. Log in with any username and the configured admin password
3. Upload PDFs using the upload zone (drag-and-drop or click to select)
4. Click "Publish to Library" to process and index the documents
5. Use the chat section to ask questions about uploaded documents
6. Delete documents from the library table as needed

### Stopping the Application
- Run `stop-app.bat`, or
- Close the server terminal window, or
- Press `Ctrl+C` in the terminal running uvicorn

## Testing

```bash
# Activate virtual environment first
pip install pytest

# Run backend tests
pytest backend/tests/ -v

# Run all tests
pytest -v
```

## Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError` on startup | Run `pip install -r requirements.txt` |
| "Missing .env values" error | Check all required variables in `.env` |
| Upload fails with 401 | Log out and log in again; token may be expired |
| No documents in library | An admin must upload PDFs first |
| ChromaDB errors | Delete `data/chromadb/` and re-upload documents |
| Port 8000 in use | Run `stop-app.bat` or change the port in `start-app.bat` |

## API Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/health` | No | Health check |
| `POST` | `/auth/login` | No | Admin login |
| `POST` | `/auth/logout` | No | Logout (stateless) |
| `GET` | `/documents/` | No | List library documents |
| `POST` | `/documents/` | Admin | Upload PDFs |
| `DELETE` | `/documents/{id}` | Admin | Delete a document |
| `POST` | `/chat/` | No | Ask a question |
