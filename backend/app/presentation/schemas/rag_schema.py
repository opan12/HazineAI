from pydantic import BaseModel, Field

from backend.app.core.config import settings


class RagIndexResponse(BaseModel):
    indexed_chunks: int


class RagQueryRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=settings.RAG_TOP_K, ge=1, le=20)


class RagSourceResponse(BaseModel):
    content: str
    metadata: dict[str, str | int]
    distance: float


class RagQueryResponse(BaseModel):
    query: str
    answer: str | None = None
    results: list[RagSourceResponse]
