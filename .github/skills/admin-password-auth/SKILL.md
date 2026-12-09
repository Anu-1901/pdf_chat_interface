---
name: admin-password-auth
description: simple password-based admin authentication using environment variables. Use when implementing login forms, session management, and role-based access for admin vs public user pages.
---
# Admin Password Authentication

## When to Use
- Building a two-page application with admin (authenticated) and user (public) access.
- Implementing password-protected login without an external identity provider.
- Managing secure sessions with JWT tokens for API-based backends.

## Architecture

Admin authentication uses a single shared password stored in `.env`. Any username is accepted; only the password must match exactly. Public user pages require no authentication.

## Procedure
1. Read `ADMIN_PASSWORD` from environment variables via `pydantic-settings`.
2. Accept any username on the login form; validate only the password.
3. On successful login, issue a JWT token with configurable expiration (default: 24 hours).
4. Store `JWT_SECRET_KEY` in `.env` for token signing; generate a strong random value.
5. Protect admin-only endpoints with a FastAPI dependency that validates the JWT from the `Authorization: Bearer <token>` header.
6. Provide a `/auth/login` POST endpoint accepting `{"username": "...", "password": "..."}`.
7. Provide a `/auth/logout` POST endpoint that instructs the client to discard the token.
8. Return `401 Unauthorized` for missing or invalid tokens on protected endpoints.
9. The frontend stores the token in `sessionStorage` (cleared on tab close) and includes it in API requests.

## Configuration
```dotenv
ADMIN_PASSWORD="changeme"
JWT_SECRET_KEY="your-random-secret-key-here"
JWT_EXPIRATION_HOURS="24"
```

## Rules
- Never hard-code the admin password or JWT secret in source code.
- Never log or return the password in API responses.
- Use `bcrypt` or constant-time comparison (`hmac.compare_digest`) for password verification.
- JWT tokens must have an expiration claim (`exp`).
- The user page must be fully functional without any authentication.
- Admin endpoints must reject requests without a valid token with 401, not redirect.
- Store tokens only in `sessionStorage`, never `localStorage`, to limit exposure.
- Include `JWT_SECRET_KEY` and `ADMIN_PASSWORD` in `.env_example` with placeholder values.

## Acceptance Checks
- Login with correct password returns a valid JWT token.
- Login with wrong password returns 401.
- Admin API calls without a token return 401.
- Admin API calls with an expired token return 401.
- User/public endpoints work without any authentication.
- The password is never visible in logs, responses, or source code.
