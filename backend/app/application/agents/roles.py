from decimal import Decimal

from backend.app.application.agents.state import AgentState
from backend.app.application.use_cases.get_cash_flow import (
    CashFlowQuery,
    CashFlowSummaryResult,
    GetCashFlowUseCase,
)


class DataAccessAgent:
    """Agent responsible only for validated financial data access."""

    def __init__(self, cash_flow_use_case: GetCashFlowUseCase) -> None:
        self.cash_flow_use_case = cash_flow_use_case

    def fetch_cash_flow(self, query: CashFlowQuery) -> CashFlowSummaryResult:
        return self.cash_flow_use_case.execute_query(query)


class FinancialAnalysisAgent:
    """Agent responsible for deterministic financial calculations."""

    def analyze(self, result: CashFlowSummaryResult) -> dict[str, object]:
        inflow = result.total_inflow
        return {
            "net_cash_flow": result.net_cash_flow,
            "inflow_coverage": (inflow - result.total_outflow) / inflow
            if inflow
            else Decimal("0"),
        }


class RiskAnalysisAgent:
    """Agent responsible for risk classification and approval policy input."""

    def assess(self, result: CashFlowSummaryResult) -> dict[str, object]:
        if result.net_cash_flow < 0:
            return {"level": "high", "reason": "net_cash_flow_negative"}
        if result.total_inflow and result.total_outflow > result.total_inflow * Decimal("0.9"):
            return {"level": "medium", "reason": "low_cash_buffer"}
        return {"level": "low", "reason": "cash_buffer_positive"}
