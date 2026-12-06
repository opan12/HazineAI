from __future__ import annotations

from pathlib import Path

from backend.app.application.services.chunking_service import DocumentChunk
from backend.app.core.config import settings


class ChromaStore:
    """ChromaDB adapter for storing and searching document chunks."""

    def __init__(
        self,
        persist_path: str = settings.RAG_VECTOR_STORE_PATH,
        collection_name: str = settings.RAG_COLLECTION_NAME,
    ) -> None:
        self.persist_path = Path(persist_path)
        self.collection_name = collection_name
        self._collection = None

    def _get_collection(self):
        if self._collection is None:
            try:
                import chromadb
            except ImportError as exc:
                raise RuntimeError("Vector store için chromadb kurulmalıdır.") from exc
            self.persist_path.mkdir(parents=True, exist_ok=True)
            client = chromadb.PersistentClient(path=str(self.persist_path))
            self._collection = client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def upsert(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
    ) -> int:
        if len(chunks) != len(embeddings):
            raise ValueError("Chunk ve embedding sayıları eşleşmelidir.")
        if not chunks:
            return 0
        self._get_collection().upsert(
            ids=[chunk.chunk_id for chunk in chunks],
            documents=[chunk.content for chunk in chunks],
            embeddings=embeddings,
            metadatas=[chunk.metadata for chunk in chunks],
        )
        return len(chunks)

    def search(
        self,
        query_embedding: list[float],
        *,
        top_k: int = settings.RAG_TOP_K,
        where: dict | None = None,
    ) -> list[dict]:
        if top_k <= 0:
            raise ValueError("top_k sıfırdan büyük olmalıdır.")
        query_parameters = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
            "include": ["documents", "metadatas", "distances"],
        }
        if where:
            query_parameters["where"] = where
        result = self._get_collection().query(**query_parameters)
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        return [
            {
                "content": content,
                "metadata": metadata,
                "distance": distance,
            }
            for content, metadata, distance in zip(
                documents, metadatas, distances, strict=True
            )
        ]
