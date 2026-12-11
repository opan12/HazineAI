from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.app.application.use_cases.get_cash_flow import (
    CashFlowQuery,
    CashFlowSummaryResult,
)


class AgentRequest(BaseModel):
    """Validated input shared by orchestration nodes."""

    model_config = ConfigDict(extra="forbid")

    query: str = Field(min_length=1, max_length=2_000)
    cash_flow: CashFlowQuery | None = None
    user_id: str | None = Field(default=None, max_length=128)


class AgentState(BaseModel):
    """Serializable state passed between LangGraph-compatible nodes."""

    model_config = ConfigDict(extra="forbid")

    request: AgentRequest
    route: Literal["cash_flow", "unsupported"] = "cash_flow"
    tool_result: CashFlowSummaryResult | None = None
    analysis: dict[str, object] | None = None
    risk: dict[str, object] | None = None
    approval_required: bool = False
    approved: bool = False
    response: str | None = None
    events: list[str] = Field(default_factory=list)


def default_cash_flow_query() -> CashFlowQuery:
    today = date.today()
    return CashFlowQuery(start_date=today, end_date=today)
