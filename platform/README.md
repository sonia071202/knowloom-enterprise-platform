# KnowLoom — Full-Stack Platform (in progress)

React + TypeScript frontend, FastAPI REST API, PostgreSQL metadata and chat history, ChromaDB semantic vector search, Sentence Transformers CPU embeddings, Gemini answer generation, and Docker Compose orchestration.

## Run locally with Docker

1. Install Docker Desktop.
2. Copy .env.example to .env. Set a strong POSTGRES_PASSWORD, a long random JWT_SECRET, and your Gemini API key.
3. From the repository root run: docker compose up --build
4. Open http://localhost:8080. API health: http://localhost:8000/health.

The first build downloads dependencies and the embedding model. Do not commit .env or use confidential documents in a public demo.

## Implemented in this starter

- Email/password registration and login using Argon2 password hashing and signed access tokens.
- Multiple PDF, DOCX and TXT uploads with page-aware PDF extraction and overlapping chunks.
- Chroma semantic indexing and per-account retrieval filters.
- Gemini answers with source labels, page references and supporting excerpts.
- PostgreSQL-backed document metadata and chat history.
- Docker Compose services and persistent data volumes.

## Remaining production work

This is a portfolio MVP, not production hardened. Add Alembic migrations, token refresh/revocation, email verification and password reset, rate limiting, malware scanning, document sharing and roles, background ingestion jobs, retention controls, retrieval evaluation datasets and metrics, security tests, structured logging and observability. Configure HTTPS and managed secrets at the host. Never expose PostgreSQL or Chroma publicly.
