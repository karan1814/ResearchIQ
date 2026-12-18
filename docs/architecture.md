# Architecture

```mermaid
flowchart LR
  Browser[React + Vite workspace] -->|REST / JSON| API[FastAPI]
  API --> SQL[(PostgreSQL 17 + pgvector)]
  API --> Files[Private local PDF storage]
  API --> Embed[Sentence Transformers\nall-MiniLM-L6-v2]
  API --> LLM[OpenAI Responses API\noptional API key]
```

The browser calls the FastAPI API for live library statistics, uploads, search, and chat. The API stores metadata, messages, chunks, and 384-dimensional vectors in PostgreSQL. Uploaded PDFs are saved under the configured storage directory, outside public frontend assets. Embedding model initialization is lazy and cached per process. Database schema changes are managed with Alembic.

## Processing

```mermaid
flowchart TD
  U[PDF upload] --> V{Extension, size, signature valid?}
  V -->|No| R[HTTP validation error]
  V -->|Yes| S[Write UUID-named file privately]
  S --> E[Extract page-aware text with PyMuPDF]
  E --> X{Extractable text?}
  X -->|No| F[Record failed status]
  X -->|Yes| C[Overlapping character chunks]
  C --> M[Batch normalized 384D embeddings]
  M --> P[Persist chunks and mark completed]
```
