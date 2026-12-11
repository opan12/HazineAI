from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, Field

from backend.app.application.agents.evaluation import (
    AgentEvaluator,
    EvaluationCase,
    LLMJudgeResult,
    OllamaEvaluationJudge,
)
from backend.app.application.agents.orchestrator import FinancialAgentOrchestrator
from backend.app.application.agents.state import AgentRequest
from backend.app.application.use_cases.get_cash_flow import CashFlowQuery
from backend.app.core.config import settings


class CaseEvaluation(BaseModel):
    name: str
    relevance: float = Field(ge=0, le=1)
    faithfulness: float = Field(ge=0, le=1)
    fragment_score: float = Field(ge=0, le=1)
    risk_score: float = Field(ge=0, le=1)
    score: float = Field(ge=0, le=1)
    response: str
    llm_relevance: float | None = Field(default=None, ge=0, le=1)
    llm_faithfulness: float | None = Field(default=None, ge=0, le=1)
    llm_explanation: str | None = None


class EvaluationReport(BaseModel):
    total_cases: int = Field(ge=0)
    average_score: float = Field(ge=0, le=1)
    cases: list[CaseEvaluation] = Field(default_factory=list)


def load_evaluation_dataset(path: str | Path) -> list[EvaluationCase]:
    """Load one JSON evaluation case per line."""
    cases: list[EvaluationCase] = []
    for line_number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            cases.append(EvaluationCase.model_validate(json.loads(line)))
        except (json.JSONDecodeError, ValueError) as exc:
            raise ValueError(f"Geçersiz evaluation case, satır {line_number}.") from exc
    return cases


def evaluate_dataset(
    path: str | Path,
    orchestrator: FinancialAgentOrchestrator,
    llm_judge: OllamaEvaluationJudge | None = None,
) -> EvaluationReport:
    """Execute every golden case through the real agent graph."""
    evaluations: list[CaseEvaluation] = []
    baseline = AgentEvaluator()
    for case in load_evaluation_dataset(path):
        request = AgentRequest(
            query=case.query,
            cash_flow=CashFlowQuery(
                start_date=case.start_date,
                end_date=case.end_date,
                currency=case.currency,
            ),
        )
        state = orchestrator.run(request)
        result = baseline.evaluate(state)
        response = state.response or ""
        normalized_response = response.casefold()
        fragment_score = (
            sum(fragment.casefold() in normalized_response for fragment in case.expected_answer_fragments)
            / len(case.expected_answer_fragments)
            if case.expected_answer_fragments
            else 1.0
        )
        risk_score = (
            1.0
            if case.expected_risk_level is None
            or (state.risk and state.risk.get("level") == case.expected_risk_level)
            else 0.0
        )
        score = (result.relevance + result.faithfulness + fragment_score + risk_score) / 4
        judge_result: LLMJudgeResult | None = None
        if llm_judge is not None:
            reference = ", ".join(case.expected_answer_fragments)
            judge_result = llm_judge.evaluate(reference, response)
        evaluations.append(
            CaseEvaluation(
                name=case.name,
                relevance=result.relevance,
                faithfulness=result.faithfulness,
                fragment_score=fragment_score,
                risk_score=risk_score,
                score=score,
                response=response,
                llm_relevance=judge_result.relevance if judge_result else None,
                llm_faithfulness=judge_result.faithfulness if judge_result else None,
                llm_explanation=judge_result.explanation if judge_result else None,
            )
        )
    average = sum(item.score for item in evaluations) / len(evaluations) if evaluations else 0.0
    return EvaluationReport(
        total_cases=len(evaluations),
        average_score=average,
        cases=evaluations,
    )


def build_production_orchestrator() -> FinancialAgentOrchestrator:
    """Create the real DB-backed agent graph used outside unit tests."""
    from backend.app.infrastructure.repositories.cash_flow_repository import (
        CashFlowRepository,
    )
    from backend.app.application.use_cases.get_cash_flow import GetCashFlowUseCase

    return FinancialAgentOrchestrator(
        GetCashFlowUseCase(CashFlowRepository())
    )


def evaluate_live_dataset(
    path: str | Path,
    *,
    use_ollama_judge: bool = False,
) -> EvaluationReport:
    """Run evaluation against the configured SQL Server and local Ollama."""
    judge = None
    if use_ollama_judge:
        from backend.app.infrastructure.llm.ollama_client import OllamaClient

        judge = OllamaEvaluationJudge(
            OllamaClient(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_MODEL,
                timeout=settings.OLLAMA_TIMEOUT,
            )
        )
    return evaluate_dataset(
        path,
        build_production_orchestrator(),
        llm_judge=judge,
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="HazineAI yerel DB evaluation")
    parser.add_argument("dataset", type=Path, help="JSONL golden dataset yolu")
    parser.add_argument("--ollama-judge", action="store_true")
    args = parser.parse_args()
    report = evaluate_live_dataset(args.dataset, use_ollama_judge=args.ollama_judge)
    print(report.model_dump_json(indent=2))
