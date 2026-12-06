from __future__ import annotations

import unicodedata
from pathlib import Path

from backend.app.application.services.chunking_service import ChunkingService
from backend.app.application.services.document_service import DocumentService
from backend.app.application.services.embedding_service import EmbeddingService
from backend.app.infrastructure.vector_store.chroma_store import ChromaStore


class RagService:
    MONTH_ALIASES = {
        "ocak": "Jan-2025",
        "şubat": "Feb-2025",
        "subat": "Feb-2025",
        "mart": "Mar-2025",
        "nisan": "Apr-2025",
        "mayıs": "May-2025",
        "mayis": "May-2025",
        "haziran": "Jun-2025",
        "temmuz": "Jul-2025",
        "ağustos": "Aug-2025",
        "agustos": "Aug-2025",
        "eylül": "Sep-2025",
        "eylul": "Sep-2025",
        "ekim": "Oct-2025",
        "kasım": "Nov-2025",
        "kasim": "Nov-2025",
        "aralık": "Dec-2025",
        "aralik": "Dec-2025",
    }

    def __init__(
        self,
        document_service: DocumentService | None = None,
        chunking_service: ChunkingService | None = None,
        embedding_service: EmbeddingService | None = None,
        vector_store: ChromaStore | None = None,
    ) -> None:
        self.document_service = document_service or DocumentService()
        self.chunking_service = chunking_service or ChunkingService()
        self.embedding_service = embedding_service or EmbeddingService()
        self.vector_store = vector_store or ChromaStore()

    def index_csv(self, file_path: str | Path) -> int:
        documents = self.document_service.load_csv(file_path)
        chunks = self.chunking_service.split_documents(documents)
        embeddings = self.embedding_service.embed_documents(
            [chunk.content for chunk in chunks]
        )
        return self.vector_store.upsert(chunks, embeddings)

    def retrieve(self, query: str, *, top_k: int) -> list[dict]:
        query_embedding = self.embedding_service.embed_query(query)
        filters = self._query_filters(query)
        return self.vector_store.search(
            query_embedding,
            top_k=top_k,
            where=self._to_chroma_where(filters),
        )

    def answer_for(self, query: str, results: list[dict]) -> str | None:
        filters = self._query_filters(query)
        normalized_query = query.casefold()
        asks_for_amount = any(
            phrase in normalized_query
            for phrase in ("ne kadar", "toplam", "kaç", "kac")
        )
        if not (asks_for_amount and filters.get("month") and filters.get("subcategory")):
            return None
        total_inflow = sum(
            float(result["metadata"].get("cash_inflow", "0") or 0)
            for result in results
        )
        return (
            f"{filters['month']} döneminde {filters['subcategory']} "
            f"için toplam nakit girişi {total_inflow:.2f} olarak bulundu. "
            f"Kaynak kayıt sayısı: {len(results)}."
        )

    def _query_filters(self, query: str) -> dict[str, str]:
        normalized_query = self._normalize_query(query)
        filters: dict[str, str] = {}
        for alias, month in self.MONTH_ALIASES.items():
            if alias in normalized_query:
                filters["month"] = month
                break
        if "musteri" in normalized_query:
            if "tahsil" in normalized_query:
                filters["subcategory"] = "Customer Collections"
            elif "avans" in normalized_query:
                filters["subcategory"] = "Customer Advances"
        return filters

    @staticmethod
    def _normalize_query(query: str) -> str:
        normalized = unicodedata.normalize("NFKD", query.casefold())
        return "".join(
            character
            for character in normalized
            if not unicodedata.combining(character)
        )

    @staticmethod
    def _to_chroma_where(filters: dict[str, str]) -> dict | None:
        if not filters:
            return None
        clauses = [{key: value} for key, value in filters.items()]
        return clauses[0] if len(clauses) == 1 else {"$and": clauses}
