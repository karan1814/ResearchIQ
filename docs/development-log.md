# Development log

## Initial implementation

- Verified an otherwise empty workspace on `main`, with origin configured as `https://github.com/karan1814/ResearchIQ.git`.
- Found Python 3.12.10, Node 26.15.0, npm 11.2.0, Docker CLI 29.7.2, and Compose v5.3.1.
- Docker Engine was initially denied in the restricted process but became accessible with approved elevated access. GitHub remote returned no refs during the connectivity check; push status remains to be checked after commit.
- Built modular FastAPI services, SQLAlchemy models, explicit Alembic schema revision, PDF extraction, chunking, embeddings, vector search, and evidence-linked chat.
- Built a React/Vite responsive dashboard, library, semantic search and chat interface.
- Installed backend dependencies in an isolated Python 3.12 virtual environment and frontend packages in npm.
- Started the dedicated PostgreSQL 17/pgvector container on port 5433 and applied Alembic revisions `0001_initial` and `0002_message_sources`; verified tables, vector 1.0.0, and migration state.
- Backend tests: 2 passed. Python compilation passed. Frontend production build passed.
- API health and live paper statistics passed. A temporary 15-page academic PDF completed extraction and embedding; semantic search returned relevant page-aware passages. The temporary PDF and test conversation were deleted; no test papers or conversations remain.
- Verified the no-evidence chat response. OpenAI answer generation and summaries still need a valid API key. Complete browser-level verification and persistence after a full restart are not yet confirmed.
- Created root commit `1000cf4` on `main` and pushed it to `origin/main`.
