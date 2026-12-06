from __future__ import annotations

from collections.abc import Sequence

from backend.app.core.config import settings


class EmbeddingService:
    """Creates multilingual embeddings lazily so API startup stays lightweight."""

    def __init__(self, model_name: str = settings.RAG_EMBEDDING_MODEL) -> None:
        self.model_name = model_name
        self._model = None

    def _get_model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as exc:
                raise RuntimeError(
                    "Embedding için sentence-transformers kurulmalıdır."
                ) from exc
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        embeddings = self._get_model().encode(
            list(texts),
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return embeddings.tolist()

    def embed_query(self, text: str) -> list[float]:
        if not text.strip():
            raise ValueError("Sorgu metni boş olamaz.")
        return self.embed_documents([text])[0]
