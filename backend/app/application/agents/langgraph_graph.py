from __future__ import annotations

from typing import TypedDict

from backend.app.application.agents.orchestrator import FinancialAgentOrchestrator
from backend.app.application.agents.state import AgentRequest


class GraphState(TypedDict, total=False):
    request: dict[str, object]
    approved: bool
    result: dict[str, object]


def build_financial_graph(orchestrator: FinancialAgentOrchestrator):
    """Build the executable LangGraph around the validated orchestrator."""
    try:
        from langgraph.graph import END, START, StateGraph
    except ImportError as exc:
        raise RuntimeError(
            "LangGraph için requirements.txt içindeki langgraph paketini kurun."
        ) from exc

    def run_orchestrator(state: GraphState) -> GraphState:
        request = AgentRequest.model_validate(state["request"])
        result = orchestrator.run(request, approved=state.get("approved", False))
        return {"result": result.model_dump(mode="json")}

    graph = StateGraph(GraphState)
    graph.add_node("financial_orchestrator", run_orchestrator)
    graph.add_edge(START, "financial_orchestrator")
    graph.add_edge("financial_orchestrator", END)
    return graph.compile()
