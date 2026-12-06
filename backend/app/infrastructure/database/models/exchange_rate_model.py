
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, Identity, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.mssql import DATETIME2

from backend.app.infrastructure.database.base import Base


class ExchangeRateModel(Base):

    __tablename__ = "exchange_rates"
    __table_args__ = {"schema": "dbo"}

    id: Mapped[int] = mapped_column(
        Integer,
        Identity(),
        primary_key=True
    )

    bulletin_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    source: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False
    )

    forex_buying: Mapped[Decimal] = mapped_column(
        Numeric(18, 4),
        nullable=False
    )

    forex_selling: Mapped[Decimal] = mapped_column(
        Numeric(18, 4),
        nullable=False
    )

    banknote_buying: Mapped[Decimal] = mapped_column(
        Numeric(18, 4),
        nullable=False
    )

    banknote_selling: Mapped[Decimal] = mapped_column(
        Numeric(18, 4),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
    DATETIME2,
    nullable=False
)
