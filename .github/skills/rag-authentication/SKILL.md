---
name: rag-authentication
description: implement password-based admin authentication and public user access for the professional RAG application, integrating admin-password-auth with FastAPI route protection, frontend session management, and the two-page admin/user access model.
---
# RAG Authentication

## When to Use
- Implementing or modifying admin login, logout, or session handling.
- Protecting admin-only API endpoints (upload, delete).
- Configuring frontend authentication flow on the admin page.
- Ensuring user page works without authentication.
- Debugging authorization failures or token issues.

## Two-Page Access Model

### Admin Page (`admin.html`)
- Requires password authentication before any functionality is accessible.
- Login form accepts any nonempty username and validates the password against `ADMIN_PASSWORD` from `.env`.
- On successful login, the backend issues a JWT token; the frontend stores it in `sessionStorage`.
- All admin API calls include the token in the `Authorization: Bearer <token>` header.
- Logout clears `sessionStorage` and returns to the login form.
- Token expiration triggers re-authentication; the frontend detects 401 responses and shows the login form.

### User Page (`index.html`)
- Fully functional without any authentication.
- No login form, no token, no session management.
- Calls only public API endpoints (`GET /documents`, `POST /chat`).

## Backend Integration

### Protected Endpoints
- `POST /documents` (upload) — admin only.
- `DELETE /documents/{id}` — admin only.
- Any future admin-only endpoint.

### Public Endpoints
- `GET /health` — no auth.
- `GET /documents` (list) — no auth.
- `POST /chat` — no auth.
- `POST /auth/login` — no auth (this is the login endpoint itself).
- `POST /auth/logout` — no auth (stateless; just instructs client to discard token).

### FastAPI Dependency
Create a reusable `require_admin` dependency in `dependencies.py` that:
1. Extracts the JWT from the `Authorization` header.
2. Validates the token signature and expiration using `JWT_SECRET_KEY`.
3. Returns the decoded payload (username, expiration) on success.
4. Raises `HTTPException(status_code=401)` on missing, invalid, or expired tokens.

Apply `require_admin` to admin-only router functions via `Depends()`. Do not apply it globally.

## Frontend Session Flow

### Admin Page Login
1. Show only the login form on page load if no valid token exists in `sessionStorage`.
2. On form submit, `POST /auth/login` with `{"username": "...", "password": "..."}`.
3. On 200: store the token in `sessionStorage`, hide the login form, show admin controls.
4. On 401: show an error message on the login form without exposing the expected password.

### Admin Page Session Persistence
1. On page load, check `sessionStorage` for an existing token.
2. Validate the token by calling a protected endpoint (e.g., `GET /documents`).
3. If the token is valid, skip login and show admin controls directly.
4. If the token is expired or invalid (401), clear `sessionStorage` and show the login form.

### Admin Page Logout
1. Clear the token from `sessionStorage`.
2. Reset the page state: hide admin controls, show the login form, clear any uploaded file state.

### 401 Interception
1. Wrap all admin API calls in a handler that checks for 401 responses.
2. On 401: clear `sessionStorage`, show the login form, display a "Session expired" message.

## Cross-Skill Integration
This skill extends `admin-password-auth` with application-specific integration details:
- `admin-password-auth` defines password verification, JWT creation/validation, and the `/auth/login` and `/auth/logout` endpoint contracts.
- This skill defines which routes are protected, how the frontend manages sessions, and how the two-page access model works.
- `professional-rag-architecture` defines where auth code lives (`services/auth.py`, `dependencies.py`, `routers/auth.py`).

## Rules
- Never send the admin password in API responses, logs, or frontend code.
- Never trust client-side role claims; all authorization decisions are server-side via the JWT dependency.
- Never redirect unauthenticated admin API calls; return 401 with a JSON error body.
- Use `hmac.compare_digest` or `bcrypt` for password comparison; never use `==`.
- JWT tokens must include an `exp` claim.
- Use `sessionStorage` (not `localStorage`) so tokens are cleared when the browser tab closes.
- The user page must never import or reference admin authentication logic.
- Do not add middleware that blocks public endpoints; use per-route dependencies.

## Acceptance Checks
- Login with correct password returns a JWT token and grants access to admin controls.
- Login with wrong password returns 401 and shows an error without revealing the expected password.
- Login with empty username returns 422 (validation error).
- Admin API calls without a token return 401.
- Admin API calls with an expired token return 401, and the frontend shows the login form.
- Logout clears the token and returns to the login form.
- The user page loads and functions without any authentication.
- Closing and reopening the browser tab requires re-authentication (sessionStorage cleared).
- The password is never visible in network responses, browser storage, or server logs.
