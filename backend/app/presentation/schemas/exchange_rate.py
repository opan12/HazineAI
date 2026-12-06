
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class ExchangeRateResponse(BaseModel):
    currency: str
    forex_buying: Decimal
    forex_selling: Decimal


class ExchangeRateCreate(BaseModel):
    bulletin_date: str = Field(
        ...,
        description="TCMB bülten tarihi. DD.MM.YYYY formatında"
    )

    source: str = Field(default="TCMB", max_length=20)

    currency: Literal["USD", "EUR"]

    forex_buying: Decimal
    forex_selling: Decimal

    banknote_buying: Decimal | None = None
    banknote_selling: Decimal | None = None
