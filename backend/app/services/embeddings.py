from functools import lru_cache
import numpy as np
from app.core.config import settings

@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.embedding_model)

def embed(texts: list[str]) -> list[list[float]]:
    vectors = _model().encode(texts, normalize_embeddings=True, batch_size=32, show_progress_bar=False)
    vectors = np.asarray(vectors, dtype=np.float32)
    if vectors.ndim != 2 or vectors.shape[1] != 384:
        raise ValueError(f"Expected 384-dimensional embeddings, received {vectors.shape}")
    return vectors.tolist()
