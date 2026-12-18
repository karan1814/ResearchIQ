# API

Interactive OpenAPI documentation is available at `/docs` when the API runs.

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | API and database status |
| GET | `/api/papers` | List papers |
| GET | `/api/papers/stats` | Live library counts |
| POST | `/api/papers/upload` | Multipart PDF upload and indexing |
| GET | `/api/papers/{id}` | Paper metadata |
| POST | `/api/papers/{id}/summary` | Structured evidence-grounded summary (requires OpenAI key) |
| DELETE | `/api/papers/{id}` | Delete paper, chunks, and private PDF |
| POST | `/api/papers/search` | Semantic search (`query`, optional `top_k`, `paper_ids`) |
| POST | `/api/chat` | Question, optional conversation id and paper id scope |
| GET | `/api/chat/conversations` | Recent conversation list |
| GET | `/api/chat/conversations/{id}` | Conversation history |

Chat replies include `answer`, `conversation_id`, and `sources`; each source contains the real paper id/title, page range, chunk content, and similarity score. Retrieved source metadata is stored with assistant messages and included when a conversation is reopened.
