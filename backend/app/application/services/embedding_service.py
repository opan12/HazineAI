from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol, cast

from backend.app.core.config import settings


class _EmbeddingArray(Protocol):
    def tolist(self) -> list[list[float]]: ...


class _EmbeddingModel(Protocol):
    def encode(
        self,
        texts: Sequence[str],
        *,
        normalize_embeddings: bool,
        convert_to_numpy: bool,
        show_progress_bar: bool,
    ) -> _EmbeddingArray: ...


class EmbeddingService:
    """Creates multilingual embeddings lazily so API startup stays lightweight."""

    def __init__(
        self,
        model_name: str = settings.RAG_EMBEDDING_MODEL,
        model: _EmbeddingModel | None = None,
    ) -> None:
        if not model_name.strip():
            raise ValueError("Embedding model adı boş olamaz.")
        self.model_name = model_name
        self._model = model

    def _get_model(self) -> _EmbeddingModel:
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as exc:
                raise RuntimeError(
                    "Embedding için sentence-transformers kurulmalıdır."
                ) from exc
            self._model = cast(_EmbeddingModel, SentenceTransformer(self.model_name))
        return self._model

    @staticmethod
    def _validate_texts(texts: Sequence[str]) -> list[str]:
        validated_texts = list(texts)
        if any(not isinstance(text, str) for text in validated_texts):
            raise TypeError("Embedding metinleri yalnızca string olabilir.")
        if any(not text.strip() for text in validated_texts):
            raise ValueError("Embedding metni boş olamaz.")
        return validated_texts

    @staticmethod
    def _validate_embedding_vectors(
        vectors: list[list[float]],
        expected_count: int,
    ) -> list[list[float]]:
        if len(vectors) != expected_count:
            raise RuntimeError(
                "Embedding çıktısı ile metin sayısı eşleşmiyor."
            )
        if not vectors or not vectors[0]:
            raise RuntimeError("Embedding vektörü boş olamaz.")

        dimension = len(vectors[0])
        if any(len(vector) != dimension for vector in vectors):
            raise RuntimeError("Embedding vektör boyutları eşleşmiyor.")

        return [
            [float(value) for value in vector]
            for vector in vectors
        ]

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []

        validated_texts = self._validate_texts(texts)
        embeddings = self._get_model().encode(
            validated_texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return self._validate_embedding_vectors(
            embeddings.tolist(),
            len(validated_texts),
        )

    def embed_query(self, text: str) -> list[float]:
        if not isinstance(text, str):
            raise TypeError("Sorgu metni string olmalıdır.")
        if not text.strip():
            raise ValueError("Sorgu metni boş olamaz.")
        return self.embed_documents([text])[0]
