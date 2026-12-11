from datetime import date

from pydantic import BaseModel, ConfigDict

from backend.app.application.agents.state import AgentState
from backend.app.application.use_cases.get_cash_flow import CashFlowQuery


class AgentCashFlowRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str
    start_date: date
    end_date: date
    currency: str = "TRY"
    user_id: str | None = None


class AgentRunResponse(BaseModel):
    state: AgentState
    approval_id: str | None = None


def to_query(request: AgentCashFlowRequest) -> CashFlowQuery:
    return CashFlowQuery(
        start_date=request.start_date,
        end_date=request.end_date,
        currency=request.currency,
    )
