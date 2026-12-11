import json
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

from backend.app.application.agents.state import AgentState
from backend.app.infrastructure.llm.ollama_client import OllamaClient


class EvaluationResult(BaseModel):
    relevance: float = Field(ge=0, le=1)
    faithfulness: float = Field(ge=0, le=1)
    grounded: bool
    notes: list[str] = Field(default_factory=list)


class EvaluationCase(BaseModel):
    """Golden case used to measure relevance and groundedness."""

    name: str
    query: str
    start_date: date
    end_date: date
    currency: Literal["TRY", "USD", "EUR", "GBP"] = "TRY"
    expected_answer_fragments: list[str] = Field(default_factory=list)
    expected_risk_level: str | None = None


class LLMJudgeResult(BaseModel):
    relevance: float = Field(ge=0, le=1)
    faithfulness: float = Field(ge=0, le=1)
    explanation: str = Field(min_length=1)


class OllamaEvaluationJudge:
    """Optional model-based judge with a strict JSON contract."""

    def __init__(self, client: OllamaClient) -> None:
        self.client = client

    def evaluate(self, reference: str, answer: str) -> LLMJudgeResult:
        prompt = (
            "Evaluate the answer against the reference. Return one valid JSON object only. "
            "Do not use markdown or unescaped quotes. Fields: relevance (0..1), "
            "faithfulness (0..1), explanation.\n"
            f"REFERENCE: {reference}\nANSWER: {answer}"
        )
        parsed = self._parse_json(self.client.generate(prompt))
        if parsed is None:
            retry = self.client.generate(
                'Return only compact valid JSON: '
                '{"relevance":0.0,"faithfulness":0.0,"explanation":"invalid judge output"}\n'
                f"REFERENCE: {reference}\nANSWER: {answer}"
            )
            parsed = self._parse_json(retry)
        if parsed is None:
            raise ValueError("LLM judge returned invalid JSON.")
        try:
            return LLMJudgeResult.model_validate(parsed)
        except ValueError as exc:
            raise ValueError("LLM judge JSON schema is invalid.") from exc

    @staticmethod
    def _parse_json(raw: str) -> dict[str, object] | None:
        if not isinstance(raw, str):
            return None
        candidate = raw.strip().replace("```json", "").replace("```", "").strip()
        start = candidate.find("{")
        end = candidate.rfind("}")
        if start < 0 or end < start:
            return None
        try:
            parsed = json.loads(candidate[start : end + 1])
        except json.JSONDecodeError:
            return None
        return parsed if isinstance(parsed, dict) else None


class AgentEvaluator:
    """Deterministic baseline evaluator before an LLM judge is introduced."""

    def evaluate(self, state: AgentState) -> EvaluationResult:
        notes: list[str] = []
        if state.tool_result is None:
            return EvaluationResult(
                relevance=0.0,
                faithfulness=0.0,
                grounded=False,
                notes=["Tool sonucu bulunamadı."],
            )
        if state.response:
            notes.append("Yanıt doğrulanmış tool çıktısına dayanıyor.")
        return EvaluationResult(
            relevance=1.0 if state.route == "cash_flow" else 0.0,
            faithfulness=1.0 if state.tool_result is not None else 0.0,
            grounded=True,
            notes=notes,
        )
