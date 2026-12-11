from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

from backend.app.application.services.cash_flow_service import CashFlowService
from backend.app.domain.entities.cash_flow import CashFlow
from backend.app.domain.interfaces.cash_flow_repository import (
    CashFlowRepositoryInterface,
)


CurrencyCode = Literal["TRY", "USD", "EUR", "GBP"]


class CashFlowQuery(BaseModel):
    """Structured and tool-safe input for a cash-flow query."""

    model_config = ConfigDict(extra="forbid")

    start_date: date
    end_date: date
    currency: CurrencyCode | None = "TRY"

    @model_validator(mode="after")
    def validate_date_range(self) -> "CashFlowQuery":
        if self.start_date > self.end_date:
            raise ValueError("Başlangıç tarihi bitiş tarihinden sonra olamaz.")
        if (self.end_date - self.start_date).days > 366:
            raise ValueError("Tarih aralığı en fazla 366 gün olabilir.")
        return self


class CashFlowSummaryResult(BaseModel):
    """Validated application output for cash-flow queries."""

    model_config = ConfigDict(from_attributes=True)

    currency: str | None
    total_inflow: Decimal
    total_outflow: Decimal
    net_cash_flow: Decimal
    daily_records: list[CashFlow]


class GetCashFlowUseCase:

    def __init__(self, repository: CashFlowRepositoryInterface):
        self.repository = repository
        self.service = CashFlowService()

    @staticmethod
    def tool_schema() -> dict[str, object]:
        """Return the input JSON schema for a tool-calling model."""
        return CashFlowQuery.model_json_schema()

    @classmethod
    def tool_definition(cls) -> dict[str, object]:
        """Return a provider-neutral function declaration."""
        return {
            "type": "function",
            "function": {
                "name": "get_cash_flow",
                "description": (
                    "Belirtilen tarih aralığı ve para birimi için nakit akışı özeti getirir."
                ),
                "parameters": cls.tool_schema(),
                "strict": True,
            },
        }

    def execute_tool(self, payload: dict[str, object]) -> dict[str, object]:
        """Validate a tool payload and return a JSON-compatible result."""
        query = CashFlowQuery.model_validate(payload)
        result = self.execute_query(query)
        return result.model_dump(mode="json")

    def execute_query(self, query: CashFlowQuery) -> CashFlowSummaryResult:
        """Execute a validated, structured cash-flow query."""
        return self.execute(query.start_date, query.end_date, query.currency)

    def execute(
        self,
        start_date: date,
        end_date: date,
        currency: str | None,
    ) -> CashFlowSummaryResult:
        validated_query = CashFlowQuery(
            start_date=start_date,
            end_date=end_date,
            currency=currency,
        )

        records = self.repository.get_daily_summary(
            validated_query.start_date,
            validated_query.end_date,
            validated_query.currency,
        )

        currencies = {record.currency for record in records}
        if validated_query.currency is None and len(currencies) > 1:
            raise ValueError(
                "Tek bir nakit akışı özeti için para birimi belirtilmelidir."
            )

        summary = self.service.create_summary(
            records,
            validated_query.currency,
        )

        return CashFlowSummaryResult.model_validate(summary)
