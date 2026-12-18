# Testing and verification

Run backend checks from `backend`: `python -m pytest -q`. Build the UI from `frontend`: `npm run build`. For full integration verification, start the isolated database, run `alembic upgrade head`, start the API and Vite UI, upload a text-based academic PDF, search it, ask a grounded question, inspect the returned source passages, and restart the services to confirm persistence.

## Verified in the current workspace

- Python 3.12.10; backend dependencies installed in `backend/.venv`.
- `pytest`: 2 passed. Python source compilation completed.
- Docker Desktop PostgreSQL 17 with pgvector 1.0.0 is healthy on port 5433.
- Alembic `0001_initial` and `0002_message_sources` applied; all five application tables and the vector extension are present.
- API `/health` reports connected; `/api/papers/stats` returns live counts.
- A temporary real 15-page arXiv paper was extracted, embedded, stored, and semantically searched. Relevant passages and page ranges were returned. The test paper and its test conversation were then deleted; the database is empty.
- Empty-scope chat returns the explicit insufficient-evidence response.
- Frontend `npm run build` succeeds.

Not verified: OpenAI-backed answers and summaries (no API key configured), user-facing browser workflow, persistence across an application restart, and GitHub push. Do not represent these as complete verification.
