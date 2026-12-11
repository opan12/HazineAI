from uuid import uuid4

from fastapi import APIRouter, HTTPException

from backend.app.application.agents.evaluation_dataset import build_production_orchestrator
from backend.app.application.agents.state import AgentRequest
from backend.app.core.config import settings
from backend.app.infrastructure.approvals.store import (
    ApprovalStore,
    DatabaseApprovalStore,
)
from backend.app.presentation.schemas.agent import (
    AgentCashFlowRequest,
    AgentRunResponse,
    to_query,
)


router = APIRouter(prefix="/api/agent", tags=["Agent"])


def _build_approval_store() -> ApprovalStore | DatabaseApprovalStore:
    if settings.APPROVAL_STORE_BACKEND.casefold() == "sqlserver":
        from backend.app.infrastructure.database.connection import engine

        return DatabaseApprovalStore(
            engine,
            table_name=settings.APPROVAL_STORE_TABLE,
        )
    return ApprovalStore(settings.APPROVAL_STORE_PATH)


_approval_store = _build_approval_store()


@router.post("/cash-flow", response_model=AgentRunResponse)
def run_cash_flow_agent(request: AgentCashFlowRequest) -> AgentRunResponse:
    orchestrator = build_production_orchestrator()
    agent_request = AgentRequest(
        query=request.query,
        cash_flow=to_query(request),
        user_id=request.user_id,
    )
    state = orchestrator.run(agent_request)
    approval_id = None
    if state.approval_required and not state.approved:
        approval_id = str(uuid4())
        _approval_store.save(approval_id, agent_request)
    return AgentRunResponse(state=state, approval_id=approval_id)


@router.post("/approvals/{approval_id}", response_model=AgentRunResponse)
def approve_cash_flow(approval_id: str) -> AgentRunResponse:
    agent_request = _approval_store.pop(approval_id)
    if agent_request is None:
        raise HTTPException(status_code=404, detail="Onay isteği bulunamadı veya süresi doldu.")
    state = build_production_orchestrator().run(agent_request, approved=True)
    return AgentRunResponse(state=state)
