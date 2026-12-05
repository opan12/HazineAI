from datetime import date
from decimal import Decimal

import pandas as pd
from sqlalchemy import text

from backend.app.domain.entities.cash_flow import CashFlow
from backend.app.domain.interfaces.cash_flow_repository import CashFlowRepositoryInterface
from backend.app.infrastructure.database.connection import engine


class CashFlowRepository(CashFlowRepositoryInterface):
    def get_daily_summary(
        self, start_date: date, end_date: date, currency: str | None
    ) -> list[CashFlow]:
        query = text("""
            SELECT
                CAST(transaction_date AS date) AS transaction_date,
                currency,
                SUM(CASE WHEN direction = 'IN' THEN amount ELSE 0 END) AS total_inflow,
                SUM(CASE WHEN direction = 'OUT' THEN amount ELSE 0 END) AS total_outflow,
                SUM(CASE
                    WHEN direction = 'IN' THEN amount
                    WHEN direction = 'OUT' THEN -amount
                    ELSE 0
                END) AS net_cash_flow
            FROM dbo.cash_transactions
            WHERE transaction_date >= :start_date
              AND transaction_date < DATEADD(DAY, 1, :end_date)
              AND (:currency IS NULL OR currency = :currency)
            GROUP BY CAST(transaction_date AS date), currency
            ORDER BY transaction_date, currency
        """)

        with engine.connect() as connection:
            rows = connection.execute(
                query,
                {
                    "start_date": start_date,
                    "end_date": end_date,
                    "currency": currency,
                },
            ).mappings().all()

        records = []
        for row in rows:
            records.append(
                CashFlow(
                    transaction_date=row["transaction_date"],
                    currency=row["currency"],
                    total_inflow=Decimal(str(row["total_inflow"] or 0)),
                    total_outflow=Decimal(str(row["total_outflow"] or 0)),
                    net_cash_flow=Decimal(str(row["net_cash_flow"] or 0)),
                )
            )
        return records
