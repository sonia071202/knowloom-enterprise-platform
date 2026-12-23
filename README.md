# KnowLoom — Enterprise Knowledge Platform

KnowLoom is the full-stack evolution of the Intelligent Enterprise Knowledge Assistant (IEKA): a multi-user document intelligence workspace that answers questions using evidence retrieved from uploaded files.

## Stack

- Frontend: React, TypeScript, Vite, Nginx
- API: Python, FastAPI
- Generation: Google Gemini Flash API
- RAG: Sentence Transformers embeddings + ChromaDB semantic retrieval
- Persistence: PostgreSQL for users, document metadata and conversation history
- Infrastructure: Docker Compose with persistent service volumes
- CI: Python compilation and frontend production build checks

## Current capabilities

- Register and sign in with email/password (Argon2 password hashing and signed access tokens).
- Upload multiple PDF, DOCX and TXT documents.
- Extract PDF text page by page; chunk text with overlap and retain source metadata.
- Embed passages locally on CPU and index them in ChromaDB.
- Ask questions across your own indexed documents and receive Gemini-generated answers with source snippets and page references.
- Persist document records and conversation history in PostgreSQL.
- Isolate retrieval by account owner; users cannot query another account's document vectors through the API.
- Run the web app, API, PostgreSQL and ChromaDB using Docker Compose.

## Run with Docker

Prerequisites: Docker Desktop with Docker Compose.

1. Copy .env.example to .env.
2. Set a strong POSTGRES_PASSWORD, a long random JWT_SECRET, and your GEMINI_API_KEY. Keep this file private.
3. From the repository root run: docker compose up --build
4. Open the app at http://localhost:8080. API health is at http://localhost:8000/health and interactive API docs at http://localhost:8000/docs.

The first build downloads Python dependencies and the embedding model. On an 8 GB RAM machine, allow extra time for the first build and avoid running many memory-heavy applications simultaneously.

## Repository layout

- platform/frontend — React user interface
- platform/backend — FastAPI API, document extraction, embeddings and RAG
- docker-compose.yml — local multi-service deployment

## Security and project status

This is an actively developed portfolio MVP, not a production-ready enterprise service. Authentication and account-scoped document retrieval are implemented, but public deployment still needs database migrations, rate limiting, password reset/email verification, token revocation, document sharing roles, background ingestion, malware scanning, retrieval evaluation, security tests, monitoring, HTTPS and managed secrets.

Do not upload confidential documents to an untrusted deployment. Never commit .env or expose PostgreSQL/ChromaDB ports publicly in production.

## Product identity

KnowLoom — Knowledge, connected. KnowLoom is a separate project and repository from the original IEKA application.
