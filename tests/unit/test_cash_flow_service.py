from datetime import date
from decimal import Decimal

from backend.app.domain.entities.cash_flow import CashFlow
from backend.app.application.services.cash_flow_service import CashFlowService


def test_create_summary_calculates_totals():
    records = [
        CashFlow(date(2026, 12, 1), "TRY", Decimal("100"), Decimal("30"), Decimal("70")),
        CashFlow(date(2026, 12, 2), "TRY", Decimal("50"), Decimal("20"), Decimal("30")),
    ]

    result = CashFlowService().create_summary(records)

    assert result["total_inflow"] == Decimal("150")
    assert result["total_outflow"] == Decimal("50")
    assert result["net_cash_flow"] == Decimal("100")
    assert len(result["daily_records"]) == 2
