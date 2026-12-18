# ResearchIQ

ResearchIQ is a local academic paper workspace for uploading PDFs, preserving page-aware passages, searching a research library, and asking evidence-grounded questions.

## Status

The MVP supports PDF extraction, embeddings, pgvector retrieval, evidence-linked chat, live library statistics, and paper summaries. The database migration, real PDF indexing/search, API health endpoints, backend tests, and frontend production build have been verified. Answer generation requires an OpenAI API key; a complete LLM-backed conversation has not been verified. See [development log](docs/development-log.md) for details.

## Local setup

1. Copy `backend/.env.example` to `backend/.env`; configure your database URL and (optionally) an OpenAI API key. The local Compose defaults use the same database/user/password shown in that example.
2. Start the isolated PostgreSQL 17/pgvector database with `docker compose up -d db`.
3. In PowerShell: `cd backend; py -3.12 -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt; alembic upgrade head; uvicorn app.main:app --reload`.
4. In another PowerShell: `cd frontend; npm install; npm run dev`.

API docs are served at `http://localhost:8000/docs`; frontend at `http://localhost:5173`.

See [architecture](docs/architecture.md), [RAG pipeline](docs/rag-pipeline.md), [database schema](docs/database-schema.md), [API documentation](docs/api-documentation.md), and [testing](docs/testing.md).
