from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import (
    Column,
    Date,
    DateTime,
    MetaData,
    Numeric,
    String,
    Table,
    and_,
    case,
    cast,
    func,
    select,
)

from backend.app.domain.entities.cash_flow import CashFlow
from backend.app.domain.interfaces.cash_flow_repository import CashFlowRepositoryInterface
from backend.app.infrastructure.database.connection import engine


metadata = MetaData()

cash_transactions = Table(
    "cash_transactions",
    metadata,
    Column("transaction_date", DateTime),
    Column("currency", String),
    Column("direction", String),
    Column("amount", Numeric),
    schema="dbo",
)


class CashFlowRepository(CashFlowRepositoryInterface):
    def get_daily_summary(
        self, start_date: date, end_date: date, currency: str | None
    ) -> list[CashFlow]:
        transaction_date = cash_transactions.c.transaction_date
        direction = cash_transactions.c.direction
        amount = cash_transactions.c.amount

        total_inflow = func.sum(
            case((direction == "IN", amount), else_=0)
        ).label("total_inflow")
        total_outflow = func.sum(
            case((direction == "OUT", amount), else_=0)
        ).label("total_outflow")
        net_cash_flow = func.sum(
            case(
                (direction == "IN", amount),
                (direction == "OUT", -amount),
                else_=0,
            )
        ).label("net_cash_flow")
        transaction_day = cast(transaction_date, Date).label("transaction_date")

        filters = [
            transaction_date >= start_date,
        ]
        if end_date == date.max:
            filters.append(transaction_date <= end_date)
        else:
            filters.append(transaction_date < end_date + timedelta(days=1))
        if currency is not None:
            filters.append(cash_transactions.c.currency == currency)

        query = (
            select(
                transaction_day,
                cash_transactions.c.currency,
                total_inflow,
                total_outflow,
                net_cash_flow,
            )
            .where(and_(*filters))
            .group_by(transaction_day, cash_transactions.c.currency)
            .order_by(transaction_day, cash_transactions.c.currency)
        )

        with engine.connect() as connection:
            rows = connection.execute(query).mappings().all()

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
