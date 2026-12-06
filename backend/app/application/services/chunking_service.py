from __future__ import annotations

from dataclasses import dataclass

from backend.app.application.services.document_service import Document
from backend.app.core.config import settings


@dataclass(frozen=True)
class DocumentChunk:
    """A retrievable text fragment with its source metadata."""

    chunk_id: str
    document_id: str
    content: str
    metadata: dict[str, str | int]


class ChunkingService:
    def __init__(
        self,
        chunk_size: int = settings.RAG_CHUNK_SIZE,
        chunk_overlap: int = settings.RAG_CHUNK_OVERLAP,
    ) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size sıfırdan büyük olmalıdır.")
        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap, chunk_size değerinden küçük olmalıdır.")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_documents(self, documents: list[Document]) -> list[DocumentChunk]:
        chunks: list[DocumentChunk] = []
        for document in documents:
            text = document.content.strip()
            if not text:
                continue

            starts = self._chunk_ranges(text)
            total = len(starts)
            for index, (start, end) in enumerate(starts):
                metadata = {
                    **document.metadata,
                    "chunk_index": index,
                    "chunk_count": total,
                }
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"{document.document_id}-chunk-{index}",
                        document_id=document.document_id,
                        content=text[start:end],
                        metadata=metadata,
                    )
                )
        return chunks

    def _chunk_ranges(self, text: str) -> list[tuple[int, int]]:
        ranges: list[tuple[int, int]] = []
        start = 0
        length = len(text)
        step = self.chunk_size - self.chunk_overlap

        while start < length:
            end = min(start + self.chunk_size, length)
            if end < length:
                boundary = text.rfind("\n", start + 1, end)
                if boundary <= start:
                    boundary = text.rfind(" ", start + 1, end)
                if boundary >= start + (self.chunk_size // 2):
                    end = boundary
            ranges.append((start, end))
            if end == length:
                break
            start = max(end - self.chunk_overlap, start + 1)
        return ranges
