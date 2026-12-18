# RAG pipeline

```mermaid
flowchart TD
  Q[Question] --> V[Validate input]
  V --> E[Embed with all-MiniLM-L6-v2]
  E --> R[Cosine search in pgvector]
  R --> C[Build evidence from retrieved chunks]
  C --> G[OpenAI Responses API]
  G --> A[Answer and actual source passages]
  A --> UI[Inspect source title, page range, passage]
```

Search only includes papers marked completed. Chat stores the user and assistant messages, retrieves configured top-k passages, and includes a limited recent history for follow-ups. The generation prompt requires ordinal citations tied to the supplied passage list; titles and page ranges shown by the UI come from retrieved database rows. With no matches, the API returns an explicit insufficient-evidence answer without calling the LLM. Generation requires `OPENAI_API_KEY`; search and upload do not depend on it.

Similarity is cosine based and vectors are normalized. The initial chunking defaults are 800 characters with 150 character overlap, retaining start and end page. OCR is not included; image-only scans are rejected as non-extractable rather than marked completed.
