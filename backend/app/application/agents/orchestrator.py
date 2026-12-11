from backend.app.application.agents.evaluation import AgentEvaluator
from backend.app.application.agents.guardrails import (
    PromptInjectionGuardrail,
    SensitiveDataRedactor,
)
from backend.app.application.agents.memory import AgentMemory
from backend.app.application.agents.roles import (
    DataAccessAgent,
    FinancialAnalysisAgent,
    RiskAnalysisAgent,
)
from backend.app.application.agents.state import AgentRequest, AgentState
from backend.app.application.use_cases.get_cash_flow import (
    CashFlowSummaryResult,
    GetCashFlowUseCase,
)
from backend.app.infrastructure.mcp.tool_registry import ControlledToolRegistry


class FinancialAgentOrchestrator:
    """LangGraph-compatible deterministic graph for treasury analysis."""

    def __init__(
        self,
        cash_flow_use_case: GetCashFlowUseCase,
        *,
        memory: AgentMemory | None = None,
        guardrail: PromptInjectionGuardrail | None = None,
    ) -> None:
        self.cash_flow_use_case = cash_flow_use_case
        self.data_access_agent = DataAccessAgent(cash_flow_use_case)
        self.analysis_agent = FinancialAnalysisAgent()
        self.risk_agent = RiskAnalysisAgent()
        self.memory = memory or AgentMemory()
        self.guardrail = guardrail or PromptInjectionGuardrail()
        self.evaluator = AgentEvaluator()
        self.tools = ControlledToolRegistry()
        self.tools.register(
            cash_flow_use_case.tool_definition(),
            cash_flow_use_case.execute_tool,
        )

    def run(self, request: AgentRequest, *, approved: bool = False) -> AgentState:
        self.guardrail.validate(request.query)
        if request.cash_flow is None:
            return AgentState(
                request=request,
                route="unsupported",
                response="Bu istek için yapılandırılmış finansal sorgu gerekli.",
                events=["guardrail_passed", "route_unsupported"],
            )

        state = AgentState(
            request=request,
            approved=approved,
            events=["guardrail_passed", "route_cash_flow"],
        )
        state.tool_result = self.data_access_agent.fetch_cash_flow(request.cash_flow)
        state.events.append("cash_flow_tool_completed")
        state.analysis = self.analysis_agent.analyze(state.tool_result)
        state.risk = self.risk_agent.assess(state.tool_result)
        state.approval_required = state.risk["level"] == "high"
        state.response = self._build_response(state)
        if state.approval_required and not approved:
            state.response = "Riskli nakit akışı bulundu; insan onayı bekleniyor."
            state.response = "İnsan onayı bekleniyor.\n\n" + self._build_response(state)
            state.events.append("human_approval_required")
        else:
            state.events.append("response_validated")
        self.memory.remember(state)
        return state

    @staticmethod
    def _build_response(state: AgentState) -> str:
        result = state.tool_result
        assert result is not None
        response = (
            f"{result.currency} nakit akışı: giriş {result.total_inflow}, "
            f"çıkış {result.total_outflow}, net {result.net_cash_flow}."
        )
        analysis = state.analysis or {}
        risk = state.risk or {}
        risk_reasons = {
            "net_cash_flow_negative": "Net nakit akışı negatif olduğu için yüksek risk.",
            "low_cash_buffer": "Çıkışlar girişlerin %90'ından fazla olduğu için orta risk.",
            "cash_buffer_positive": "Net nakit akışı pozitif ve nakit tamponu yeterli olduğu için düşük risk.",
        }
        response += (
            f"\n\nAnaliz: Net nakit akışı {analysis.get('net_cash_flow')}; "
            f"giriş karşılama oranı {analysis.get('inflow_coverage')}."
            f"\nKarar gerekçesi: {risk_reasons.get(risk.get('reason'), risk.get('reason', 'Belirlenemedi.'))}"
        )
        return SensitiveDataRedactor.redact(response)
