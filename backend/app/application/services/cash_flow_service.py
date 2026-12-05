
from decimal import Decimal

from backend.app.domain.entities.cash_flow import CashFlow


class CashFlowService:

    def create_summary(
        self,
        records: list[CashFlow],
        requested_currency: str | None
    ) -> dict:

        total_inflow = sum(
            (record.total_inflow for record in records),
            Decimal("0")
        )

        total_outflow = sum(
            (record.total_outflow for record in records),
            Decimal("0")
        )

        currency = (
            records[0].currency
            if records
            else requested_currency
        )

        return {
            "currency": currency,
            "total_inflow": total_inflow,
            "total_outflow": total_outflow,
            "net_cash_flow": total_inflow - total_outflow,
            "daily_records": records
        }
