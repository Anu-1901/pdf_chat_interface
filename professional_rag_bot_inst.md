# STAGE 1: Create Professional RAG Skills and Agent

## 1. Objective
Prepare a skill-first architecture to upgrade the existing
PDF chatbot into a professional Bosch-branded RAG application.

## 2. Reuse Existing Skills
Inspect `.github/skills/` and reuse:
- `fastapi-backend`: FastAPI, Pydantic v2, routers, pytest.
- `bosch-vanilla-web-app`: Bosch HTML/CSS/JS, fonts,
  supergraphic, and design tokens.

Preserve existing skills without modification.

## 3. Target Application Architecture

### Frontend
- Two Bosch-branded pages: Admin and User.
- Responsive vanilla HTML/CSS/JS.
- Frontend served directly through FastAPI.

### Backend and Authentication
- Modular FastAPI backend with Pydantic v2.
- Admin login: any nonempty username, exact password from `.env`.
- Secure sessions, logout, and protected admin APIs.
- Public users require no authentication.

### RAG Features
- Admin uploads multiple PDFs and chats with documents.
- Public users chat with shared PDFs without upload access.
- LangChain standard retriever with PDF chunking.
- Persistent local ChromaDB with embeddings.
- Grounded answers with document/page citations.

## 4. Create Project Skills
Create project-specific skills inside `.github/skills/`:
- `professional-rag-architecture`
- `rag-document-pipeline`
- `rag-authentication`

Follow existing SKILL.md standards, YAML frontmatter,
activation conditions, and reusable instructions.

Avoid duplicating existing skills.

## 5. Create Agent
Create `.github/agents/professional_rag_bot.agent.md`.

The agent must discover and follow all relevant skills,
coordinate frontend/backend/RAG development, enforce
security and testing, and preserve existing functionality.

## 6. Validation
Validate skill structure and agent configuration.
Deliver skills and agent only.

Do not implement application code in Stage 1.


-------------------------------

# STAGE 2: Build Professional PDF RAG Application

## 1. Objective
Use `professional_rag_bot` and all Stage 1 skills
to upgrade the existing PDF chatbot.

Preserve existing functionality and reusable code.

## 2. Application Features

### Admin Page
- Password-protected login using `.env`.
- Accept any nonempty username; validate password exactly.
- Secure sessions and logout.
- Upload multiple PDFs into persistent local ChromaDB.
- Chat across all uploaded documents.

### User Page
- Public access without authentication.
- Chat with shared PDF documents.
- No upload or administrative permissions.

## 3. Architecture
- Bosch-branded vanilla HTML/CSS/JS frontend.
- Modular FastAPI backend with Pydantic v2.
- Serve frontend directly through FastAPI.
- LangChain retriever, embeddings, and PDF chunking.
- Persistent ChromaDB with document/page citations.
- Secure APIs and centralized error handling.

## 4. Automated Installation and Startup
Create three Windows batch files:

- `install-app.bat`: Check Python, create virtual environment,
  install requirements, and prepare `.env` without overwriting it.

- `start-app.bat`: Activate environment, start FastAPI,
  wait until ready, and automatically open the browser.

- `stop-app.bat`: Gracefully stop the application.

Avoid Node.js/npm unless required.

## 5. Documentation
Create `APPLICATION_GUIDE.md` and update `README.md`.

Include:
- Application overview and major features.
- Architecture and project structure.
- Frontend/backend requirements.
- Exact Windows installation and startup commands.
- Environment configuration and troubleshooting.

## 6. Testing
- Validate admin authentication and upload restrictions.
- Test PDF retrieval and source citations.
- Verify ChromaDB persistence after restart.
- Test installation and startup scripts.
- Add pytest tests.

## Expected Result
A functional Bosch-branded PDF RAG application.

Users should only need to:
1. Run install-app.bat once.
2. Configure `.env`.
3. Double-click start-app.bat.
4. Access the application automatically.

