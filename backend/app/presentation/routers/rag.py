from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException

from backend.app.application.services.rag_service import RagService
from backend.app.core.config import PROJECT_ROOT, settings
from backend.app.presentation.schemas.rag_schema import (
    RagIndexResponse,
    RagQueryRequest,
    RagQueryResponse,
)


router = APIRouter(prefix="/api/rag", tags=["RAG"])


def get_rag_service() -> RagService:
    return RagService()


def _documents_path() -> Path:
    configured_path = Path(settings.RAG_DOCUMENTS_PATH)
    return configured_path if configured_path.is_absolute() else PROJECT_ROOT / configured_path


@router.post("/index/cash-flow", response_model=RagIndexResponse)
def index_cash_flow_document(
    rag_service: RagService = Depends(get_rag_service),
) -> RagIndexResponse:
    csv_path = _documents_path() / "cash_flow_transactions.csv"
    try:
        indexed_chunks = rag_service.index_csv(csv_path)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return RagIndexResponse(indexed_chunks=indexed_chunks)


@router.post("/query", response_model=RagQueryResponse)
def query_rag(
    request: RagQueryRequest,
    rag_service: RagService = Depends(get_rag_service),
) -> RagQueryResponse:
    try:
        results = rag_service.retrieve(request.query, top_k=request.top_k)
        answer = rag_service.answer_for(request.query, results)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return RagQueryResponse(query=request.query, answer=answer, results=results)
