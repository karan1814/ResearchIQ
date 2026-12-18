# Database schema

```mermaid
erDiagram
  USERS { uuid id PK; string email; datetime created_at; datetime updated_at }
  RESEARCH_PAPERS { uuid id PK; string title; string original_filename; text file_path; string processing_status; int page_count }
  PAPER_CHUNKS { uuid id PK; uuid paper_id FK; int chunk_index; text content; int page_start; int page_end; vector embedding }
  CONVERSATIONS { uuid id PK; string title; datetime created_at; datetime updated_at }
  MESSAGES { uuid id PK; uuid conversation_id FK; string role; text content; jsonb sources; datetime created_at }
  RESEARCH_PAPERS ||--o{ PAPER_CHUNKS : contains
  CONVERSATIONS ||--o{ MESSAGES : contains
```

Alembic revision `0001_initial` creates the vector extension and all five tables. Revision `0002_message_sources` adds JSONB provenance to messages so citations remain available when conversations are reopened. Paper chunks have a unique `(paper_id, chunk_index)` constraint, a paper foreign key with cascade delete, a 384-dimension vector, and a cosine HNSW index. Messages likewise cascade with conversation deletion. No user authentication is wired into this single-user local MVP.
