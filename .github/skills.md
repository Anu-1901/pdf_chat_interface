# Reusable Skills Index

Each feature is isolated under `skills/<skill-name>/SKILL.md`. Coding assistants should identify and review every skill relevant to the task, following the skill-first workflow in the applicable agent (`agents/pdf-chat.agent.md` for the Streamlit application, `agents/professional_rag_bot.agent.md` for the FastAPI + vanilla frontend application) before changing application code.

| Skill | Responsibility | Primary output |
|---|---|---|
| `pdf-upload-validation` | Accept and validate a bounded set of PDFs safely | Validated file records and stable set ID |
| `pdf-text-extraction` | Extract per-file, page-aware text and detect unusable scans | `PageRecord[]` with document provenance |
| `document-chunking` | Create retrieval chunks without losing document or page provenance | `Chunk[]` |
| `vector-indexing` | Build and cache a combined multi-PDF semantic index | Retriever/index handle |
| `pdf-question-answering` | Retrieve evidence across files and produce context-only answers | Draft answer with chunk citations |
| `source-citation-rendering` | Verify exact filename, page, and verbatim quote references | Final grounded `Answer` |
| `streamlit-chat-ui` | Manage multiple uploads, readiness, chat history, reset, sources, and errors | Streamlit interaction flow |
| `pdf-chat-quality-checks` | Validate cross-document retrieval, security, citation fidelity, and UX | Pass/fail report |
| `bosch-llm-farm` | Configure Bosch chat and embedding clients securely | Reusable authenticated model clients |
| `user-authentication` | Authenticate users and enforce admin/user library permissions | Verified OIDC identity and server-side role policy |
| `fastapi-backend` | Scaffold and implement clean FastAPI backends for MVPs and POCs | Modular REST API with Pydantic schemas, routers, and tests |
| `bosch-vanilla-web-app` | Generate Bosch-branded vanilla HTML/CSS/JS web applications | Production-ready `index.html`, `styles.css`, `app.js` with brand assets |
| `chromadb-vector-store` | Persist PDF embeddings in a local ChromaDB collection for durable retrieval | Persistent vector store with collection lifecycle management |
| `admin-password-auth` | Simple password-based admin authentication with JWT sessions | Login/logout endpoints, protected admin routes, public user access |
| `professional-rag-architecture` | Define two-page FastAPI + vanilla frontend structure, module boundaries, and integration contracts | Project layout, configuration contract, static file serving |
| `rag-document-pipeline` | Orchestrate upload through extraction, chunking, embedding, and ChromaDB persistence | Fully indexed documents with pipeline-level error handling |
| `rag-authentication` | Integrate password auth with FastAPI route protection and frontend session management | Protected admin endpoints, public user access, session flow |

## Cross-assistant conventions
- `SKILL.md` is the entry point for each skill.
- Prepare and review relevant skill guidance before implementing application changes; update or create a skill first if its workflow does not cover the requested behavior.
- Follow imperative rules and shared contracts exactly.
- Keep libraries replaceable behind small interfaces; do not couple every skill to one LLM vendor.
- Make the smallest scoped change possible and run the relevant checks afterward.
- If a requested behavior crosses skills, update each affected skill rather than hiding responsibilities in one folder.
