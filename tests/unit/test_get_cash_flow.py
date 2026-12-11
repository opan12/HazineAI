from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.app.application.use_cases.get_cash_flow import GetCashFlowUseCase
from backend.app.domain.entities.cash_flow import CashFlow


class FakeCashFlowRepository:
    def __init__(self, records: list[CashFlow]) -> None:
        self.records = records
        self.calls: list[tuple[date, date, str | None]] = []

    def get_daily_summary(
        self,
        start_date: date,
        end_date: date,
        currency: str | None,
    ) -> list[CashFlow]:
        self.calls.append((start_date, end_date, currency))
        return self.records


def make_use_case() -> tuple[GetCashFlowUseCase, FakeCashFlowRepository]:
    repository = FakeCashFlowRepository(
        [CashFlow(date(2026, 12, 1), "TRY", Decimal("100"), Decimal("30"), Decimal("70"))]
    )
    return GetCashFlowUseCase(repository), repository


def test_execute_tool_validates_payload_and_returns_json():
    use_case, repository = make_use_case()

    result = use_case.execute_tool(
        {
            "start_date": "2026-12-01",
            "end_date": "2026-12-01",
            "currency": "TRY",
        }
    )

    assert result["currency"] == "TRY"
    assert result["total_inflow"] == "100"
    assert result["daily_records"][0]["currency"] == "TRY"
    assert repository.calls == [(date(2026, 12, 1), date(2026, 12, 1), "TRY")]


def test_execute_tool_rejects_unknown_payload_fields():
    use_case, repository = make_use_case()

    with pytest.raises(ValidationError):
        use_case.execute_tool(
            {
                "start_date": "2026-12-01",
                "end_date": "2026-12-01",
                "currency": "TRY",
                "unexpected": "value",
            }
        )

    assert repository.calls == []


def test_execute_tool_rejects_invalid_date_range():
    use_case, repository = make_use_case()

    with pytest.raises(ValidationError):
        use_case.execute_tool(
            {
                "start_date": "2026-12-02",
                "end_date": "2026-12-01",
                "currency": "TRY",
            }
        )

    assert repository.calls == []


def test_tool_definition_is_strict_function_schema():
    definition = GetCashFlowUseCase.tool_definition()

    assert definition["type"] == "function"
    assert definition["function"]["name"] == "get_cash_flow"
    assert definition["function"]["strict"] is True
    assert definition["function"]["parameters"]["additionalProperties"] is False
